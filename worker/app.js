// BPI ブラウザ版アプリのサーバー側（会員登録・ログイン・データ保存）。2026-12-22 確認メールをやめ、復旧コード方式に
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
const CONSENT_VERSION = '2026-12-22c';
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
  if (typeof pw !== 'string' || [...pw].length < 8 || !/[A-Z]/.test(pw) || !/[a-z]/.test(pw)) return 'パスワードは8文字以上で、英字の大文字と小文字を両方入れてください。';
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
  for (const sql of ['ALTER TABLE users ADD COLUMN partner_code TEXT', 'ALTER TABLE users ADD COLUMN partner_consent_at INTEGER', 'ALTER TABLE users ADD COLUMN totp_enc TEXT', 'ALTER TABLE users ADD COLUMN totp_pending_enc TEXT', 'ALTER TABLE users ADD COLUMN totp_enabled_at INTEGER', 'ALTER TABLE users ADD COLUMN totp_last_step INTEGER', 'ALTER TABLE users ADD COLUMN recovery_json TEXT', 'ALTER TABLE users ADD COLUMN pw_recovery TEXT', 'ALTER TABLE users ADD COLUMN email_ok_at INTEGER']) {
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

async function turnstileOk(env, token, ip, action) {
  if (!env.TURNSTILE_SECRET) return true;
  if (typeof token !== 'string' || !token || token.length > 2048) return false;
  const body = new FormData();
  body.append('secret', env.TURNSTILE_SECRET);
  body.append('response', token);
  body.append('remoteip', ip);
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body });
    const j = await r.json();
    if (!j.success) return false;
    if (j.hostname && j.hostname !== new URL(ORIGIN).hostname && !env.DEV_ORIGIN) return false;
    if (action && j.action && j.action !== action) return false;
    return true;
  } catch { return false; }
}

// ---------- メール ----------
// メール送信（Resend の無料枠：1日100通・月3,000通）。
// RESEND_API_KEY（Secret）と MAIL_FROM（変数）がそろったときだけ「メール確認あり」になる。
// そろっていない間は、確認メールなし＋復旧コードの方式で動く。
const MAIL_DAY_MAX = 95;     // 全体の1日の上限（UTCの日付で数える。Resend 側の上限は100）
const MAIL_SIGNUP_MAX = 80;  // 新規登録はここで止め、残りをパスワード再設定とお知らせに残す
const mailOn = (env) => !!(env.RESEND_API_KEY && env.MAIL_FROM);
const mailDay = () => 'mailday:' + new Date().toISOString().slice(0, 10);
async function mailCount(env) {
  const r = await env.DB.prepare('SELECT n FROM rl WHERE k = ?').bind(mailDay()).first();
  return r ? r.n : 0;
}
const MAIL_FULL = '本日お送りできるメールの上限に達しました。日本時間の午前9時を過ぎてから、もう一度お試しください。';
async function sendMail(env, to, subject, text) {
  if (!mailOn(env)) return false;
  const c = await env.DB.prepare('INSERT INTO rl (k, n, reset_at) VALUES (?, 1, ?) ON CONFLICT(k) DO UPDATE SET n = n + 1 RETURNING n').bind(mailDay(), now() + 2 * 86400000).first();
  if (c.n > MAIL_DAY_MAX) { console.log('mail skipped: daily limit'); return false; }
  const api = (env.DEV_ORIGIN && env.DEV_MAIL_API) || 'https://api.resend.com/emails';
  const idem = b64url(rand(18)); // 再試行しても二重に届かないようにする
  for (let i = 0; i < 2; i++) {
    try {
      const r = await fetch(api, {
        method: 'POST', signal: AbortSignal.timeout(8000),
        headers: { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json', 'Idempotency-Key': idem },
        body: JSON.stringify({ from: `BirthPrep Intelligence <${env.MAIL_FROM}>`, to: [to], subject, text }),
      });
      if (r.ok) return true;
      let name = ''; try { name = (await r.json()).name || ''; } catch { /* 本文なし */ }
      console.log('mail failed', r.status, name); // 宛先や本文は記録しない
      if (/quota/.test(name)) { await env.DB.prepare('UPDATE rl SET n = ? WHERE k = ?').bind(MAIL_DAY_MAX, mailDay()).run(); return false; }
      if (r.status < 500 && r.status !== 429) return false;
    } catch (e) { console.log('mail failed', e && e.name); }
    if (i === 0) await new Promise((ok) => setTimeout(ok, 700));
  }
  return false;
}
// 新しい登録が完了したら運営へ知らせる。会員のメールアドレスや記録は載せない（日時と人数だけ）。
// 送信は Cloudflare Email（Resend の1日の枠を使わない）。失敗しても登録には影響しない
async function notifySignup(env) {
  try {
    const members = (await env.DB.prepare('SELECT COUNT(*) AS n FROM users WHERE verified_at IS NOT NULL').first()).n;
    // 累計は退会しても減らさない。初回は今の会員数から数え始める
    const total = (await env.DB.prepare('INSERT INTO rl (k, n, reset_at) VALUES (?, ?, ?) ON CONFLICT(k) DO UPDATE SET n = n + 1 RETURNING n').bind('signup-total', members, 8640000000000000).first()).n;
    const at = new Date().toLocaleString('ja-JP', { timeZone: 'Asia/Tokyo', year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    const to = (env.NOTIFY_TO || '').split(',').map((x) => x.trim()).filter(Boolean);
    if (!env.EMAIL || !to.length) return;
    await env.EMAIL.send({
      from: { email: env.FROM_ADDRESS, name: 'BPI 登録のお知らせ' }, to,
      subject: `【BPI】新しい登録がありました（累計${total}人）`,
      text: `BirthPrep Intelligence に新しい登録がありました。\n\n登録日時：${at}\n累計の登録者数：${total}人\n現在の会員数：${members}人（退会した方を除く）\n\n会員のメールアドレスと記録の内容は、このお知らせには載せていません。`,
    });
  } catch (e) { console.log('signup notice failed', e && (e.code || e.name)); }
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
export async function handleApp(request, env, url, ctx) {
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
    if (p === '/api/auth/config' && m === 'GET') return json({ ok: true, mail: mailOn(env) });
    if (p === '/api/auth/signup' && m === 'POST') return mailOn(env) ? await signupMail(request, env, ip) : await signup(request, env, ip, ctx);
    if (p === '/api/auth/verify' && m === 'POST') return await verify(request, env, ip, ctx);
    if (p === '/api/auth/resend' && m === 'POST') return await resend(request, env, ip, ctx);
    if (p === '/api/auth/peek' && m === 'POST') return await peek(request, env, ip);
    if (p === '/api/auth/2fa/login' && m === 'POST') return await twofaLogin(request, env, ip);
    if (p === '/api/auth/login' && m === 'POST') return await login(request, env, ip);
    if (p === '/api/auth/recover' && m === 'POST') return await recover(request, env, ip);
    if (p === '/api/auth/forgot' && m === 'POST') return await forgot(request, env, ip, ctx);
    if (p === '/api/auth/reset' && m === 'POST') return await reset(request, env, ip);

    const cur = await currentUser(request, env);
    if (p === '/api/auth/me' && m === 'GET') {
      if (!cur) return err('ログインしてください。', 401);
      let code = cur.user.partner_code;
      if (!code) { code = newPartnerCode(); await env.DB.prepare('UPDATE users SET partner_code = ? WHERE id = ? AND partner_code IS NULL').bind(code, cur.user.id).run(); }
      return json({ ok: true, email: await decryptEmail(env, cur.user.email_enc), since: cur.user.created_at, partnerConsent: !!cur.user.partner_consent_at, partnerCode: code, twofa: !!cur.user.totp_enabled_at, recoveryLeft: cur.user.totp_enabled_at ? JSON.parse(cur.user.recovery_json || '[]').length : 0, hasPwRecovery: !!cur.user.pw_recovery, emailOk: !!cur.user.email_ok_at });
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
    if (p === '/api/auth/recovery/new' && m === 'POST') return await newRecovery(request, env, u);
    if (p === '/api/auth/delete' && m === 'POST') return await deleteAccount(request, env, u);
    if (p === '/api/auth/2fa/setup' && m === 'POST') return await twofaSetup(request, env, u);
    if (p === '/api/auth/2fa/enable' && m === 'POST') return await twofaEnable(request, env, u);
    if (p === '/api/auth/2fa/disable' && m === 'POST') return await twofaDisable(request, env, u);
    if (p === '/api/app/export' && m === 'GET') return await exportData(env, u);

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

function newPwRecovery() {
  const A = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  return Array.from(rand(20), (x) => A[x % A.length]).join('').replace(/(.{5})(?=.)/g, '$1-');
}
const normRecovery = (c) => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
async function setPwRecovery(env, userId) {
  const code = newPwRecovery();
  await env.DB.prepare('UPDATE users SET pw_recovery = ? WHERE id = ?').bind(await hmac(env, 'pwrec:' + userId + ':' + normRecovery(code)), userId).run();
  return code;
}

// メール確認あり：メールアドレスと同意だけを受け取り、確認URLを送る。パスワードはURLを開いた人が決める
async function signupMail(req, env, ip) {
  if (await limited(env, 'signup:' + ip, 10, 3600)) return err('短時間に操作が続いたため、しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip, 'signup'))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  if (!EMAIL_RE.test(email) || email.length > 254) return err('メールアドレスの形式を確認してください。');
  if (!b.agreeTerms || !b.agreeHealth) return err('利用規約・プライバシーポリシーと、健康に関する情報の取り扱いへの同意が必要です。');
  if ((await mailCount(env)) >= MAIL_SIGNUP_MAX) return err(MAIL_FULL, 503);
  const eh = await hmac(env, 'email:' + email);
  if (await limited(env, 'signup-mail:' + eh, 3, 3600)) return json({ ok: true });
  const t = now();
  // 確認しないまま7日たった登録は消す
  await env.DB.prepare('DELETE FROM users WHERE verified_at IS NULL AND pw_hash IS NULL AND created_at < ?').bind(t - 7 * 86400000).run();
  const exist = await env.DB.prepare('SELECT id, verified_at FROM users WHERE email_hmac = ?').bind(eh).first();
  let sent;
  if (exist && exist.verified_at) {
    // 登録済みでも同じ応答を返す（登録の有無を外から分からないようにする）
    sent = await sendMail(env, email, '【BPI】このメールアドレスはすでに登録されています',
      `このメールアドレスで新規登録の操作がありましたが、すでに登録済みです。\n\nログインはこちら：${ORIGIN}/\nパスワードを忘れた場合：${ORIGIN}/#forgot` + FOOT);
  } else {
    let id = exist && exist.id;
    if (id) await env.DB.prepare('UPDATE users SET consent_ver = ?, consent_at = ?, created_at = ? WHERE id = ?').bind(CONSENT_VERSION, t, t, id).run();
    else {
      id = b64url(rand(16));
      const dek = await newDek(env, id);
      await env.DB.prepare('INSERT INTO users (id, email_hmac, email_enc, dek_wrapped, dek_iv, created_at, consent_ver, consent_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)')
        .bind(id, eh, await encryptEmail(env, email), dek.wrapped, dek.iv, t, CONSENT_VERSION, t).run();
    }
    sent = await sendVerify(env, id, email);
  }
  if (!sent) return err('確認メールを送れませんでした。しばらくしてから、もう一度お試しください。', 503);
  return json({ ok: true });
}

async function signup(req, env, ip, ctx) {
  // 2026-12-22：確認メールなし。メールアドレス＋パスワード＋同意で登録し、そのまま使い始める。
  // パスワードを忘れたときのために「復旧コード」を1回だけ表示する
  if (await limited(env, 'signup:' + ip, 10, 3600)) return err('短時間に操作が続いたため、しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip, 'signup'))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  if (!EMAIL_RE.test(email) || email.length > 254) return err('メールアドレスの形式を確認してください。');
  if (!b.agreeTerms || !b.agreeHealth) return err('利用規約・プライバシーポリシーと、健康に関する情報の取り扱いへの同意が必要です。');
  const prob = passwordProblem(b.password, email);
  if (prob) return err(prob);
  if (await pwned(b.password)) return err('このパスワードは過去に流出したパスワードの一覧に含まれています。別のパスワードにしてください。');
  const eh = await hmac(env, 'email:' + email);
  const exist = await env.DB.prepare('SELECT id, pw_hash FROM users WHERE email_hmac = ?').bind(eh).first();
  if (exist && exist.pw_hash) return err('このメールアドレスはすでに登録されています。ログインしてください。');
  const t = now();
  const salt = b64(rand(16));
  const ph = await hashPassword(env, b.password, salt, PBKDF2_ITER);
  let id;
  if (exist) {
    // 旧方式（確認メール）の途中で止まっていた登録を完了させる
    id = exist.id;
    await env.DB.prepare('UPDATE users SET pw_hash = ?, pw_salt = ?, pw_iter = ?, pw_changed_at = ?, verified_at = ?, consent_ver = ?, consent_at = ? WHERE id = ?')
      .bind(ph, salt, PBKDF2_ITER, t, t, CONSENT_VERSION, t, id).run();
  } else {
    id = b64url(rand(16));
    const dek = await newDek(env, id);
    await env.DB.prepare(`INSERT INTO users (id, email_hmac, email_enc, pw_hash, pw_salt, pw_iter, pw_changed_at, dek_wrapped, dek_iv, verified_at, created_at, consent_ver, consent_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`).bind(id, eh, await encryptEmail(env, email), ph, salt, PBKDF2_ITER, t, dek.wrapped, dek.iv, t, t, CONSENT_VERSION, t).run();
  }
  await later(ctx, notifySignup(env));
  const recovery = await setPwRecovery(env, id);
  return json({ ok: true, recovery }, 200, { 'Set-Cookie': await startSession(env, id) });
}

// 復旧コードでパスワードを再設定する（メールを使わない）
async function recover(req, env, ip) {
  if (await limited(env, 'recover:' + ip, 10, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip, 'forgot'))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  const BAD = 'メールアドレスか復旧コードが違います。';
  if (!EMAIL_RE.test(email)) return err(BAD);
  const eh = await hmac(env, 'email:' + email);
  if (await limited(env, 'recover-mail:' + eh, 5, 3600)) return err('しばらくお待ちください。', 429);
  const u = await env.DB.prepare('SELECT id, pw_recovery FROM users WHERE email_hmac = ?').bind(eh).first();
  const code = normRecovery(b.code);
  if (!u || !u.pw_recovery || code.length !== 20 || !timingSafeEqual(await hmac(env, 'pwrec:' + u.id + ':' + code), u.pw_recovery)) return err(BAD);
  const prob = passwordProblem(b.password, email);
  if (prob) return err(prob);
  if (await pwned(b.password)) return err('このパスワードは過去に流出したパスワードの一覧に含まれています。別のパスワードにしてください。');
  const salt = b64(rand(16));
  await env.DB.batch([
    env.DB.prepare('UPDATE users SET pw_hash = ?, pw_salt = ?, pw_iter = ?, failed = 0, locked_until = 0, pw_changed_at = ? WHERE id = ?')
      .bind(await hashPassword(env, b.password, salt, PBKDF2_ITER), salt, PBKDF2_ITER, now(), u.id),
    env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(u.id),
  ]);
  const recovery = await setPwRecovery(env, u.id); // 使った復旧コードは無効にして、新しいものを出す
  return json({ ok: true, recovery });
}

// ログイン中に、パスワードを確かめて復旧コードを作り直す
async function newRecovery(req, env, u) {
  if (await limited(env, 'recnew:' + u.id, 10, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!timingSafeEqual(await hashPassword(env, String(b.password || ''), u.pw_salt, u.pw_iter), u.pw_hash)) return err('パスワードが違います。');
  return json({ ok: true, recovery: await setPwRecovery(env, u.id) });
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

async function verify(req, env, ip, ctx) {
  // 2段目：確認URLを開いた人がパスワードを決めて登録を完了する
  if (await limited(env, 'verify:' + ip, 30, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const row0 = typeof b.token === 'string' ? await env.DB.prepare('SELECT user_id FROM tokens WHERE hash = ? AND kind = ?').bind(await sha256(b.token), 'verify').first() : null;
  const u0 = row0 ? await env.DB.prepare('SELECT email_enc, verified_at FROM users WHERE id = ?').bind(row0.user_id).first() : null;
  const email = u0 ? await decryptEmail(env, u0.email_enc) : '';
  const prob = passwordProblem(b.password, email);
  if (prob) return err(prob);
  if (await pwned(b.password)) return err('このパスワードは過去に流出したパスワードの一覧に含まれています。別のパスワードにしてください。');
  const row = await useToken(env, b.token, 'verify');
  if (!row) return err('このURLは無効か、有効期限が切れています。新規登録の画面からもう一度メールを送ってください。');
  const salt = b64(rand(16));
  const t = now();
  await env.DB.prepare('UPDATE users SET pw_hash = ?, pw_salt = ?, pw_iter = ?, pw_changed_at = ?, verified_at = COALESCE(verified_at, ?), email_ok_at = ?, failed = 0, locked_until = 0 WHERE id = ?')
    .bind(await hashPassword(env, b.password, salt, PBKDF2_ITER), salt, PBKDF2_ITER, t, t, t, row.user_id).run();
  await env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(row.user_id).run();
  if (!u0.verified_at) await later(ctx, notifySignup(env));
  return json({ ok: true }, 200, { 'Set-Cookie': await startSession(env, row.user_id) });
}

const later = (ctx, pr) => { const q = pr.catch((e) => console.log('later failed', e && e.name)); if (ctx && ctx.waitUntil) { ctx.waitUntil(q); return null; } return q; };
async function resend(req, env, ip, ctx) {
  if (await limited(env, 'resend:' + ip, 5, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  const email = String(b.email || '').trim().toLowerCase();
  if (mailOn(env) && (await mailCount(env)) >= MAIL_SIGNUP_MAX) return err(MAIL_FULL, 503);
  if (EMAIL_RE.test(email)) {
    const eh = await hmac(env, 'email:' + email);
    if (!(await limited(env, 'resend-mail:' + eh, 3, 3600))) {
      const u = await env.DB.prepare('SELECT id, verified_at FROM users WHERE email_hmac = ?').bind(eh).first();
      if (u && !u.verified_at) await later(ctx, sendVerify(env, u.id, email));
    }
  }
  return json({ ok: true });
}

const LOGIN_FAIL = 'メールアドレスかパスワードが違います。';
async function login(req, env, ip) {
  if (await limited(env, 'login:' + ip, 30, 900)) return err('ログインの試行が続いたため、15分ほどお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip, 'login'))) return err('確認に失敗しました。もう一度お試しください。');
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
  if (u.totp_enabled_at) {
    const ticket = await issueToken(env, u.id, '2fa', 5);
    return json({ ok: false, need2fa: true, ticket, error: '認証アプリの6桁のコードを入れてください。' }, 200);
  }
  return json({ ok: true }, 200, { 'Set-Cookie': await startSession(env, u.id) });
}

// ---------- 2段階認証（認証アプリ・TOTP） ----------
const B32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
function b32enc(bytes) {
  let bits = 0, val = 0, out = '';
  for (const x of bytes) { val = (val << 8) | x; bits += 8; while (bits >= 5) { out += B32[(val >>> (bits - 5)) & 31]; bits -= 5; } }
  if (bits > 0) out += B32[(val << (5 - bits)) & 31];
  return out;
}
function b32dec(s) {
  let bits = 0, val = 0; const out = [];
  for (const c of s.replace(/=+$/, '').toUpperCase()) { const i = B32.indexOf(c); if (i < 0) continue; val = (val << 5) | i; bits += 5; if (bits >= 8) { out.push((val >>> (bits - 8)) & 255); bits -= 8; } }
  return new Uint8Array(out);
}
async function totpAt(secret, step) {
  const key = await crypto.subtle.importKey('raw', secret, { name: 'HMAC', hash: 'SHA-1' }, false, ['sign']);
  const msg = new Uint8Array(8); let x = step;
  for (let i = 7; i >= 0; i--) { msg[i] = x & 255; x = Math.floor(x / 256); }
  const h = new Uint8Array(await crypto.subtle.sign('HMAC', key, msg));
  const o = h[19] & 15;
  const n = ((h[o] & 127) << 24) | (h[o + 1] << 16) | (h[o + 2] << 8) | h[o + 3];
  return String(n % 1000000).padStart(6, '0');
}
// 合っていれば使った時間枠を返す（前後1枠まで許容・同じ枠の再利用は不可）
async function totpCheck(secret, code, lastStep) {
  if (!/^\d{6}$/.test(code)) return null;
  const cur = Math.floor(now() / 30000);
  for (const d of [0, -1, 1]) {
    const st = cur + d;
    if (lastStep && st <= lastStep) continue;
    if (timingSafeEqual(await totpAt(secret, st), code)) return st;
  }
  return null;
}
async function encSecret(env, userId, raw) { const { master } = await keys(env); const w = await aesEncrypt(master, raw, 'totp:' + userId); return w.iv + '.' + b64(w.ct); }
async function decSecret(env, userId, s) { const { master } = await keys(env); const [iv, ct] = s.split('.'); return aesDecrypt(master, iv, unb64(ct), 'totp:' + userId); }
function newRecoveryCodes() {
  const A = 'abcdefghjkmnpqrstuvwxyz23456789';
  return Array.from({ length: 10 }, () => Array.from(rand(10), (x) => A[x % A.length]).join('').replace(/^(.{5})/, '$1-'));
}
// コード（6桁）または予備コードを確かめる。合えば true（予備コードは使い切り）
async function secondFactor(env, u, input) {
  const code = String(input || '').trim().replace(/\s/g, '');
  if (/^\d{6}$/.test(code)) {
    const st = await totpCheck(await decSecret(env, u.id, u.totp_enc), code, u.totp_last_step);
    if (st == null) return false;
    const r = await env.DB.prepare('UPDATE users SET totp_last_step = ? WHERE id = ? AND (totp_last_step IS NULL OR totp_last_step < ?)').bind(st, u.id, st).run();
    return !!(r.meta && r.meta.changes === 1);
  }
  const norm = code.toLowerCase();
  if (!/^[a-z0-9]{5}-?[a-z0-9]{5}$/.test(norm)) return false;
  const h = await hmac(env, 'rc:' + u.id + ':' + norm.replace('-', ''));
  const list = JSON.parse(u.recovery_json || '[]');
  const i = list.indexOf(h);
  if (i < 0) return false;
  list.splice(i, 1);
  await env.DB.prepare('UPDATE users SET recovery_json = ? WHERE id = ?').bind(JSON.stringify(list), u.id).run();
  const email = await decryptEmail(env, u.email_enc);
  await sendMail(env, email, '【BPI】予備コードでログインしました', `予備コードを1つ使ってログインしました（残り${list.length}個）。\n\n心当たりがない場合は、すぐにパスワードを再設定し、お問い合わせください。` + FOOT);
  return true;
}

async function twofaLogin(req, env, ip) {
  if (await limited(env, '2fa:' + ip, 30, 900)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (typeof b.ticket !== 'string' || b.ticket.length < 30 || b.ticket.length > 60) return err('最初からログインし直してください。', 401);
  const th = await sha256(b.ticket);
  if (await limited(env, '2fa-t:' + th, 5, 600)) return err('コードの入力が続いたため、最初からログインし直してください。', 429);
  const row = await env.DB.prepare('SELECT * FROM tokens WHERE hash = ? AND kind = ?').bind(th, '2fa').first();
  if (!row || row.used_at || row.expires_at < now()) return err('時間切れです。最初からログインし直してください。', 401);
  const u = await env.DB.prepare('SELECT * FROM users WHERE id = ?').bind(row.user_id).first();
  if (!u || !u.totp_enabled_at) return err('最初からログインし直してください。', 401);
  if (!(await secondFactor(env, u, b.code))) return err('コードが違います。');
  if (!(await useToken(env, b.ticket, '2fa'))) return err('最初からログインし直してください。', 401);
  return json({ ok: true }, 200, { 'Set-Cookie': await startSession(env, u.id) });
}

async function twofaSetup(req, env, u) {
  const b = await readJson(req);
  const h = await hashPassword(env, String(b.password || ''), u.pw_salt, u.pw_iter);
  if (!timingSafeEqual(h, u.pw_hash)) return err('パスワードが違います。');
  if (u.totp_enabled_at) return err('すでに設定されています。');
  const raw = rand(20);
  await env.DB.prepare('UPDATE users SET totp_pending_enc = ? WHERE id = ?').bind(await encSecret(env, u.id, raw), u.id).run();
  const secret = b32enc(raw);
  const email = await decryptEmail(env, u.email_enc);
  const uri = 'otpauth://totp/' + encodeURIComponent('BPI:' + email) + '?secret=' + secret + '&issuer=BPI&algorithm=SHA1&digits=6&period=30';
  return json({ ok: true, secret, uri });
}
async function twofaEnable(req, env, u) {
  if (await limited(env, '2fa-en:' + u.id, 10, 600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!u.totp_pending_enc) return err('最初からやり直してください。');
  const raw = await decSecret(env, u.id, u.totp_pending_enc);
  const st = await totpCheck(raw, String(b.code || '').trim(), null);
  if (st == null) return err('コードが違います。認証アプリに表示されている6桁を入れてください。');
  const codes = newRecoveryCodes();
  const hashes = [];
  for (const c of codes) hashes.push(await hmac(env, 'rc:' + u.id + ':' + c.replace('-', '')));
  await env.DB.prepare('UPDATE users SET totp_enc = ?, totp_pending_enc = NULL, totp_enabled_at = ?, totp_last_step = ?, recovery_json = ? WHERE id = ?')
    .bind(await encSecret(env, u.id, raw), now(), st, JSON.stringify(hashes), u.id).run();
  await env.DB.prepare('DELETE FROM sessions WHERE user_id = ?').bind(u.id).run();
  const email = await decryptEmail(env, u.email_enc);
  await sendMail(env, email, '【BPI】2段階認証を設定しました', 'ログインのときに、パスワードに加えて認証アプリのコードが必要になりました。\n\n心当たりがない場合は、すぐにパスワードを再設定し、お問い合わせください。' + FOOT);
  return json({ ok: true, recovery: codes }, 200, { 'Set-Cookie': await startSession(env, u.id) });
}
async function twofaDisable(req, env, u) {
  const b = await readJson(req);
  const h = await hashPassword(env, String(b.password || ''), u.pw_salt, u.pw_iter);
  if (!timingSafeEqual(h, u.pw_hash)) return err('パスワードが違います。');
  if (!u.totp_enabled_at) return err('設定されていません。');
  if (!(await secondFactor(env, u, b.code))) return err('コードが違います。');
  await env.DB.prepare('UPDATE users SET totp_enc = NULL, totp_pending_enc = NULL, totp_enabled_at = NULL, totp_last_step = NULL, recovery_json = NULL WHERE id = ?').bind(u.id).run();
  const email = await decryptEmail(env, u.email_enc);
  await sendMail(env, email, '【BPI】2段階認証を解除しました', '2段階認証を解除しました。ログインはパスワードだけになります。\n\n心当たりがない場合は、すぐにパスワードを再設定し、お問い合わせください。' + FOOT);
  return json({ ok: true });
}

// ---------- 書き出し ----------
async function exportData(env, u) {
  const dek = await userDek(env, u);
  const rows = await env.DB.prepare('SELECT k, at, iv, ct FROM kv WHERE user_id = ?').bind(u.id).all();
  const records = {};
  for (const r of rows.results || []) {
    try { records[r.k] = JSON.parse(dec.decode(await aesDecrypt(dek, r.iv, new Uint8Array(r.ct), u.id + '|' + r.k))); } catch (e) {}
  }
  const fr = await env.DB.prepare('SELECT id, mime, iv, ct, created_at FROM files WHERE user_id = ? ORDER BY created_at').bind(u.id).all();
  const files = []; let total = 0;
  for (const f of fr.results || []) {
    const item = { id: f.id, type: f.mime, savedAt: new Date(f.created_at).toISOString() };
    if (total < 40 * 1024 * 1024) {
      const plain = await aesDecrypt(dek, f.iv, new Uint8Array(f.ct), u.id + '|file|' + f.id);
      total += plain.byteLength;
      let bin = ''; for (let i = 0; i < plain.length; i += 32768) bin += String.fromCharCode(...plain.subarray(i, i + 32768));
      item.base64 = btoa(bin);
    } else item.note = '容量が大きいため、この写真は含めていません。お問い合わせください。';
    files.push(item);
  }
  const out = {
    service: 'BirthPrep Intelligence（BPI）', exportedAt: new Date().toISOString(),
    account: { email: await decryptEmail(env, u.email_enc), registeredAt: new Date(u.created_at).toISOString(), consentVersion: u.consent_ver, partnerConsentConfirmedAt: u.partner_consent_at ? new Date(u.partner_consent_at).toISOString() : null },
    records, files,
  };
  return new Response(JSON.stringify(out, null, 1), { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Content-Disposition': 'attachment; filename="bpi-export-' + new Date().toISOString().slice(0, 10) + '.json"', ...SEC_HEADERS } });
}

async function forgot(req, env, ip, ctx) {
  if (!mailOn(env)) return err('復旧コードで再設定してください。');
  if (await limited(env, 'forgot:' + ip, 5, 3600)) return err('しばらくお待ちください。', 429);
  const b = await readJson(req);
  if (!(await turnstileOk(env, b.turnstile, ip, 'forgot'))) return err('確認に失敗しました。もう一度お試しください。');
  const email = String(b.email || '').trim().toLowerCase();
  if ((await mailCount(env)) >= MAIL_DAY_MAX) return err(MAIL_FULL, 503);
  if (EMAIL_RE.test(email)) {
    const eh = await hmac(env, 'email:' + email);
    if (!(await limited(env, 'forgot-mail:' + eh, 3, 3600))) {
      const u = await env.DB.prepare('SELECT id, email_ok_at FROM users WHERE email_hmac = ?').bind(eh).first();
      if (u && u.email_ok_at) { // メールで本人確認が済んだ会員だけ（未確認の登録を他人が引き継げないようにする）
        await later(ctx, issueToken(env, u.id, 'reset', RESET_MIN).then((t) => sendMail(env, email, '【BPI】パスワードの再設定',
          `パスワード再設定のご依頼を受け付けました。\n\n下のURLを開いて、新しいパスワードを設定してください（${RESET_MIN}分有効・1回限り）。\n\n${ORIGIN}/reset#t=${t}\n\nご依頼に心当たりがない場合は、このメールを破棄してください。パスワードは変わりません。` + FOOT)));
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
