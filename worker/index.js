// BirthPrep Intelligence 紹介サイト（bpi.genomix.co.jp）
// 静的ページは Cloudflare の静的アセット（docs/）がそのまま返す。ここではお問い合わせフォームだけを処理する。
// フォーム → s.ueno@genomix.co.jp へメール通知 → お礼ページ（/thanks）へ移動。

import { handleApp } from "./app.js";
import { voice } from "./voice.js";

const SKIP = new Set(["form-name", "bot-field", "_next"]);
const ALLOWED_NEXT = new Set(["/thanks"]);
const EMAIL_RE = /^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]+$/;
const MAX_LEN = 5000;
const NAME_KEY = "お名前";
const EMAIL_KEY = "メールアドレス";

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/api/contact") {
      if (request.method !== "POST") {
        return new Response("Method Not Allowed", { status: 405, headers: { Allow: "POST" } });
      }
      return handleContact(request, env, url);
    }
    const isAppHost = url.hostname === APP_HOST || (env.DEV_APP_HOST && url.hostname === env.DEV_APP_HOST);
    if (isAppHost) return appHost(request, env, url, ctx);
    // 紹介サイト側では会員用のAPIを受け付けない。/app はアプリのドメインへ
    if (url.pathname.startsWith("/api/auth/") || url.pathname.startsWith("/api/app/")) {
      return new Response("Not Found", { status: 404 });
    }
    if (url.pathname === "/app" || url.pathname.startsWith("/app/")) {
      return Response.redirect("https://" + APP_HOST + "/", 301);
    }
    if (url.pathname === "/api/voice") return voice(request, env, url, ctx);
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

// アプリ専用ドメイン（app.bpi.genomix.co.jp）：紹介サイトの外部スクリプトと同じオリジンにしない
const APP_HOST = "app.bpi.genomix.co.jp";
const APP_CSP = [
  "default-src 'self'",
  "script-src 'self' https://challenges.cloudflare.com",
  "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
  "font-src 'self' https://fonts.gstatic.com",
  "img-src 'self' blob: data:",
  "connect-src 'self'",
  "frame-src https://challenges.cloudflare.com",
  "frame-ancestors 'none'",
  "base-uri 'none'",
  "form-action 'self'",
  "object-src 'none'",
].join("; ");
async function appHost(request, env, url, ctx) {
  const path = url.pathname;
  if (path.startsWith("/api/")) return handleApp(request, env, url, ctx);
  if (path === "/robots.txt") return new Response("User-agent: *\nDisallow: /\n", { headers: { "Content-Type": "text/plain" } });
  if (path.startsWith("/legal/")) return Response.redirect("https://bpi.genomix.co.jp" + path, 302);
  if (/^\/apple-touch-icon.*\.png$/.test(path)) return env.ASSETS.fetch(new Request(new URL("/app/icon/apple-touch-icon.png", url)));
  const isAsset = path === "/app/icon/manifest.json" || path.startsWith("/app/") && /\.(js|css|webp|jpg|png|svg|woff2|ico)$/.test(path);
  if (!isAsset && request.method !== "GET" && request.method !== "HEAD") return new Response("Method Not Allowed", { status: 405 });
  const r = await env.ASSETS.fetch(new Request(new URL(isAsset ? path : "/app/", url), { method: "GET", headers: request.headers }));
  const res = new Response(r.body, r);
  res.headers.set("Content-Security-Policy", APP_CSP);
  res.headers.set("X-Frame-Options", "DENY");
  res.headers.set("Referrer-Policy", "no-referrer");
  res.headers.set("X-Content-Type-Options", "nosniff");
  res.headers.set("Permissions-Policy", "camera=(self), microphone=(), geolocation=(), interest-cohort=()");
  res.headers.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  res.headers.set("Cross-Origin-Opener-Policy", "same-origin");
  res.headers.set("X-Robots-Tag", "noindex, nofollow");
  if (!isAsset) res.headers.set("Cache-Control", "no-store");
  return res;
}
