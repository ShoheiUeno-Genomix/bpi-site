// BirthPrep Intelligence 紹介サイト（bpi.genomix.co.jp）
// 静的ページは Cloudflare の静的アセット（docs/）がそのまま返す。ここではお問い合わせフォームだけを処理する。
// フォーム → s.ueno@genomix.co.jp へメール通知 → お礼ページ（/thanks）へ移動。

const SKIP = new Set(["form-name", "bot-field", "_next"]);
const ALLOWED_NEXT = new Set(["/thanks"]);
const EMAIL_RE = /^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]+$/;
const MAX_LEN = 5000;
const NAME_KEY = "お名前";
const EMAIL_KEY = "メールアドレス";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/contact") {
      if (request.method !== "POST") {
        return new Response("Method Not Allowed", { status: 405, headers: { Allow: "POST" } });
      }
      return handleContact(request, env, url);
    }
    return env.ASSETS.fetch(request);
  },
};

async function handleContact(request, env, url) {
  const origin = request.headers.get("Origin");
  if (origin && new URL(origin).host !== url.host) {
    return new Response("Forbidden", { status: 403 });
  }

  let data;
  try {
    data = await request.formData();
  } catch {
    return errorPage(400);
  }

  const next = ALLOWED_NEXT.has(data.get("_next")) ? data.get("_next") : "/thanks";
  const nextUrl = new URL(next, url).toString();

  // ボット対策（見えない入力欄に何か入っていたら、送ったふりをして終える）
  if ((data.get("bot-field") || "").toString().trim() !== "") {
    return Response.redirect(nextUrl, 303);
  }

  const get = (k) => (data.get(k) || "").toString().trim().slice(0, MAX_LEN);
  const email = get(EMAIL_KEY);
  if (!get(NAME_KEY) || !EMAIL_RE.test(email)) {
    return errorPage(400);
  }

  // 本文：フォームに並んでいる順のまま
  const lines = [];
  for (const [key, value] of data.entries()) {
    if (SKIP.has(key) || typeof value !== "string") continue;
    const v = value.trim().slice(0, MAX_LEN);
    if (v) lines.push(`■ ${key}\n${v}\n`);
  }
  const received = new Date().toLocaleString("ja-JP", { timeZone: "Asia/Tokyo" });
  const referer = request.headers.get("Referer") || "";
  lines.push(`――\n受付日時：${received}\n送信元ページ：${referer}`);

  const kind = get("お問い合わせ種別");
  const subject = `【BPI】お問い合わせがありました${kind ? "（" + kind + "）" : ""}`
    .replace(/[\r\n]+/g, " ")
    .slice(0, 200);
  const to = (env.NOTIFY_TO || "").split(",").map((s) => s.trim()).filter(Boolean);

  try {
    await env.EMAIL.send({
      from: { email: env.FROM_ADDRESS, name: env.FROM_NAME },
      to,
      replyTo: email,
      subject,
      text: lines.join("\n"),
    });
  } catch (e) {
    console.error("send failed", e && (e.code || e.message || e));
    return errorPage(500);
  }

  return Response.redirect(nextUrl, 303);
}

function errorPage(status) {
  const html = `<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>送信できませんでした｜BirthPrep Intelligence</title></head><body style="font-family:sans-serif;text-align:center;padding:80px 20px;color:#000"><h1 style="font-size:22px">送信できませんでした</h1><p>申し訳ありません。送信できませんでした。お手数ですが、前の画面に戻って必須項目をご確認のうえ、少し時間をおいて再度お試しください。</p><p><a href="/info#contact">お問い合わせフォームに戻る</a></p></body></html>`;
  return new Response(html, { status, headers: { "Content-Type": "text/html; charset=utf-8" } });
}
