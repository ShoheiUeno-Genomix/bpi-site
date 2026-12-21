# BPIサイトの作業用ソース

公開ファイル（../docs）を作るためのスクリプトと原稿です。Cloudflare には docs/ だけが公開されます。

- web/gen_pages.py … 下層ページ・コラム・病院一覧を生成し、index.html に共通部品を差し込む
- web/seo.py … 各ページの title／description／canonical／OGP／構造化データ／GA4、sitemap.xml、robots.txt、llms.txt、_redirects を作る
- web/articles.py … コラムのデータ（タイトル、説明、FAQ、出典、関連記事）。本文は content/<slug>.html
- web/hospitals_data.py … 世田谷区で分娩を扱う医療機関（出産なび・JALA で確認した事実のみ）
- web/faq_data.py … ご案内ページの「よくある質問」
- web/subset_font.py … 明朝体・ゴシック体をサイトで使う文字だけに絞ったWebフォントを作る

実行順（web/ で）：`python3 gen_pages.py && python3 seo.py && python3 subset_font.py`。
その後、生成された *.html・sitemap.xml・robots.txt・llms.txt・_redirects・css/ を docs/ にコピーして push。
フォントの元データ（NotoSerifJP.ttf、NotoSansJP.ttf の可変フォント）は Google Fonts から別途用意する。
画像・index.html・css/site.css は docs/ のものが正本。info.html は生成コードがないため docs/info.html を直接編集する。
