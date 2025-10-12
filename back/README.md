# back

このフォルダの Python サービスについての補足ドキュメント。

## Firebase サービスアカウントの設定

開発環境やデプロイ環境でサービスアカウントの JSON を環境変数 `firebase_API_Key` にセットして使えます。

PowerShell の例:

```powershell
# JSON ファイルの内容をそのまま環境変数にセットする（推奨）
$env:firebase_API_Key = Get-Content -Raw 'C:\path\to\serviceAccount.json'

# あるいは短期的に直接文字列を代入する（注意: シェル内でのクォートに注意）
$env:firebase_API_Key = '{"type":"service_account", ... }'
```

環境変数が設定されていない場合は、既定のファイルパス（`serviceAccountKey.json` または `C:\Users\aki-a\KITHackathon2025\feelingdb-firebase-adminsdk-fbsvc-21e7507e6b.json`）を順に試します。

注意: 環境変数に機密情報を設定する際は安全な方法（シークレットマネージャやCI/CDのシークレットストア）を利用してください。
