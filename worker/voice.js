// みんなの声（/minna）：投票の集計、Wikipediaの閲覧数、Xの投稿件数（鍵があるときだけ）
// 保存するのは「問い・選択肢・日付・票数」だけ。名前、メール、IPアドレスは保存しない。
const OPT = { kibun: "abcdef", tsuwari: "abcdefgh", kotoba: "abcdef", makaseru: "abcdefg", saisho: "abcdefg", yasumi: "abcdef" };
const MULTI = new Set(["tsuwari"]);
const WIKI = ["妊娠", "出産", "つわり", "無痛分娩", "帝王切開", "母子健康手帳", "出生届", "児童手当", "育児休業", "助産師", "葉酸", "双生児", "母乳", "粉ミルク", "離乳食", "夜泣き", "お宮参り", "お食い初め", "帯祝い", "マタニティマーク", "イクメン", "命名", "ベビーカー", "胎動"];
const XQ = [["妊婦 ごはん", "妊婦さんのごはん"], ["つわり", "つわり"], ["両親学級", "両親学級"], ["出産準備", "出産準備"], ["男性育休", "男性の育休"], ["プレパパ", "プレパパ"]];
const X_EVERY = 6 * 3600e3; // Xは有料なので、6時間に1回だけ（6語×1日4回）
const H = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: H });
const jst = (t = Date.now()) => new Date(t + 9 * 3600e3).toISOString().slice(0, 10);
let ready = null;
const tables = (env) => ready || (ready = env.DB.batch([
  env.DB.prepare("CREATE TABLE IF NOT EXISTS voice_votes (q TEXT NOT NULL, o TEXT NOT NULL, d TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (q, o, d))"),
  env.DB.prepare("CREATE TABLE IF NOT EXISTS voice_cache (k TEXT PRIMARY KEY, v TEXT, at INTEGER NOT NULL)"),
]).catch((e) => { ready = null; throw e; }));

export async function voice(request, env, url, ctx) {
  // 確認用のプレビューでは、本番のデータベースに触らず見本の数字を返す
  const demo = url.hostname !== "bpi.genomix.co.jp" && !env.DEV_VOICE;
  if (request.method === "GET") {
    const [v, wiki, x] = await Promise.all([demo ? sample() : tally(env), words(url, ctx).catch(() => null), demo || !env.X_BEARER ? null : xcounts(env, ctx).catch(() => null)]);
    return json({ ...v, wiki, x, ...(demo ? { demo: true } : {}) });
  }
  if (request.method !== "POST") return json({ error: "method" }, 405);
  const origin = request.headers.get("Origin");
  if (!origin || origin !== url.origin) return json({ error: "origin" }, 403);
  if (env.VOTE_LIMITER) {
    const { success } = await env.VOTE_LIMITER.limit({ key: request.headers.get("CF-Connecting-IP") || "none" });
    if (!success) return json({ error: "busy" }, 429);
  }
  const raw = await request.text();
  let b; try { b = raw.length < 300 ? JSON.parse(raw) : null; } catch { b = null; }
  const q = b && b.q, o = b && Array.isArray(b.o) ? [...new Set(b.o)] : [];
  if (typeof q !== "string" || !Object.hasOwn(OPT, q) || !o.length || o.length > (MULTI.has(q) ? 8 : 1) || !o.every((x) => typeof x === "string" && x.length === 1 && OPT[q].includes(x))) return json({ error: "bad" }, 400);
  if (!demo) {
    await tables(env);
    const st = env.DB.prepare("INSERT INTO voice_votes (q, o, d, n) VALUES (?, ?, ?, 1) ON CONFLICT (q, o, d) DO UPDATE SET n = n + 1"), d = jst();
    await env.DB.batch([...o, "_"].map((x) => st.bind(q, x, d))); // "_" は回答した人の数
  }
  return json({ ok: true });
}

async function tally(env) {
  await tables(env);
  // 気分は「今日」、ほかは公開してからの合計
  const { results } = await env.DB.prepare("SELECT q, o, SUM(n) AS n FROM voice_votes WHERE q <> 'kibun' OR d = ? GROUP BY q, o").bind(jst()).all();
  const votes = {}, people = {};
  for (const r of results) { if (r.o === "_") people[r.q] = r.n; else (votes[r.q] ||= {})[r.o] = r.n; }
  return { votes, people };
}
function sample() {
  const S = { kibun: [6, 9, 7, 4, 2, 5], tsuwari: [31, 18, 27, 34, 22, 25, 12, 6], kotoba: [14, 17, 9, 4, 11, 3], makaseru: [3, 2, 1, 1, 0, 1, 1], saisho: [22, 12, 16, 9, 7, 5, 3], yasumi: [0, 0, 0, 0, 0, 0] };
  const votes = {}, people = {};
  for (const q in S) { votes[q] = {}; S[q].forEach((n, i) => (votes[q][OPT[q][i]] = n)); people[q] = q === "tsuwari" ? 74 : S[q].reduce((a, c) => a + c, 0); }
  return { votes, people };
}

async function words(url, ctx) {
  const key = new Request(url.origin + "/__voice/wiki/" + new Date().toISOString().slice(0, 13)), C = caches.default;
  const hit = await C.match(key); if (hit) return hit.json();
  const ymd = (ago) => new Date(Date.now() - ago * 864e5).toISOString().slice(0, 10).replaceAll("-", "");
  const got = (await Promise.all(WIKI.map(async (t) => {
    try {
      const r = await fetch(`https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/ja.wikipedia/all-access/user/${encodeURIComponent(t)}/daily/${ymd(17)}/${ymd(1)}`, { headers: { "User-Agent": "BPI/1.0 (https://bpi.genomix.co.jp/info)" } });
      return r.ok ? { t, v: new Map((await r.json()).items.map((x) => [x.timestamp.slice(0, 8), x.views])) } : null;
    } catch { return null; }
  }))).filter(Boolean);
  if (got.length < 8) return null;
  // いちばん新しい日は項目によって届く時刻が違うので、半分以上でそろった日を終わりにする
  let end = 1; while (end < 4 && got.filter((g) => g.v.has(ymd(end))).length < got.length / 2) end++;
  const sum = (g, a) => { let s = 0; for (let i = a; i < a + 7; i++) s += g.v.get(ymd(i)) || 0; return s; };
  const out = { from: ymd(end + 6), to: ymd(end), items: got.map((g) => ({ t: g.t, n: sum(g, end), p: sum(g, end + 7) })).filter((x) => x.n > 0).sort((a, b) => b.n - a.n) };
  ctx.waitUntil(C.put(key, new Response(JSON.stringify(out), { headers: { "cache-control": "max-age=3600" } })));
  return out;
}

async function xcounts(env, ctx) {
  await tables(env);
  const row = await env.DB.prepare("SELECT v, at FROM voice_cache WHERE k = 'x'").first(), now = Date.now();
  if (!row || now - row.at > X_EVERY) {
    // 先に時刻を進めた1つだけが取りに行く（同時に開かれても、二重に料金がかからない）
    const claim = row ? await env.DB.prepare("UPDATE voice_cache SET at = ? WHERE k = 'x' AND at = ?").bind(now, row.at).run()
      : await env.DB.prepare("INSERT INTO voice_cache (k, v, at) VALUES ('x', NULL, ?) ON CONFLICT (k) DO NOTHING").bind(now).run();
    if (claim.meta.changes) ctx.waitUntil(pullX(env, now));
  }
  return row && row.v ? JSON.parse(row.v) : null;
}
async function pullX(env, at) {
  const items = [];
  for (const [q, t] of XQ) {
    const r = await fetch("https://api.x.com/2/tweets/counts/recent?granularity=day&query=" + encodeURIComponent(q + " lang:ja -is:retweet"), { headers: { Authorization: "Bearer " + env.X_BEARER } });
    if (!r.ok) { console.error("x counts", r.status); return; }
    const d = ((await r.json()).data || []).map((x) => x.tweet_count | 0).slice(-7);
    if (d.length) items.push({ t, d });
  }
  await env.DB.prepare("UPDATE voice_cache SET v = ? WHERE k = 'x'").bind(JSON.stringify({ at, items })).run();
}
