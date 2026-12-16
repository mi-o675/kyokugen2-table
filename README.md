# 極限統合表

beatoraja 用のカスタム難易度表です。

## beatoraja への登録
ランチャー（beatoraja-config）の「Resource」タブ →「Difficulty Table」に GitHub Pages の URL（例: `https://<ユーザー名>.github.io/<リポジトリ名>/`）を追加し、難易度表を更新してください。

## 更新方法
```
pip install openpyxl
python3 scripts/build.py 極限統合表XXXXXX.xlsx .
git add data.json header.json && git commit -m "表を更新" && git push
```
- 先頭シートの `Lv`（極N）、`title`、`本体`（アーティスト名 or リンク）、`差分`（リンク）、`md5` を読みます。ログシートは無視します。
- 同じ md5 が複数行ある場合は最初の行を採用します。
