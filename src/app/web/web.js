// BPI ブラウザ版：アプリの保存先を BPI のサーバー（/api/app/...）につなぐ。
// runtime.js が使う window.claude.use('db' | 'assets') と同じ形で用意する。
(function () {
  const H = { 'Content-Type': 'application/json', 'X-BPI': '1' };
  const gone = () => { location.replace('/'); };
  async function call(method, path, body, raw) {
    const r = await fetch(path, {
      method, credentials: 'same-origin', cache: 'no-store',
      headers: raw ? { 'Content-Type': raw.type || 'application/octet-stream', 'X-BPI': '1' } : H,
      body: raw ? raw : body === undefined ? undefined : JSON.stringify(body),
    });
    if (r.status === 401) { gone(); throw new Error('401'); }
    if (!r.ok) { let m = ''; try { m = (await r.json()).error; } catch (e) {} throw new Error(m || String(r.status)); }
    return r.json();
  }

  // "family" コレクションの代わり：キーごとに暗号化して保存される
  const listeners = [];
  let last = '';
  async function pull() {
    const j = await call('GET', '/api/app/state');
    const docs = Object.keys(j.keys || {}).map(k => ({ id: k, data: () => j.keys[k] }));
    const sig = JSON.stringify(j.keys || {});
    if (sig === last && listeners.every(l => l.seen)) return;
    last = sig;
    listeners.forEach(l => { l.seen = true; try { l.cb({ docs, metadata: { fromCache: false } }); } catch (e) { console.warn(e); } });
  }
  const db = {
    collection() {
      return {
        onSnapshot(cb, onErr) {
          const l = { cb, seen: false };
          listeners.push(l);
          pull().catch(e => onErr && onErr(e));
          return () => { const i = listeners.indexOf(l); if (i >= 0) listeners.splice(i, 1); };
        },
      };
    },
    doc(path) {
      const k = path.split('/')[1] === 'feed' ? 'feed' : path.split('/')[1];
      return { set: (obj) => call('PUT', '/api/app/state/' + encodeURIComponent(k), { at: obj.at || Date.now(), data: obj.data !== undefined ? obj.data : obj.items }) };
    },
  };
  // 別の端末での変更を取り込む（画面に戻ったとき・2分ごと）
  document.addEventListener('visibilitychange', () => { if (!document.hidden && listeners.length) pull().catch(() => {}); });
  setInterval(() => { if (!document.hidden && listeners.length) pull().catch(() => {}); }, 120000);

  const assets = { upload: (blob) => call('POST', '/api/app/files', undefined, blob) };

  window.claude = { use: (name) => Promise.resolve(name === 'db' ? db : name === 'assets' ? assets : null) };
  window.BPI_API = call;
})();
