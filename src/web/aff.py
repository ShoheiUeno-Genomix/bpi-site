# 紹介料（アフィリエイト）の設定。2027-01-02 に作り直し。リンクを置いてよいのは、誰でも見られる /junbihin だけ。
# ・会員画面（app.bpi）には紹介リンクを置かない：楽天のガイドラインで、閲覧制限があり特定の人しか見られないサイトへの掲載は禁止。会員画面からは /junbihin の品へ移す
# ・病院ページ、区の手続きガイド、医療・給付金の記事にも置かない（医療広告の線引きと、公的情報の信頼のため）
# ・楽天のリンクは、管理画面の「URLからリンク作成」→「テキストのみ」で作ったHTMLを、文字以外は変えずに使う決まり。rakuten_links.json に {品のキー: HTML} で入れる（検索先は junbihin.py の rk_url）。属性の追加・変更、短縮URLも禁止
# ・楽天にはサイト情報として https://bpi.genomix.co.jp/ を登録しておく
import json, os
AMAZON_TAG = None   # 例 'xxxx-22'
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rakuten_links.json')
RAKUTEN = json.load(open(_f, encoding='utf-8')) if os.path.exists(_f) else {}
ON = bool(AMAZON_TAG or RAKUTEN)
