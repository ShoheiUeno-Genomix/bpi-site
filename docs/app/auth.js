// BPI ブラウザ版：ログイン・新規登録・復旧コードでの再設定・アカウント（2026-12-22 確認メールをやめた）
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const call = window.BPI_API;
  const api = async (method, path, body) => {
    const r = await fetch(path, { method, credentials: 'same-origin', cache: 'no-store', headers: { 'Content-Type': 'application/json', 'X-BPI': '1' }, body: body ? JSON.stringify(body) : undefined });
    let j = {}; try { j = await r.json(); } catch (e) {}
    return { ok: r.ok && j.ok !== false, status: r.status, j, unverified: r.headers.get('X-BPI-Unverified') === '1' };
  };
  const auth = $('#auth');
  // ---- Turnstile（ロボット対策）。サイトキーは公開用の値 ----
  const TS_KEY = '0x4AAAAAAG7gs4omeesIQKGw';
  const tsIds = {}, tsReady = {};
  // いま表示している画面の分だけ動かす
  function tsShow() {
    if (!window.turnstile) return;
    const el = document.querySelector('.au-s:not([hidden]) .ts'); if (!el) return;
    const k = el.dataset.k || el.dataset.action;
    if (tsIds[k] == null) tsIds[k] = window.turnstile.render(el, { sitekey: TS_KEY, action: el.dataset.action, appearance: 'interaction-only', language: 'ja' });
  }
  function tsInit() {
    if (!TS_KEY || window.turnstile) return;
    window.__tsReady = tsShow;
    const sc = document.createElement('script');
    sc.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=__tsReady';
    sc.async = true; sc.onerror = () => { tsReady.failed = true; }; document.head.appendChild(sc);
  }
  // 確認が終わるまで待ってから送る（終わる前に押されても失敗にしない）。人の操作が必要なときのため長めに待つ
  async function tsToken(k) {
    for (let i = 0; i < 150 && !tsReady.failed; i++) {
      tsShow();
      try { const t = window.turnstile && tsIds[k] != null && window.turnstile.getResponse(tsIds[k]); if (t) return t; } catch (e) {}
      await new Promise((ok) => setTimeout(ok, 200));
    }
    return undefined;
  }
  const tsReset = (a) => { try { if (window.turnstile && tsIds[a] != null) window.turnstile.reset(tsIds[a]); } catch (e) {} };
  let mail = false; // メール確認あり（サーバーの設定で決まる）
  let ticket = null;
  const PW_RULE = 'パスワードは8文字以上で、英字の大文字と小文字を両方入れてください。';
  const pwBad = (v) => [...v].length < 8 || !/[A-Z]/.test(v) || !/[a-z]/.test(v);
  let token = null, lastEmail = '';

  function show(id) {
    auth.hidden = false;
    document.querySelectorAll('.au-s').forEach(s => { s.hidden = s.id !== id; });
    document.querySelectorAll('.au-err,.au-ok').forEach(e => { e.textContent = ''; });
    const f = $('#' + id + ' input'); if (f && matchMedia('(pointer:fine)').matches) setTimeout(() => f.focus(), 50);
    window.scrollTo(0, 0);
    tsShow();
  }
  function route() {
    const h = location.hash.replace('#', '');
    if (h === 'signup') show(mail ? 's-signup-m' : 's-signup');
    else if (h === 'forgot') show(mail ? 's-forgot-m' : 's-forgot');
    else if (h === 'recover') show('s-forgot');
    else show('s-login');
  }
  const busy = (form, on) => { const b = form.querySelector('[type=submit]'); if (b) b.disabled = on; };
  const errOf = (r) => (r.j && r.j.error) || (r.status === 429 ? 'しばらくお待ちください。' : '通信に失敗しました。もう一度お試しください。');

  // パスワードの表示・非表示
  document.addEventListener('click', (e) => {
    const t = e.target.closest('.pw-t'); if (!t) return;
    const i = t.parentNode.querySelector('input'); const v = i.type === 'password';
    i.type = v ? 'text' : 'password'; t.textContent = v ? '隠す' : '表示'; t.setAttribute('aria-label', v ? 'パスワードを隠す' : 'パスワードを表示');
  });

  $('#f-login').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    const email = f.email.value.trim(), password = f.password.value;
    if (!email || !password) { er.textContent = 'メールアドレスとパスワードを入れてください。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/login', { email, password, turnstile: await tsToken('login') }); busy(f, false); tsReset('login');
    if (r.ok) { f.reset(); startApp(); return; }
    if (r.j && r.j.need2fa) { ticket = r.j.ticket; f.reset(); show('s-2fa'); return; }
    if (r.unverified) { lastEmail = email; $('.sent-to').textContent = email; show('s-sent'); $('#s-sent .au-ok').textContent = 'メールアドレスの確認がまだです。届いたメールのURLを開いてください。'; return; }
    er.textContent = errOf(r);
  });

  $('#f-signup').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    const email = f.email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { er.textContent = 'メールアドレスの形式を確認してください。'; return; }
    if (pwBad(f.password.value)) { er.textContent = PW_RULE; return; }
    if (f.password.value !== f.password2.value) { er.textContent = '確認用のパスワードが一致しません。'; return; }
    if (!f.agreeTerms.checked || !f.agreeHealth.checked) { er.textContent = '2つの同意にチェックを入れてください。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/signup', { email, password: f.password.value, agreeTerms: true, agreeHealth: true, turnstile: await tsToken('signup') }); busy(f, false); tsReset('signup');
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); showRec(r.j.recovery, '登録が完了しました', true);
  });

  // 復旧コードの表示（登録直後・再設定直後）
  let recThen = null;
  function showRec(code, title, thenApp) {
    show('s-rec'); $('.rec-h').textContent = title; $('.rec-code').textContent = code;
    $('#c-rec').checked = false; $('#b-rec-go').disabled = true; $('#b-rec-copy').textContent = 'コードをコピー';
    $('#b-rec-go').textContent = thenApp ? 'はじめる' : 'ログイン画面へ'; recThen = thenApp;
  }
  $('#c-rec').addEventListener('change', (e) => { $('#b-rec-go').disabled = !e.target.checked; });
  $('#b-rec-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('.rec-code').textContent); $('#b-rec-copy').textContent = 'コピーしました'; } catch (e) { $('#b-rec-copy').textContent = 'コピーできませんでした。書き写してください'; }
  });
  $('#b-rec-go').addEventListener('click', () => { $('.rec-code').textContent = ''; if (recThen) startApp(); else { location.hash = 'login'; show('s-login'); } });

  $('#f-signup-m').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    const email = f.email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { er.textContent = 'メールアドレスの形式を確認してください。'; return; }
    if (!f.agreeTerms.checked || !f.agreeHealth.checked) { er.textContent = '2つの同意にチェックを入れてください。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/signup', { email, agreeTerms: true, agreeHealth: true, turnstile: await tsToken('signup-m') }); busy(f, false); tsReset('signup-m');
    if (!r.ok) { er.textContent = errOf(r); return; }
    lastEmail = email; f.reset(); $('.sent-to').textContent = email; show('s-sent');
  });

  $('#f-forgot-m').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    const email = f.email.value.trim();
    if (!email) { er.textContent = 'メールアドレスを入れてください。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/forgot', { email, turnstile: await tsToken('forgot-m') }); busy(f, false); tsReset('forgot-m');
    if (!r.ok) { er.textContent = errOf(r); return; }
    $('#s-forgot-m .au-ok').textContent = '登録があるアドレスであれば、再設定のメールをお送りしました。メールのURLを開いてください。';
  });

  $('#f-2fa').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    const code = f.code.value.trim();
    if (!code) { er.textContent = 'コードを入れてください。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/2fa/login', { ticket, code }); busy(f, false);
    if (r.ok) { ticket = null; f.reset(); startApp(); return; }
    er.textContent = errOf(r);
    if (r.status === 401 || r.status === 429) { ticket = null; setTimeout(() => show('s-login'), 2500); }
  });

  $('#b-resend').addEventListener('click', async (e) => {
    const b = e.target; b.disabled = true;
    const r = await api('POST', '/api/auth/resend', { email: lastEmail });
    $('#s-sent .au-ok').textContent = r.ok ? '送り直しました（未確認のアドレスの場合）。' : errOf(r);
    setTimeout(() => { b.disabled = false; }, 30000);
  });

  $('#f-forgot').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    const email = f.email.value.trim(), code = f.code.value.trim();
    if (!email || !code) { er.textContent = 'メールアドレスと復旧コードを入れてください。'; return; }
    if (pwBad(f.password.value)) { er.textContent = PW_RULE; return; }
    if (f.password.value !== f.password2.value) { er.textContent = '確認用のパスワードが一致しません。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/recover', { email, code, password: f.password.value, turnstile: await tsToken('forgot') }); busy(f, false); tsReset('forgot');
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); showRec(r.j.recovery, 'パスワードを再設定しました', false);
    $('#s-rec .au-lead').innerHTML = '使った復旧コードは無効になりました。<strong>新しい復旧コード</strong>を保存してください。<strong>この画面を閉じると二度と表示されません。</strong>';
  });

  $('#f-reset').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    if (pwBad(f.password.value)) { er.textContent = PW_RULE; return; }
    if (f.password.value !== f.password2.value) { er.textContent = '確認用のパスワードが一致しません。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/reset', { token, password: f.password.value }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.hidden = true; token = null;
    $('#s-reset .au-ok').innerHTML = 'パスワードを変更しました。<a href="/#login">ログインする</a>';
  });

  async function doVerify() {
    show('s-verify');
    const r = await api('POST', '/api/auth/peek', { token, kind: 'verify' });
    if (!r.ok) { $('.v-msg').textContent = 'このURLは無効か、有効期限が切れています。新規登録の画面からもう一度メールを送ってください。'; $('#f-verify').hidden = true; $('.v-bad').hidden = false; }
  }
  $('#f-verify').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    if (pwBad(f.password.value)) { er.textContent = PW_RULE; return; }
    if (f.password.value !== f.password2.value) { er.textContent = '確認用のパスワードが一致しません。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/verify', { token, password: f.password.value }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    token = null; f.reset(); startApp();
  });

  // ---- アプリ本体 ----
  let started = false;
  async function startApp() {
    const me = await api('GET', '/api/auth/me');
    if (!me.ok) { route(); return; }
    auth.hidden = true;
    history.replaceState(null, '', '/');
    $('#appwrap').hidden = false;
    // はじめの設定が終わってからアカウントのボタンを出す
    const tick = () => { const st = window.__bpi && window.__bpi.state; $('#acct-open').hidden = !(st && st.onboarded); };
    tick(); setInterval(tick, 800);
    $('.ac-mail').textContent = 'ログイン中：' + me.j.email;
    const pc = !!me.j.partnerConsent;
    $('.ac-pc-st').textContent = pc ? '確認済みです。パートナーの記録を保存できます。' : 'まだ確認できていません。確認できるまで、パートナーの記録は保存されません。';
    $('.ac-pc-how').hidden = pc;
    $('.pc-code').textContent = me.j.partnerCode || '';
    tfState(me.j.twofa, me.j.recoveryLeft);
    $('#rec-badge').textContent = me.j.hasPwRecovery ? '発行済み' : '未発行';
    if (!me.j.hasPwRecovery && !me.j.emailOk) $('#d-rec').open = true;
    const body = 'BPI（BirthPrep Intelligence）の個人情報の取扱いについて\n\n私は、BPIのプライバシーポリシーを読み、次のことに同意します。\n・パートナー（会員）が、私の妊娠・出産や健康に関する情報（出産予定日、出産予定の医療機関、働き方、体重、食事、妊婦健診の結果、医師の説明、医療費、写真など）をBPIに記録し、会員のアカウントで閲覧すること\n・GENOMIX合同会社が、BPIの提供と安全な運営のためにこれらの情報を取り扱うこと\n・保存と処理に米国のCloudflare, Inc.のサービスが使われ、日本国外で保存または処理されることがあること\n\n同意用コード：' + (me.j.partnerCode || '') + '\nお名前：\n会員の呼び方（例：夫）：\n\n同意はいつでも撤回できることを理解しています。';
    $('.pc-mail').setAttribute('href', 'mailto:info@genomix.co.jp?subject=' + encodeURIComponent('【BPI】パートナー本人の同意（' + (me.j.partnerCode || '') + '）') + '&body=' + encodeURIComponent(body));
    if (!started) { started = true; FT.start(Component); }
  }

  // ---- アカウント ----
  const ac = $('#acct');
  $('#acct-open').addEventListener('click', () => { ac.hidden = false; });
  ac.addEventListener('click', (e) => { if (e.target === ac || e.target.closest('.ac-x')) ac.hidden = true; });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') ac.hidden = true; });
  $('#b-logout').addEventListener('click', async () => { await api('POST', '/api/auth/logout'); location.replace('/'); });
  $('#b-logout-all').addEventListener('click', async () => {
    if (!confirm('ほかの端末も含めて、すべてログアウトしますか？')) return;
    await api('POST', '/api/auth/logout-all'); location.replace('/');
  });
  function tfState(on, left) {
    $('#tf-badge').textContent = on ? '設定済み' : '未設定';
    $('#tf-off').hidden = !!on; $('#tf-on').hidden = !on;
    $('.tf-left').textContent = on ? '設定済みです。ログインのときに認証アプリのコードが必要です（予備コードの残り：' + left + '個）。' : '';
  }
  $('#f-tf1').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f); er.textContent = '';
    busy(f, true); const r = await api('POST', '/api/auth/2fa/setup', { password: f.password.value }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); f.hidden = true;
    const qr = window.qrcode(0, 'M'); qr.addData(r.j.uri); qr.make();
    $('.tf-qr').innerHTML = qr.createSvgTag({ cellSize: 4, margin: 2, scalable: true });
    $('.tf-secret').textContent = r.j.secret.replace(/(.{4})/g, '$1 ').trim();
    $('#f-tf2').hidden = false;
  });
  $('#f-tf2').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f); er.textContent = '';
    busy(f, true); const r = await api('POST', '/api/auth/2fa/enable', { code: f.code.value.trim() }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); f.hidden = true; $('.tf-qr').innerHTML = ''; $('.tf-secret').textContent = '';
    $('.tf-list').textContent = r.j.recovery.join('\n'); $('#tf-codes').hidden = false;
    $('#tf-badge').textContent = '設定済み';
  });
  $('#b-tf-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('.tf-list').textContent); $('#b-tf-copy').textContent = 'コピーしました'; } catch (e) { $('#b-tf-copy').textContent = 'コピーできませんでした。手で書き写してください'; }
  });
  $('#f-tf-off').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f); er.textContent = '';
    busy(f, true); const r = await api('POST', '/api/auth/2fa/disable', { password: f.password.value, code: f.code.value.trim() }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); tfState(false, 0); $('#f-tf1').hidden = false; $('#tf-codes').hidden = true;
  });
  // 予備コードを表示した状態でシートを閉じたら、画面から消す
  ac.addEventListener('click', (e) => { if (e.target === ac || e.target.closest('.ac-x')) { if (!$('#tf-codes').hidden) { $('.tf-list').textContent = ''; $('#tf-codes').hidden = true; startApp(); } } });

  $('#f-recnew').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f); er.textContent = '';
    busy(f, true); const r = await api('POST', '/api/auth/recovery/new', { password: f.password.value }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); $('.recnew-code').textContent = r.j.recovery; $('#recnew-out').hidden = false; $('#rec-badge').textContent = '発行済み';
  });
  ac.addEventListener('click', (e) => { if (e.target === ac || e.target.closest('.ac-x')) { $('.recnew-code').textContent = ''; $('#recnew-out').hidden = true; } });

  $('#f-pw').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f), ok = $('.au-ok', f); er.textContent = ''; ok.textContent = '';
    if (pwBad(f.password.value)) { er.textContent = PW_RULE; return; }
    if (f.password.value !== f.password2.value) { er.textContent = '確認用のパスワードが一致しません。'; return; }
    busy(f, true); const r = await api('POST', '/api/auth/password', { current: f.current.value, password: f.password.value }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    f.reset(); ok.textContent = '変更しました。ほかの端末はログアウトされました。';
  });
  $('#f-del').addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.target; const er = $('.au-err', f);
    if (!confirm('アカウントと、すべての記録・写真を削除します。元に戻せません。よろしいですか？')) return;
    busy(f, true); const r = await api('POST', '/api/auth/delete', { password: f.password.value }); busy(f, false);
    if (!r.ok) { er.textContent = errOf(r); return; }
    location.replace('/');
  });

  // ---- 入口 ----
  (async () => {
  const cf = await api('GET', '/api/auth/config'); mail = !!cf.j.mail;
  tsInit();
  const m = location.hash.match(/^#t=([A-Za-z0-9_-]{30,60})$/);
  if (m) { token = m[1]; history.replaceState(null, '', location.pathname); }
  if (token && location.pathname.startsWith('/verify')) doVerify();
  else if (token && location.pathname.startsWith('/reset')) { show('s-reset'); api('POST', '/api/auth/peek', { token, kind: 'reset' }).then(r => { if (!r.ok) { $('#f-reset').hidden = true; $('#s-reset .au-ok').innerHTML = 'このURLは無効か、有効期限が切れています。<a href="/#forgot">もう一度再設定のメールを送る</a>'; } }); }
  else startApp();
  })();
  window.addEventListener('hashchange', () => { if (auth.hidden) return; route(); });
  void call;
})();
