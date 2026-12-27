// BPI ブラウザ版：端末の「戻る」・取り消し・下へスワイプで閉じる・Escキー（2026-12-27）
// 画面の移動だけを扱う。記録の中身は読まない・保存しない。
(function () {
  const OV = ['searchOpen', 'sheet', 'roadSel', 'ntOpen', 'vSheet', 'aiOpen', 'aiMode', 'food'];
  const has = (s) => OV.some((k) => s[k]);
  const main = () => document.querySelector('.rt main');
  const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
  let ready = false, applying = false, closing = false, comp = null, lastFocus = null;
  const pos = {};
  const after = (f) => requestAnimationFrame(() => requestAnimationFrame(f));
  const mark = (s) => ({ bpi: 1, tab: s.tab, ov: has(s) });
  const scrollTo = (y) => after(() => { const m = main(); if (m) m.scrollTop = y || 0; });

  // 画面が変わるたびに runtime.js から呼ばれる
  window.BPI_NAV = function (c, prev, next, given) {
    comp = c;
    if (!next.onboarded) return;
    if (!prev.onboarded || !ready) { ready = true; history.replaceState(mark(prev.onboarded ? prev : next), ''); if (!prev.onboarded) return; }
    const a = has(prev), b = has(next);
    if (!a && b) { lastFocus = document.activeElement; after(() => { const d = document.querySelector('.rt .ov .sh'); if (d) { d.scrollTop = 0; if (!d.contains(document.activeElement)) d.focus({ preventScroll: true }); } }); }
    if (a && !b && lastFocus) { const f = lastFocus; lastFocus = null; after(() => { if (document.contains(f)) f.focus({ preventScroll: true }); }); }
    if (prev.tab !== next.tab) { const m = main(); if (m) pos[prev.tab] = m.scrollTop; if (!applying) scrollTo(0); }
    if (!applying) {
      if (prev.tab !== next.tab) { if (a) history.replaceState(mark(next), ''); else history.pushState(mark(next), ''); }
      else if (!a && b) history.pushState(mark(next), '');
      else if (a && !b && history.state && history.state.ov) { closing = true; history.back(); }
    }
    // 完了・購入の印：押し間違いをすぐ戻せるようにする
    if (given && given.done && prev.done !== next.done) {
      const ks = new Set(Object.keys(prev.done || {}).concat(Object.keys(next.done || {})));
      const ch = [...ks].filter((k) => !!(prev.done || {})[k] !== !!(next.done || {})[k]);
      if (ch.length === 1) undo(ch[0], !!(prev.done || {})[ch[0]]);
    }
  };
  window.addEventListener('popstate', (e) => {
    if (closing) { closing = false; return; }
    const st = e.state; if (!comp || !st || !st.bpi) return;
    const o = { tab: st.tab }; OV.forEach((k) => { if (comp.state[k]) o[k] = null; });
    const back = comp.state.tab !== st.tab;
    applying = true; comp.setState(o); applying = false;
    if (st.ov) history.replaceState(mark(comp.state), '');
    if (back) scrollTo(pos[st.tab]);
  });

  // 取り消しの帯
  let bar = null, tm = 0;
  function undo(id, was) {
    if (!bar) {
      bar = document.createElement('div'); bar.id = 'undo'; bar.setAttribute('role', 'status');
      const s = document.createElement('span'), b = document.createElement('button'); b.type = 'button'; b.textContent = '元に戻す';
      bar.append(s, b); document.getElementById('appwrap').appendChild(bar);
    }
    if (undo.busy) return;
    bar.firstChild.textContent = was ? '未完了に戻しました' : '完了にしました';
    bar.lastChild.onclick = () => { undo.busy = true; comp.setState({ done: Object.assign({}, comp.state.done, { [id]: was }) }); undo.busy = false; bar.classList.remove('on'); };
    bar.classList.add('on'); clearTimeout(tm); tm = setTimeout(() => bar.classList.remove('on'), 5000);
  }

  const closeTop = () => { const o = document.querySelectorAll('.rt .ov'); const b = o.length && o[o.length - 1].querySelector(':scope > button'); if (b) { b.click(); return true; } return false; };
  document.addEventListener('keydown', (e) => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || '');
    const ac = document.getElementById('acct');
    if (e.key === 'Escape' && !e.isComposing && ac && ac.hidden) closeTop();
    if (e.key === '/' && !typing && comp && comp.state.onboarded && !has(comp.state) && ac && ac.hidden) { e.preventDefault(); const b = document.querySelector('.h-search'); if (b) b.click(); }
    // 開いている画面の外へフォーカスが出ないようにする
    if (e.key === 'Tab') {
      const o = document.querySelectorAll('.rt .ov'); if (!o.length || (ac && !ac.hidden)) return;
      const d = o[o.length - 1].querySelector('.sh'); if (!d) return;
      const f = [...d.querySelectorAll('button,a[href],input,select,textarea,summary')].filter((x) => x.offsetParent !== null);
      if (!f.length) return;
      const i = f.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && (i === f.length - 1 || i < 0)) { e.preventDefault(); f[0].focus(); }
    }
  });

  // スマホ：いちばん上から下へ引くと閉じる（入力中の画面は閉じない）
  let y0 = 0, x0 = 0, sh = null, dy = 0;
  document.addEventListener('touchstart', (e) => {
    sh = null; const t = e.target.closest && e.target.closest('.rt .ov .sh');
    if (!t || t.scrollTop > 0 || t.querySelector('textarea') || e.target.closest('input,select') || matchMedia('(min-width:1000px)').matches) return;
    sh = t; y0 = e.touches[0].clientY; x0 = e.touches[0].clientX; dy = 0;
  }, { passive: true });
  document.addEventListener('touchmove', (e) => {
    if (!sh) return; dy = e.touches[0].clientY - y0;
    if (dy < 0 || sh.scrollTop > 0 || Math.abs(e.touches[0].clientX - x0) > Math.abs(dy)) { sh.style.transform = ''; if (dy < 0) sh = null; return; }
    if (dy > 8) { sh.style.transition = 'none'; sh.style.transform = 'translateY(' + dy + 'px)'; if (e.cancelable) e.preventDefault(); }
  }, { passive: false });
  const end = () => { if (!sh) return; const s = sh; sh = null; if (dy > 110) { if (closeTop()) return; } s.style.transition = calm() ? 'none' : ''; s.style.transform = ''; };
  document.addEventListener('touchend', end); document.addEventListener('touchcancel', () => { dy = 0; end(); });
})();
