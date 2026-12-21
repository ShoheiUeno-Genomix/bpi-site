// BirthPrep Intelligence runtime: renders the design's markup with its Component class,
// and keeps the family's data saved (this browser + the app's database).
class DCLogic {
  constructor(props) { this.props = props || {}; this.state = {}; }
  setState(o) {
    const next = typeof o === 'function' ? o(this.state) : o;
    this.state = Object.assign({}, this.state, next);
    FT.schedule();
  }
}

const FT = (() => {
  const KEY = 'dayzero:v1';
  const DOC = 'family/state';
  // What is kept between visits. Screen state (open tab, sheets) is not.
  const KEEP = ['done', 'weights', 'meals', 'ate', 'baths', 'wishes', 'prof', 'aiTool', 'visits', 'labs', 'qDone', 'age', 'pal', 'receipts', 'onboarded', 'ownerData', 'sampleMode'];
  let comp = null, root = null, tpl = null, queued = false, saveTimer = null, db = null, writing = false, again = false;

  // ---------- template rendering ----------
  const lookup = (scope, path) => {
    path = path.trim();
    if (path === 'false') return false;
    if (path === 'true') return true;
    const parts = path.split('.');
    let v = scope[parts[0]];
    for (let i = 1; i < parts.length && v != null; i++) v = v[parts[i]];
    return v;
  };
  const one = /^\{\{([^}]*)\}\}$/;
  const fill = (str, scope) => str.replace(/\{\{([^}]*)\}\}/g, (m, p) => {
    const v = lookup(scope, p);
    return v == null || v === false ? '' : String(v);
  });

  function build(node, scope, parent) {
    if (node.nodeType === 3) {
      const t = node.nodeValue;
      parent.appendChild(document.createTextNode(t.indexOf('{{') < 0 ? t : fill(t, scope)));
      return;
    }
    if (node.nodeType !== 1) return;
    const tag = node.localName;
    if (tag === 'sc-for') {
      const m = one.exec((node.getAttribute('list') || '').trim());
      const list = m ? lookup(scope, m[1]) : null;
      const as = node.getAttribute('as') || 'item';
      if (Array.isArray(list)) list.forEach((item, i) => {
        const child = Object.create(scope);
        child[as] = item; child[as + 'Index'] = i;
        node.childNodes.forEach(n => build(n, child, parent));
      });
      return;
    }
    if (tag === 'sc-if') {
      const m = one.exec((node.getAttribute('value') || '').trim());
      if (m && lookup(scope, m[1])) node.childNodes.forEach(n => build(n, scope, parent));
      return;
    }
    const el = document.createElementNS(node.namespaceURI, node.localName);
    for (const a of Array.from(node.attributes)) {
      const name = a.name;
      if (name.indexOf('hint-') === 0) continue;
      const m = one.exec(a.value.trim());
      if (name === 'data-opts' && m) {
        const opts = lookup(scope, m[1]) || [];
        opts.forEach(o => { const op = document.createElement('option'); op.value = o.v; op.textContent = o.l; if (o.sel) { op.selected = true; op.setAttribute('selected', 'selected'); } el.appendChild(op); });
        continue;
      }
      if (name.length > 2 && name.indexOf('on') === 0 && m) {
        const fn = lookup(scope, m[1]);
        if (typeof fn === 'function') (el._h || (el._h = {}))[name.slice(2)] = fn;
        continue;
      }
      const val = a.value.indexOf('{{') < 0 ? a.value : fill(a.value, scope);
      el.setAttribute(name, val);
    }
    const kids = node.localName === 'template' ? node.content.childNodes : node.childNodes;
    kids.forEach(n => build(n, scope, el));
    parent.appendChild(el);
  }

  function render() {
    queued = false;
    let vals;
    try { vals = comp.renderVals(); } catch (e) { console.error(e); return; }
    const next = document.createElement('div');
    next.id = 'app';
    tpl.childNodes.forEach(n => build(n, vals, next));
    if (root.querySelector('#boot')) { root.replaceChildren(...next.childNodes); }
    else {
      morphdom(root, next, {
        childrenOnly: true,
        onBeforeElUpdated(from, to) {
          from._h = to._h;
          // Keep folded sections open or closed as the person left them.
          if (from.tagName === 'DETAILS') { if (from.open) to.setAttribute('open', ''); else to.removeAttribute('open'); }
          // Don't overwrite what the person is typing right now.
          if (from === document.activeElement && (from.tagName === 'INPUT' || from.tagName === 'TEXTAREA') && from.type !== 'file') {
            to.value = from.value;
          }
          return true;
        }
      });
    }
    lastFeed = vals.noticeFeed || null; pushFeed(lastFeed);
    queueSave();
  }
  const schedule = () => { if (!queued) { queued = true; Promise.resolve().then(render); } };

  function dispatch(e) {
    let el = e.target;
    while (el && el !== root) {
      if (el._h && el._h[e.type]) { el._h[e.type](e); return; }
      el = el.parentNode;
    }
  }

  // ---------- saving & sharing ----------
  // Each kept key is its own document in the "family" collection, so two people
  // editing different things at once don't overwrite each other.
  const clean = v => JSON.stringify(v, (k, x) => (typeof x === 'string' && x.indexOf('blob:') === 0) ? '' : x);
  const toast = (msg, ms) => {
    const t = document.getElementById('sync'); if (!t) return;
    t.textContent = msg; t.classList.add('on');
    clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove('on'), ms || 1600);
  };
  let saved = {}, atMap = {}, dirty = new Set(), assets = null, uploading = new Set(), feedSaved = '';
  const snapshotKeys = () => { const o = {}; for (const k of KEEP) if (comp.state[k] !== undefined) o[k] = clean(comp.state[k]); return o; };
  function local() {
    try {
      const data = {}; for (const k of KEEP) if (saved[k] !== undefined) data[k] = JSON.parse(saved[k]);
      localStorage.setItem(KEY, JSON.stringify({ v: 2, atMap, data }));
    } catch (e) {}
  }
  function queueSave() {
    uploadPhotos();
    const now = snapshotKeys(); let changed = false;
    for (const k in now) if (now[k] !== saved[k]) { saved[k] = now[k]; atMap[k] = Date.now(); dirty.add(k); changed = true; }
    if (!changed) return;
    local();
    clearTimeout(saveTimer);
    saveTimer = setTimeout(pushDb, 800);
  }
  async function pushDb() {
    if (!db || !dirty.size) return;
    if (writing) { again = true; return; }
    writing = true;
    const keys = Array.from(dirty); dirty.clear();
    let ok = true;
    for (const k of keys) {
      try { await db.doc('family/' + k).set({ v: 2, at: atMap[k], data: JSON.parse(saved[k]) }); }
      catch (e) { ok = false; dirty.add(k); console.warn('save failed', k, e); }
    }
    toast(ok ? '保存しました' : '保存できませんでした（この端末には残っています）', ok ? 1200 : 2600);
    writing = false;
    if (again || (!ok && false)) { again = false; pushDb(); }
  }
  function applyKey(k, data, at) {
    comp.state = Object.assign({}, comp.state, { [k]: data });
    saved[k] = clean(data); atMap[k] = at;
  }

  // Photos taken in the app are uploaded, and the saved record keeps the upload's address.
  async function shrink(file) {
    try {
      if (!/^image\//.test(file.type) || file.type === 'image/gif') return file;
      const bmp = await createImageBitmap(file);
      const k = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
      const c = document.createElement('canvas'); c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
      c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
      return await new Promise(r => c.toBlob(b => r(b || file), 'image/jpeg', 0.82));
    } catch (e) { return file; }
  }
  function blobUrls() {
    const out = [], st = comp.state;
    (st.visits || []).forEach(v => (v.imgs || []).forEach(im => im && typeof im.u === 'string' && im.u.indexOf('blob:') === 0 && out.push(im.u)));
    (st.receipts || []).forEach(r => r && typeof r.img === 'string' && r.img.indexOf('blob:') === 0 && out.push(r.img));
    return out;
  }
  function swap(from, to) {
    const st = comp.state, rep = x => x === from ? to : x;
    const visits = (st.visits || []).map(v => Object.assign({}, v, { imgs: (v.imgs || []).map(im => Object.assign({}, im, { u: rep(im.u) })) }));
    const receipts = (st.receipts || []).map(r => Object.assign({}, r, { img: rep(r.img) }));
    comp.state = Object.assign({}, st, { visits, receipts });
    schedule();
  }
  function uploadPhotos() {
    if (!assets) return;
    const files = window.__dzFiles || {};
    for (const u of blobUrls()) {
      if (uploading.has(u) || !files[u]) continue;
      uploading.add(u);
      toast('写真を保存しています…', 4000);
      shrink(files[u]).then(b => assets.upload(b)).then(r => { swap(u, r.url || ('/_blob/' + r.id)); toast('写真を保存しました', 1400); })
        .catch(e => { console.warn(e); uploading.delete(u); toast('写真を保存できませんでした', 2600); });
    }
  }

  // What the evening notification reads: upcoming visits, milestones and deadlines.
  function pushFeed(feed) {
    if (!db || !Array.isArray(feed)) return;
    const j = JSON.stringify(feed);
    if (j === feedSaved) return;
    feedSaved = j;
    db.doc('notices/feed').set({ v: 1, at: Date.now(), items: feed }).catch(e => { feedSaved = ''; console.warn(e); });
  }

  async function connect() {
    try {
      if (!window.claude || !window.claude.use) { obReady(); return; }
      window.claude.use('assets').then(a => { assets = a; uploadPhotos(); }).catch(() => {});
      db = await window.claude.use('db');
      if (!db) { obReady(); return; }
      const timer = setTimeout(() => toast('保存先に接続できません（この端末に保存中）', 2600), 10000);
      db.collection('family').onSnapshot(qs => {
        clearTimeout(timer);
        if (qs.metadata && qs.metadata.fromCache) return;
        if (qs.docs.length) hadData = true;
        let changed = false; const seen = new Set(); let legacy = null;
        qs.docs.forEach(d => {
          if (d.id === 'state') { legacy = d.data(); return; } // first version kept everything in one document
          const k = d.id; if (KEEP.indexOf(k) < 0) return; seen.add(k);
          const x = d.data();
          if (x && x.at > (atMap[k] || 0)) { applyKey(k, x.data, x.at); changed = true; }
          else if (x && x.at < (atMap[k] || 0) && saved[k] !== undefined) dirty.add(k);
        });
        if (legacy && legacy.data) for (const k of KEEP) if (!seen.has(k) && legacy.data[k] !== undefined && legacy.at > (atMap[k] || 0)) { applyKey(k, legacy.data[k], legacy.at); dirty.add(k); changed = true; }
        // Keys this device changed that the database doesn't have yet.
        for (const k in atMap) if (!seen.has(k) && atMap[k] && saved[k] !== undefined) dirty.add(k);
        if (changed) { local(); schedule(); if (startedAt && Date.now() - startedAt > 3000) toast('最新の内容に更新しました', 1600); }
        if (dirty.size) pushDb();
        obReady();
      }, err => { clearTimeout(timer); console.warn(err); obReady(); });
      if (lastFeed) pushFeed(lastFeed);
    } catch (e) { console.warn(e); obReady(); }
  }
  let startedAt = 0, lastFeed = null, hadData = false, obDone = false;
  // Decide once whether this is someone's first visit: show the setup only when nothing is saved anywhere.
  function obReady() {
    if (obDone) return; obDone = true;
    const st = comp.state; const o = { obReady: true };
    if (hadData && !st.onboarded) o.onboarded = true;
    comp.state = Object.assign({}, st, o);
    if (o.onboarded) queueSave();
    schedule();
  }

  function start(Component) {
    root = document.getElementById('app');
    tpl = document.getElementById('tpl').content;
    comp = new Component({});
    try {
      const raw = localStorage.getItem(KEY) || localStorage.getItem('fullterm:v1');
      if (raw) {
        const o = JSON.parse(raw), data = o.data || {}; if (Object.keys(data).length) hadData = true;
        for (const k of KEEP) if (data[k] !== undefined) applyKey(k, data[k], (o.atMap && o.atMap[k]) || o.at || 1);
      }
    } catch (e) {}
    saved = Object.assign(snapshotKeys(), saved);
    startedAt = Date.now();
    for (const t of ['click', 'change']) root.addEventListener(t, dispatch);
    render();
    connect();
    if (hadData) obReady(); else setTimeout(obReady, 4000);
  }

  return { start, schedule };
})();
