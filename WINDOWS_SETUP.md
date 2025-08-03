# 🖥️ Windows環境での起動方法

## 🚀 起動方法（推奨順）

### 1. バッチファイル使用（最も簡単）
```cmd
start_server.bat
```

### 2. PowerShellスクリプト使用
```powershell
.\start_server.ps1
```

### 3. コマンドプロンプト
```cmd
set FLASK_ENV=development
set FLASK_DEBUG=1
python app.py
```

### 4. PowerShell
```powershell
$env:FLASK_ENV = "development"
$env:FLASK_DEBUG = "1"
python app.py
```

## ⚠️ PowerShell実行ポリシーエラーの対処

PowerShellスクリプトが実行できない場合：

```powershell
# 実行ポリシーを確認
Get-ExecutionPolicy

# 一時的に実行を許可（管理者権限不要）
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# スクリプト実行
.\start_server.ps1

# 元に戻す（オプション）
Set-ExecutionPolicy -ExecutionPolicy Restricted -Scope CurrentUser
```

## 🔧 環境変数の設定方法

### 永続的な環境変数設定
1. **システムのプロパティ > 詳細設定 > 環境変数**
2. **新規作成:**
   - 変数名: `FLASK_ENV`
   - 変数値: `development`

### 一時的な設定（セッション中のみ）

#### コマンドプロンプト
```cmd
set FLASK_ENV=development
set FLASK_DEBUG=1
```

#### PowerShell
```powershell
$env:FLASK_ENV = "development"
$env:FLASK_DEBUG = "1"
```

## 🌐 アクセスURL

サーバー起動後、ブラウザで以下にアクセス：
- `http://localhost:5000`
- `http://127.0.0.1:5000`

## 🚨 トラブルシューティング

### Pythonが認識されない場合
```cmd
# Pythonのパス確認
where python
python --version

# pip確認
pip --version
```

### ポートが使用中の場合
```cmd
# ポート使用状況確認
netstat -ano | findstr :5000

# プロセス終了（PIDを確認後）
taskkill /PID [プロセスID] /F
```

### ファイアウォールブロックの場合
1. **Windows Defender ファイアウォール**
2. **詳細設定 > 受信の規則 > 新しい規則**
3. **ポート > TCP > 5000**
4. **接続を許可する**

## 📋 必要な依存関係

```cmd
# 依存関係インストール
pip install -r requirements.txt

# 個別インストール
pip install flask flask-sqlalchemy reportlab weasyprint
```

## 🔄 完全リセット手順

```cmd
# 1. プロセス終了
taskkill /IM python.exe /F

# 2. ポート解放確認
netstat -ano | findstr :5000

# 3. プロジェクトフォルダ移動
cd C:\Users\kazum\AI-Workspace\face-sheet-project

# 4. サーバー起動
start_server.bat
```