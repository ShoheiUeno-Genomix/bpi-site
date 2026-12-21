# BirthPrep Intelligence 紹介サイト（https://bpi.genomix.co.jp/）

- docs/：公開するファイル（Cloudflare Workers の静的アセット）
- worker/index.js：お問い合わせフォーム（/api/contact → s.ueno@genomix.co.jp に通知 → /thanks）
- wrangler.jsonc：Workers の設定（Worker 名 bpi-site、独自ドメイン bpi.genomix.co.jp）
- gen_pages.py / seo.py：ページ生成と検索・SNS向けタグの付与に使った作業用スクリプト（docs/ の外で実行し、結果を docs/ に写す）

main に push すると Cloudflare が自動で公開します。
