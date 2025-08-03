# 🔧 接続トラブルシューティングガイド

## 📋 現在のサーバー情報

**サーバー起動コマンド:**
```bash
python3 start_server.py
```

**アクセス可能なURL:**
- `http://localhost:5000` (WSL内から)
- `http://127.0.0.1:5000` (WSL内から)
- `http://172.21.247.128:5000` (WindowsブラウザからWSLへ)

## 🚨 接続できない場合の対処法

### 1. WSL内からのアクセス (Linux環境)
```bash
# サーバー状況確認
curl -I http://127.0.0.1:5000

# ブラウザアクセス (WSL内でGUIがある場合)
firefox http://localhost:5000
```

### 2. Windows側からWSLへのアクセス

#### A. Windows Defender ファイアウォールの設定
1. **Windows設定 > プライバシーとセキュリティ > Windows セキュリティ**
2. **ファイアウォールとネットワーク保護**
3. **詳細設定**
4. **受信の規則 > 新しい規則**
5. **ポート > TCP > 特定のローカルポート: 5000**
6. **接続を許可する**
7. **すべてのプロファイル (ドメイン、プライベート、パブリック)**

#### B. WSLファイアウォール確認
```bash
# ファイアウォール状況確認
sudo ufw status

# 必要に応じてポート開放
sudo ufw allow 5000
```

#### C. WSL設定ファイル確認
**Windows側の `C:\Users\{ユーザー名}\.wslconfig`:**
```ini
[wsl2]
localhostForwarding=true
```

### 3. 代替起動方法

#### シンプル起動
```bash
python3 -m flask --app app run --host=0.0.0.0 --port=5000 --debug
```

#### 異なるポートでの起動
```bash
# ポート8000で起動
python3 -c "
from app import app, db
app.config['DEBUG'] = True
with app.app_context():
    db.create_all()
app.run(host='0.0.0.0', port=8000)
"
```

### 4. ネットワーク診断

#### WindowsコマンドプロンプトからWSL接続テスト
```cmd
# WSL IPアドレスへのping
ping 172.21.247.128

# ポート接続テスト
telnet 172.21.247.128 5000
```

#### WSL内でのネットワーク確認
```bash
# ポート使用状況
ss -tulpn | grep :5000

# IPアドレス確認
ip addr show

# プロセス確認
ps aux | grep python
```

## 🔄 再起動手順

### 完全再起動
```bash
# 1. 既存プロセス停止
pkill -f python3

# 2. WSL再起動 (Windows側で実行)
wsl --shutdown
wsl

# 3. プロジェクトディレクトリ移動
cd /mnt/c/Users/kazum/AI-Workspace/face-sheet-project

# 4. サーバー起動
python3 start_server.py
```

## 🌐 ブラウザでのアクセス方法

### 推奨アクセス順序
1. **WSL内**: `http://localhost:5000`
2. **Windows**: `http://172.21.247.128:5000`
3. **代替**: `http://127.0.0.1:5000`

### ブラウザキャッシュクリア
- **Chrome**: `Ctrl+Shift+R`
- **Firefox**: `Ctrl+F5`
- **Edge**: `Ctrl+Shift+R`

## 📞 サポート情報

### ログ確認

#### Linux/WSL環境
```bash
# サーバーログを詳細表示で起動
FLASK_ENV=development python3 app.py

# エラーログ確認
tail -f /var/log/syslog | grep python
```

#### Windows環境
```cmd
REM コマンドプロンプト
set FLASK_ENV=development
python app.py
```

```powershell
# PowerShell
$env:FLASK_ENV = "development"
python app.py
```

### 環境確認
```bash
# Python環境
python3 --version
pip3 list | grep -i flask

# ネットワーク環境
hostname -I
cat /etc/resolv.conf
```

---

**問題が解決しない場合は、以下の情報を確認してください:**
1. エラーメッセージの詳細
2. 使用しているOS・ブラウザ
3. ネットワーク環境（VPN、プロキシ等）
4. ファイアウォール設定