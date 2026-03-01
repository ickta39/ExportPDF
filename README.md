# ExportMD
Google フォルダー内のドキュメントファイルをMarkdownにエクスポートします。フォルダーの中のフォルダーの中身も見るので、ルートディレクトリで実行すると大変な目に合う可能性があります。

## 環境構築
```bash
git clone https://github.com/ickta39/ExportMD.git

cd ExportMD/

python -m venv .venv
```

レポジトリをクローンし、venvという仮想環境を構築します。

```bash
# Windows (cmd.exe)
.\.venv\Scripts\activate.bat

# Windows (PowerShell)
.\.venv\Scripts\activate.ps1

# macOS / Linux
source .venv/Scripts/activate
```
環境に応じて適切なコマンドで、仮想環境を有効化します。

Google Cloudでアプリを作成し、クライアントを作成、クライアントシークレットの右にあるダウンロードボタンを押して、作業環境に`creds.json`として保存してください。

```bash
python main.py <Folder ID>
```
venv内であることを確認した上で、実行します。初回起動時はブラウザーが立ち上がり、認証が求められます。適切なアカウントを選択して承認してください。

成功すると、フォルダー内のドキュメントがすべてMarkdownとしてダウンロードされます。

`--type pdf`を付け足すことでPDFとしてダウンロードすることも可能です。
