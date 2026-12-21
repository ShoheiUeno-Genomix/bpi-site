// BPI ブラウザ版アプリのサーバー側（会員登録・ログイン・メール確認・データ保存）
// - パスワード：ペッパー付き PBKDF2-SHA256（Workers の上限 100,000 回）
// - セッション：__Host- クッキー（HttpOnly・Secure・SameSite=Lax）。DB にはトークンの SHA-256 だけ
// - 利用者のデータ：利用者ごとのデータ鍵（AES-256-GCM）で暗号化。データ鍵はマスター鍵で包んで保存
// - メールアドレス：検索用の HMAC と、暗号化した本体だけを保存（平文では持たない）
// 秘密値（Worker の Secrets）：APP_MASTER_KEY（base64 32バイト）、APP_PEPPER（base64 32バイト）
// 任意：TURNSTILE_SECRET（設定すると登録・ログイン・再設定で Turnstile を必須にする）

const ORIGIN = 'https://app.bpi.genomix.co.jp';
const COOKIE = '__Host-bpi_s';
const SESSION_DAYS = 7;
const IDLE_DAYS = 2;
const VERIFY_HOURS = 24;
const RESET_MIN = 30;
const PBKDF2_ITER = 600000; // 10万回×6段（Workers の1回あたりの上限が10万回のため）
const MAX_KEY_BYTES = 512 * 1024;
const MAX_FILE_BYTES = 3 * 1024 * 1024;
const KEYS = new Set(['done', 'weights', 'meals', 'ate', 'baths', 'wishes', 'prof', 'aiTool', 'visits', 'labs', 'qDone', 'age', 'pal', 'receipts', 'onboarded', 'ownerData', 'sampleMode', 'feed']);
const IMG_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp']);
const EMAIL_RE = /^[^\s@<>,;"()\[\]\\]+@[^\s@<>,;"()\[\]\\]+\.[A-Za-z]{2,}$/;
const CONSENT_VERSION = '2026-12-22b';
// パートナー（妊娠している本人）の健康・生活の記録。本人の同意を当社が確認するまで中身のある保存を受け付けない
const PARTNER_KEYS = new Set(['visits', 'labs', 'receipts', 'weights', 'meals', 'ate', 'baths']);
const NEED_CONSENT = 'パートナーご本人の同意を確認するまで、健診・体重・食事・医療費などの記録は保存できません（右上のアカウントから手続きを確認できます）。';
const isEmpty = (v) => v == null || (Array.isArray(v) && v.length === 0) || (typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length === 0);
function newPartnerCode() {
  const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  return Array.from(rand(8), (x) => A[x % A.length]).join('').replace(/^(.{4})/, '$1-');
}

const enc = new TextEncoder();
const dec = new TextDecoder();
const b64 = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf)));
const unb64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const b64url = (buf) => b64(buf).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const rand = (n) => crypto.getRandomValues(new Uint8Array(n));
const now = () => Date.now();
const sha256 = async (s) => b64(await crypto.subtle.digest('SHA-256', typeof s === 'string' ? enc.encode(s) : s));

function timingSafeEqual(a, b) {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

// ---------- 鍵 ----------
let keyCache = null;
async function keys(env) {
  if (keyCache) return keyCache;
  if (!env.APP_MASTER_KEY || !env.APP_PEPPER) throw new Error('secrets missing');
  const master = await crypto.subtle.importKey('raw', unb64(env.APP_MASTER_KEY), 'AES-GCM', false, ['encrypt', 'decrypt']);
  const pepper = await crypto.subtle.importKey('raw', unb64(env.APP_PEPPER), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  keyCache = { master, pepper };
  return keyCache;
}
async function hmac(env, s) {
  const { pepper } = await keys(env);
  return b64(await crypto.subtle.sign('HMAC', pepper, enc.encode(s)));
}
async function aesEncrypt(key, plain, aad) {
  const iv = rand(12);
  const ct = await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: enc.encode(aad) }, key, plain);
  return { iv: b64(iv), ct: new Uint8Array(ct) };
}
async function aesDecrypt(key, iv, ct, aad) {
  return new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(iv), additionalData: enc.encode(aad) }, key, ct));
}
async function newDek(env, userId) {
  const raw = rand(32);
  const { master } = await keys(env);
  const w = await aesEncrypt(master, raw, 'dek:' + userId);
  return { wrapped: b64(w.ct), iv: w.iv };
}
async function userDek(env, user) {
  const { master } = await keys(env);
  const raw = await aesDecrypt(master, user.dek_iv, unb64(user.dek_wrapped), 'dek:' + user.id);
  return crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt', 'decrypt']);
}
async function encryptEmail(env, email) {
  const { master } = await keys(env);
  const w = await aesEncrypt(master, enc.encode(email), 'email');
  return w.iv + '.' + b64(w.ct);
}
async function decryptEmail(env, s) {
  const { master } = await keys(env);
  const [iv, ct] = s.split('.');
  return dec.decode(await aesDecrypt(master, iv, unb64(ct), 'email'));
}

// ---------- パスワード ----------
async function hashPassword(env, password, saltB64, iter) {
  // ペッパー（秘密値）付きの HMAC → PBKDF2-SHA256 を10万回ずつ段を重ねる
  let material = enc.encode(await hmac(env, 'pw:' + password));
  const rounds = Math.max(1, Math.round(iter / 100000));
  const salt = unb64(saltB64);
  for (let i = 0; i < rounds; i++) {
    const base = await crypto.subtle.importKey('raw', material, 'PBKDF2', false, ['deriveBits']);
    const s2 = new Uint8Array(salt.length + 1); s2.set(salt); s2[salt.length] = i;
    material = new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: s2, iterations: 100000 }, base, 256));
  }
  return b64(material);
}
// 漏えいしたパスワードの一覧（HIBP、k-匿名性：ハッシュの先頭5文字だけ送る）
async function pwned(password) {
  try {
    const h = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-1', enc.encode(password)))).map((x) => x.toString(16).padStart(2, '0')).join('').toUpperCase();
    const r = await fetch('https://api.pwnedpasswords.com/range/' + h.slice(0, 5), { headers: { 'Add-Padding': 'true' }, cf: { cacheTtl: 3600 } });
    if (!r.ok) return false;
    const t = await r.text();
    return t.split('\n').some((l) => { const [s, c] = l.trim().split(':'); return s === h.slice(5) && Number(c) > 0; });
  } catch { return false; }
}
function passwordProblem(pw, email) {
  if (typeof pw !== 'string' || [...pw].length < 15) return 'パスワードは15文字以上にしてください。';
  if (pw.length > 128) return 'パスワードは128文字以内にしてください。';
  if (email && pw.toLowerCase().includes(email.split('@')[0].toLowerCase()) && email.split('@')[0].length >= 4) return 'パスワードにメールアドレスの一部を含めないでください。';
  if (/^(.)\1+$/.test(pw)) return '同じ文字だけのパスワードは使えません。';
  return null;
}

// ---------- DB ----------
let schemaReady = false;
async function schema(db) {
  if (schemaReady) return;
  await db.batch([
    db.prepare(`CREATE TABLE IF NOT EXISTS users (
      id TEXT PRIMARY KEY, email_hmac TEXT UNIQUE NOT NULL, email_enc TEXT NOT NULL,
      pw_hash TEXT, pw_salt TEXT, pw_iter INTEGER,
      dek_wrapped TEXT NOT NULL, dek_iv TEXT NOT NULL,
      verified_at INTEGER, created_at INTEGER NOT NULL, consent_ver TEXT, consent_at INTEGER,
      failed INTEGER NOT NULL DEFAULT 0, locked_until INTEGER NOT NULL DEFAULT 0, pw_changed_at INTEGER)`),
    db.prepare(`CREATE TABLE IF NOT EXISTS sessions (
      id_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL, last_seen INTEGER NOT NULL)`),
    db.prepare(`CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id)`),
    db.prepare(`CREATE TABLE IF NOT EXISTS tokens (
      hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, kind TEXT NOT NULL, expires_at INTEGER NOT NULL, used_at INTEGER)`),
    db.prepare(`CREATE INDEX IF NOT EXISTS tokens_user ON tokens(user_id, kind)`),
    db.prepare(`CREATE TABLE IF NOT EXISTS kv (
      user_id TEXT NOT NULL, k TEXT NOT NULL, at INTEGER NOT NULL, iv TEXT NOT NULL, ct BLOB NOT NULL, PRIMARY KEY(user_id, k))`),
    db.prepare(`CREATE TABLE IF NOT EXISTS files (
      id TEXT PRIMARY KEY, user_id TEXT NOT NULL, mime TEXT NOT NULL, iv TEXT NOT NULL, ct BLOB NOT NULL, created_at INTEGER NOT NULL)`),
    db.prepare(`CREATE INDEX IF NOT EXISTS files_user ON files(user_id)`),
    db.prepare(`CREATE TABLE IF NOT EXISTS rl (k TEXT PRIMARY KEY, n INTEGER NOT NULL, reset_at INTEGER NOT NULL)`),
  ]);
  // 追加の列（既存のDBにも足す）
  for (const sql of ['ALTER TABLE users ADD COLUMN partner_code TEXT', 'ALTER TABLE users ADD COLUMN partner_consent_at INTEGER']) {
    try { await db.prepare(sql).run(); } catch (e) { /* すでにある */ }
  }
  schemaReady = true;
}

// 回数制限（固定時間枠）。上限を超えたら true
async function limited(env, key, max, windowSec) {
  const t = now();
  const row = await env.DB.prepare('SELECT n, reset_at FROM rl WHERE k = ?').bind(key).first();
  if (!row || row.reset_at < t) {
    await env.DB.prepare('INSERT OR REPLACE INTO rl (k, n, reset_at) VALUES (?, 1, ?)').bind(key, t + windowSec * 1000).run();
    return false;
  }
  if (row.n >= max) return true;
  await env.DB.prepare('UPDATE rl SET n = n + 1 WHERE k = ?').bind(key).run();
  return false;
}

// ---------- 応答 ----------
const SEC_HEADERS = {
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
  'X-Frame-Options': 'DENY',
  'Cross-Origin-Resource-Policy': 'same-origin',
};
function json(obj, status = 200, extra = {}) {
  return new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', ...SEC_HEADERS, ...extra } });
}
const err = (msg, status = 400, extra) => json({ ok: false, error: msg }, status, extra);
function cookieOf(req) {
  const c = req.headers.get('Cookie') || '';
  const m = c.match(new RegExp('(?:^|;\\s*)' + COOKIE + '=([A-Za-z0-9_-]{20,})'));
  return m ? m[1] : null;
}
const setCookie = (v, maxAge) => `${COOKIE}=${v}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAge}`;
const clientIp = (req) => req.headers.get('CF-Connecting-IP') || '0';

async function readJson(req) {
  const ct = req.headers.get('Content-Type') || '';
  if (!ct.startsWith('application/json')) throw new Error('json');
  const t = await req.text();
  if (t.length > MAX_KEY_BYTES * 1.4) throw new Error('size');
  return JSON.parse(t);
}

async function turnstileOk(env, token, ip) {
  if (!env.TURNSTILE_SECRET) return true;
  if (!token) return false;
  const body = new FormData();
  body.append('secret', env.TURNSTILE_SECRET);
  body.append('response', token);
  body.append('remoteip', ip);
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body });
    const j = await r.json();
    return !!j.success;
  } catch { return false; }
}

// ---------- メール ----------
async function sendMail(env, to, subject, text) {
  const from = env.APP_FROM || 'noreply@form.genomix.co.jp';
  try {
    await env.EMAIL.send({ to, from: { email: from, name: 'BirthPrep Intelligence' }, subject, text });
    return true;
  } catch (e) {
    console.log('mail failed', e && (e.code || e.message));
    return false;
  }
}
const FOOT = '\n\n――――――――――\nBirthPrep Intelligence（BPI）\n運営：GENOMIX合同会社\nhttps://bpi.genomix.co.jp/\nこのメールは送信専用です。お問い合わせは https://bpi.genomix.co.jp/info#contact から。\nお心当たりのない場合は、このメールを破棄してください。';

async function issueToken(env, userId, kind, minutes) {
  const raw = b64url(rand(32));
  await env.DB.prepare('UPDATE tokens SET used_at = ? WHERE user_id = ? AND kind = ? AND used_at IS NULL').bind(now(), userId, kind).run();
  await env.DB.prepare('INSERT INTO tokens (hash, user_id, kind, expires_at) VALUES (?, ?, ?, ?)').bind(await sha256(raw), userId, kind, now() + minutes * 60000).run();
  return raw;
}
async function sendVerify(env, userId, email) {
  const t = await issueToken(env, userId, 'verify', VERIFY_HOURS * 60);
  return sendMail(env, email, '【BPI】メールアドレスの確認をお願いします',
    `BirthPrep Intelligence にご登録いただき、ありがとうございます。\n\n下のURLを開いて、メールアドレスの確認とパスワードの設定をしてください（${VERIFY_HOURS}時間有効・1回限り）。\n\n${ORIGIN}/verify#t=${t}\n\nURLを開いたら、パスワードを決めて登録を完了してください。` + FOOT);
}

// ---------- セッション ----------
async function currentUser(req, env) {
  const raw = cookieOf(req);
  if (!raw) return null;
  const h = await sha256(raw);
  const s = await env.DB.prepare('SELECT * FROM sessions WHERE id_hash = ?').bind(h).first();
  const t = now();
  if (!s || s.expires_at < t || s.last_seen + IDLE_DAYS * 86400000 < t) {
    if (s) await env.DB.prepare('DELETE FROM sessions WHERE id_hash = ?').bind(h).run();
    return null;
  }
  const u = await env.DB.prepare('SELECT * FROM users WHERE id = ?').bind(s.user_id).first();
  if (!u || !u.verified_at) return null;
  if (t - s.last_seen > 3600000) await env.DB.prepare('UPDATE sessions SET last_seen = ? WHERE id_hash = ?').bind(t, h).run();
  return { user: u, sessionHash: h };
}
async function startSession(env, userId) {
  const raw = b64url(rand(32));
  const t = now();
  await env.DB.prepare('INSERT INTO sessions (id_hash, user_id, created_at, expires_at, last_seen) VALUES (?, ?, ?, ?, ?)').bind(await sha256(raw), userId, t, t + SESSION_DAYS * 86400000, t).run();
  await env.DB.prepare('DELETE FROM sessions WHERE expires_at < ?').bind(t).run();
  return setCookie(raw, SESSION_DAYS * 86400);
}

// ---------- ルート ----------
export async function handleApp(request, env, url) {
  if (!env.DB) return err('準備中です。', 503);
  try { await keys(env); } catch { return err('準備中です。', 503); }
  await schema(env.DB);
  const p = url.pathname;
  const m = request.method;

  // 変更系は同じサイトからの JSON だけ受け付ける（CSRF 対策）
  if (m !== 'GET' && m !== 'HEAD') {
    const origin = request.headers.get('Origin');
    if (origin !== ORIGIN && !(env.DEV_ORIGIN && origin === env.DEV_ORIGIN)) return err('Forbidden', 403);
    if (request.headers.get('X-BPI') !== '1') return err('Forbidden', 403);
    const sfs = request.headers.get('Sec-Fetch-Site');
    if (sfs && sfs !== 'same-origin' && !env.DEV_ORIGIN) return err('Forbidden', 403);
  }
  const ip = clientIp(request);

  try {
    if (p === '/api/auth/signup' && m === 'POST') return await signup(request, env, ip);
    if (p === '/api/auth/verify' && m === 'POST') return await verify(request, env, ip);
    if (p === '/api/auth/resend' && m === 'POST') return await resend(request, env, ip);
    if (p === '/api/auth/peek' && m === 'POST') return await peek(request, env, ip);
    if (p === '/api/auth/login' && m === 'POST') return await login(request, env, ip);
    if (p === '/api/auth/forgot' && m === 'POST') return await forgot(request, env, ip);
    if (p === '/api/auth/reset' && m === 'POST') return await reset(request, env, ip);

    const cur = await currentUser(request, env);
    if (p === '/api/auth/me' && m === 'GET') {
      if (!cur) return err('ログインしてください。', 401);
      let code = cur.user.partner_code;
      if (!code) { code = newPartnerCode(); await env.DB.prepare('UPDATE users SET partner_code = ? WHERE id = ? AND partner_code IS NULL').bind(code, cur.user.id).run(); }
      return json({ ok: true, email: await decryptEmail(env, cur.user.email_enc), since: cur.user.created_at, partnerConsent: !!cur.user.partner_consent_at, partnerCode: code });
    }
    if (!cur) return err('ログインしてください。', 401);
    const u = cur.user;

    if (p === '/api/auth/logout' && m === 'POST') {
      await env.DB.prepare('DELETE FROM sessions WHERE id_hash = ?').bind(cur.sessionHash).run();
      return json({ ok: true }, 200, { 'Set-Cookie': setCookie('x', 0) });
    }
    if (p === '/api/auth/logout-all' && m === 'POST') {
      await env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(u.id).run();
      return json({ ok: true }, 200, { 'Set-Cookie': setCookie('x', 0) });
    }
    if (p === '/api/auth/password' && m === 'POST') return await changePassword(request, env, u);
    if (p === '/api/auth/delete' && m === 'POST') return await deleteAccount(request, env, u);

    if (p === '/api/app/state' && m === 'GET') return await getState(env, u);
    const sk = p.match(/^\/api\/app\/state\/([A-Za-z]{1,32})$/);
    if (sk && m === 'PUT') return await putState(request, env, u, sk[1]);
    if (p === '/api/app/files' && m === 'POST') return await putFile(request, env, u);
    const fk = p.match(/^\/api\/app\/files\/([A-Za-z0-9_-]{20,40})$/);
    if (fk && m === 'GET') return await getFile(env, u, fk[1]);
    return err('Not Found', 404);
  } catch (e) {
    if (e && (e.message === 'json' || e instanceof SyntaxError)) return err('送信内容を読み取れませんでした。');
    if (e && e.message === 'size') return err('データが大きすぎます。', 413);
    console.log('app error', e && e.message);
    return err('エラーが発生しました。時間をおいてもう一度お試しください。', 500);
  }
}

async function signup(req, env, ip) {
  // 1段目：メールアドレスと同意だけを受け取り、確認メールを送る（パスワードは確認後に決める＝他人の先回り登録を防ぐ）
  if (await limited(env, 'signup:' + ip, 10, 3600)) return err('短時間に操作が続いたため、しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  if (!EMAIL_RE.test(email) || email.length > 254) return err('メールアドレスの形式を確認してください。');
  if (!b.agreeTerms || !b.agreeHealth) return err('利用規約・プライバシーポリシーと、健康に関する情報の取り扱いへの同意が必要です。');
  const eh = await hmac(env, 'email:' + email);
  if (await limited(env, 'signup-mail:' + eh, 5, 3600)) return json({ ok: true });
  const exist = await env.DB.prepare('SELECT id, verified_at FROM users WHERE email_hmac = ?').bind(eh).first();
  if (exist) {
    // 登録済みでも同じ応答を返す（登録の有無を外から分からないようにする）
    if (exist.verified_at) {
      await sendMail(env, email, '【BPI】このメールアドレスはすでに登録されています',
        `このメールアドレスで新規登録の操作がありましたが、すでに登録済みです。\n\nログインはこちら：${ORIGIN}/\nパスワードを忘れた場合：${ORIGIN}/#forgot` + FOOT);
    } else {
      await env.DB.prepare('UPDATE users SET consent_ver = ?, consent_at = ? WHERE id = ?').bind(CONSENT_VERSION, now(), exist.id).run();
      await sendVerify(env, exist.id, email);
    }
    return json({ ok: true });
  }
  const id = b64url(rand(16));
  const t = now();
  const dek = await newDek(env, id);
  await env.DB.prepare(`INSERT INTO users (id, email_hmac, email_enc, dek_wrapped, dek_iv, created_at, consent_ver, consent_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)`).bind(id, eh, await encryptEmail(env, email), dek.wrapped, dek.iv, t, CONSENT_VERSION, t).run();
  await sendVerify(env, id, email);
  return json({ ok: true });
}

// URL が有効かだけを確かめる（使用済みにはしない）
async function peek(req, env, ip) {
  if (await limited(env, 'peek:' + ip, 60, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const kind = b.kind === 'reset' ? 'reset' : 'verify';
  if (typeof b.token !== 'string' || b.token.length < 30 || b.token.length > 60) return err('invalid');
  const row = await env.DB.prepare('SELECT expires_at, used_at FROM tokens WHERE hash = ? AND kind = ?').bind(await sha256(b.token), kind).first();
  if (!row || row.used_at || row.expires_at < now()) return err('このURLは無効か、有効期限が切れています。');
  return json({ ok: true });
}

async function useToken(env, raw, kind) {
  if (typeof raw !== 'string' || raw.length < 30 || raw.length > 60) return null;
  const h = await sha256(raw);
  const row = await env.DB.prepare('SELECT * FROM tokens WHERE hash = ? AND kind = ?').bind(h, kind).first();
  if (!row || row.used_at || row.expires_at < now()) return null;
  const r = await env.DB.prepare('UPDATE tokens SET used_at = ? WHERE hash = ? AND used_at IS NULL').bind(now(), h).run();
  if (!r.meta || r.meta.changes !== 1) return null;
  return row;
}

async function verify(req, env, ip) {
  // 2段目：確認URLを開いた人がパスワードを決めて登録を完了する
  if (await limited(env, 'verify:' + ip, 30, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const row0 = typeof b.token === 'string' ? await env.DB.prepare('SELECT user_id FROM tokens WHERE hash = ? AND kind = ?').bind(await sha256(b.token), 'verify').first() : null;
  const u0 = row0 ? await env.DB.prepare('SELECT email_enc FROM users WHERE id = ?').bind(row0.user_id).first() : null;
  const email = u0 ? await decryptEmail(env, u0.email_enc) : '';
  const prob = passwordProblem(b.password, email);
  if (prob) return err(prob);
  if (await pwned(b.password)) return err('このパスワードは過去に流出したパスワードの一覧に含まれています。別のパスワードにしてください。');
  const row = await useToken(env, b.token, 'verify');
  if (!row) return err('このURLは無効か、有効期限が切れています。新規登録の画面からもう一度メールを送ってください。');
  const salt = b64(rand(16));
  const t = now();
  await env.DB.prepare('UPDATE users SET pw_hash = ?, pw_salt = ?, pw_iter = ?, pw_changed_at = ?, verified_at = COALESCE(verified_at, ?), failed = 0, locked_until = 0 WHERE id = ?')
    .bind(await hashPassword(env, b.password, salt, PBKDF2_ITER), salt, PBKDF2_ITER, t, t, row.user_id).run();
  await env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(row.user_id).run();
  return json({ ok: true }, 200, { 'Set-Cookie': await startSession(env, row.user_id) });
}

async function resend(req, env, ip) {
  if (await limited(env, 'resend:' + ip, 5, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const email = String(b.email || '').trim().toLowerCase();
  if (EMAIL_RE.test(email)) {
    const eh = await hmac(env, 'email:' + email);
    if (!(await limited(env, 'resend-mail:' + eh, 3, 3600))) {
      const u = await env.DB.prepare('SELECT id, verified_at FROM users WHERE email_hmac = ?').bind(eh).first();
      if (u && !u.verified_at) await sendVerify(env, u.id, email);
    }
  }
  return json({ ok: true });
}

const LOGIN_FAIL = 'メールアドレスかパスワードが違います。';
async function login(req, env, ip) {
  if (await limited(env, 'login:' + ip, 30, 900)) return err('ログインの試行が続いたため、15分ほどお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  const pw = String(b.password || '');
  if (!EMAIL_RE.test(email) || !pw || pw.length > 128) return err(LOGIN_FAIL, 401);
  const u = await env.DB.prepare('SELECT * FROM users WHERE email_hmac = ?').bind(await hmac(env, 'email:' + email)).first();
  if (!u) {
    await hashPassword(env, pw, b64(rand(16)), PBKDF2_ITER); // 応答時間をそろえる
    return err(LOGIN_FAIL, 401);
  }
  if (!u.pw_hash) {
    await hashPassword(env, pw, b64(rand(16)), PBKDF2_ITER);
    return err('メールアドレスの確認が済んでいません。届いたメールのURLを開いて、パスワードを決めてください。', 403, { 'X-BPI-Unverified': '1' });
  }
  if (u.locked_until > now()) return err('ログインの失敗が続いたため、一時的にロックしています。15分ほどお待ちいただくか、パスワードを再設定してください。', 429);
  const h = await hashPassword(env, pw, u.pw_salt, u.pw_iter);
  if (!timingSafeEqual(h, u.pw_hash)) {
    const f = u.failed + 1;
    await env.DB.prepare('UPDATE users SET failed = ?, locked_until = ? WHERE id = ?').bind(f >= 10 ? 0 : f, f >= 10 ? now() + 15 * 60000 : 0, u.id).run();
    return err(LOGIN_FAIL, 401);
  }
  if (!u.verified_at) return err('メールアドレスの確認が済んでいません。届いたメールのURLを開いてください。', 403, { 'X-BPI-Unverified': '1' });
  await env.DB.prepare('UPDATE users SET failed = 0, locked_until = 0 WHERE id = ?').bind(u.id).run();
  return json({ ok: true }, 200, { 'Set-Cookie': await startSession(env, u.id) });
}

async function forgot(req, env, ip) {
  if (await limited(env, 'forgot:' + ip, 5, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  if (EMAIL_RE.test(email)) {
    const eh = await hmac(env, 'email:' + email);
    if (!(await limited(env, 'forgot-mail:' + eh, 3, 3600))) {
      const u = await env.DB.prepare('SELECT id, verified_at FROM users WHERE email_hmac = ?').bind(eh).first();
      if (u && u.verified_at) {
        const t = await issueToken(env, u.id, 'reset', RESET_MIN);
        await sendMail(env, email, '【BPI】パスワードの再設定',
          `パスワード再設定のご依頼を受け付けました。\n\n下のURLを開いて、新しいパスワードを設定してください（${RESET_MIN}分有効・1回限り）。\n\n${ORIGIN}/reset#t=${t}\n\nご依頼に心当たりがない場合は、このメールを破棄してください。パスワードは変わりません。` + FOOT);
      }
    }
  }
  return json({ ok: true });
}

async function reset(req, env, ip) {
  if (await limited(env, 'reset:' + ip, 10, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const row0 = typeof b.token === 'string' ? await env.DB.prepare('SELECT user_id FROM tokens WHERE hash = ? AND kind = ?').bind(await sha256(b.token), 'reset').first() : null;
  const u0 = row0 ? await env.DB.prepare('SELECT email_enc FROM users WHERE id = ?').bind(row0.user_id).first() : null;
  const email = u0 ? await decryptEmail(env, u0.email_enc) : '';
  const prob = passwordProblem(b.password, email);
  if (prob) return err(prob);
  if (await pwned(b.password)) return err('このパスワードは過去に流出したパスワードの一覧に含まれています。別のパスワードにしてください。');
  const row = await useToken(env, b.token, 'reset');
  if (!row) return err('このURLは無効か、有効期限が切れています。もう一度再設定のメールを送ってください。');
  const salt = b64(rand(16));
  await env.DB.batch([
    env.DB.prepare('UPDATE users SET pw_hash = ?, pw_salt = ?, pw_iter = ?, failed = 0, locked_until = 0, pw_changed_at = ?, verified_at = COALESCE(verified_at, ?) WHERE id = ?')
      .bind(await hashPassword(env, b.password, salt, PBKDF2_ITER), salt, PBKDF2_ITER, now(), now(), row.user_id),
    env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(row.user_id),
  ]);
  if (email) await sendMail(env, email, '【BPI】パスワードを変更しました', `パスワードが変更されました。すべての端末でログアウトしています。\n\n心当たりがない場合は、すぐにパスワードを再設定し、お問い合わせください。` + FOOT);
  return json({ ok: true });
}

async function changePassword(req, env, u) {
  if (await limited(env, 'pwchange:' + u.id, 10, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const h = await hashPassword(env, String(b.current || ''), u.pw_salt, u.pw_iter);
  if (!timingSafeEqual(h, u.pw_hash)) return err('今のパスワードが違います。');
  const email = await decryptEmail(env, u.email_enc);
  const prob = passwordProblem(b.password, email);
  if (prob) return err(prob);
  if (await pwned(b.password)) return err('このパスワードは過去に流出したパスワードの一覧に含まれています。別のパスワードにしてください。');
  const salt = b64(rand(16));
  await env.DB.batch([
    env.DB.prepare('UPDATE users SET pw_hash = ?, pw_salt = ?, pw_iter = ?, pw_changed_at = ? WHERE id = ?').bind(await hashPassword(env, b.password, salt, PBKDF2_ITER), salt, PBKDF2_ITER, now(), u.id),
    env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(u.id),
  ]);
  await sendMail(env, email, '【BPI】パスワードを変更しました', `パスワードが変更されました。すべての端末でログアウトしています。\n\n心当たりがない場合は、すぐにパスワードを再設定し、お問い合わせください。` + FOOT);
  return json({ ok: true }, 200, { 'Set-Cookie': await startSession(env, u.id) });
}

async function deleteAccount(req, env, u) {
  const b = await readJson(req);
  const h = await hashPassword(env, String(b.password || ''), u.pw_salt, u.pw_iter);
  if (!timingSafeEqual(h, u.pw_hash)) return err('パスワードが違います。');
  const email = await decryptEmail(env, u.email_enc);
  await env.DB.batch([
    env.DB.prepare('DELETE FROM kv WHERE user_id = ?').bind(u.id),
    env.DB.prepare('DELETE FROM files WHERE user_id = ?').bind(u.id),
    env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(u.id),
    env.DB.prepare('DELETE FROM tokens WHERE user_id = ?').bind(u.id),
    env.DB.prepare('DELETE FROM users WHERE id = ?').bind(u.id),
  ]);
  await sendMail(env, email, '【BPI】アカウントを削除しました', `アカウントと、保存されていたすべての記録・写真を削除しました。ご利用ありがとうございました。` + FOOT);
  return json({ ok: true }, 200, { 'Set-Cookie': setCookie('x', 0) });
}

async function getState(env, u) {
  const dek = await userDek(env, u);
  const rows = await env.DB.prepare('SELECT k, at, iv, ct FROM kv WHERE user_id = ?').bind(u.id).all();
  const out = {};
  for (const r of rows.results || []) {
    try {
      const plain = await aesDecrypt(dek, r.iv, new Uint8Array(r.ct), u.id + '|' + r.k);
      out[r.k] = { at: r.at, data: JSON.parse(dec.decode(plain)) };
    } catch (e) { console.log('decrypt failed', r.k); }
  }
  return json({ ok: true, keys: out });
}

async function putState(req, env, u, k) {
  if (!KEYS.has(k)) return err('Not Found', 404);
  if (await limited(env, 'put:' + u.id, 600, 600)) return err('保存が続いたため、少しお待ちください。', 429);
  const b = await readJson(req);
  if (PARTNER_KEYS.has(k) && !u.partner_consent_at && !isEmpty(b.data)) return err(NEED_CONSENT, 403);
  const at = Number(b.at) || now();
  const plain = enc.encode(JSON.stringify(b.data === undefined ? null : b.data));
  if (plain.byteLength > MAX_KEY_BYTES) return err('データが大きすぎます。', 413);
  const dek = await userDek(env, u);
  const e = await aesEncrypt(dek, plain, u.id + '|' + k);
  // 新しいほうだけを残す（別の端末での変更を古い内容で上書きしない）
  await env.DB.prepare(`INSERT INTO kv (user_id, k, at, iv, ct) VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(user_id, k) DO UPDATE SET at = excluded.at, iv = excluded.iv, ct = excluded.ct WHERE excluded.at >= kv.at`).bind(u.id, k, at, e.iv, e.ct).run();
  return json({ ok: true });
}

async function putFile(req, env, u) {
  if (!u.partner_consent_at) return err(NEED_CONSENT, 403);
  if (await limited(env, 'file:' + u.id, 60, 3600)) return err('写真の保存が続いたため、少しお待ちください。', 429);
  const mime = (req.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
  if (!IMG_TYPES.has(mime)) return err('画像（JPEG・PNG・WebP）を選んでください。', 415);
  const buf = new Uint8Array(await req.arrayBuffer());
  if (!buf.byteLength || buf.byteLength > MAX_FILE_BYTES) return err('画像が大きすぎます（3MBまで）。', 413);
  const count = await env.DB.prepare('SELECT COUNT(*) AS n FROM files WHERE user_id = ?').bind(u.id).first();
  if (count && count.n >= 500) return err('保存できる写真の上限（500枚）に達しました。', 409);
  const id = b64url(rand(18));
  const dek = await userDek(env, u);
  const e = await aesEncrypt(dek, buf, u.id + '|file|' + id);
  await env.DB.prepare('INSERT INTO files (id, user_id, mime, iv, ct, created_at) VALUES (?, ?, ?, ?, ?, ?)').bind(id, u.id, mime, e.iv, e.ct, now()).run();
  return json({ ok: true, id, url: '/api/app/files/' + id });
}

async function getFile(env, u, id) {
  const r = await env.DB.prepare('SELECT mime, iv, ct FROM files WHERE id = ? AND user_id = ?').bind(id, u.id).first();
  if (!r) return err('Not Found', 404);
  const dek = await userDek(env, u);
  const plain = await aesDecrypt(dek, r.iv, new Uint8Array(r.ct), u.id + '|file|' + id);
  return new Response(plain, { headers: { 'Content-Type': r.mime, 'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "default-src 'none'", 'Cross-Origin-Resource-Policy': 'same-origin' } });
}
