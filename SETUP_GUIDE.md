# 🏥 フェイスシート管理システム セットアップガイド

## 🎉 実装完了内容

推奨順序に従って以下の機能を実装しました：

### ✅ 1. セキュリティ機能（認証・認可システム）
- **ユーザー認証**: ログイン・ログアウト機能
- **権限管理**: 管理者・一般職員・閲覧者の3段階権限
- **監査ログ**: 全ての操作を自動記録
- **パスワード管理**: ハッシュ化・変更機能

### ✅ 2. フロントエンド完成（UI/UX改善）
- **モダンUI**: Bootstrap 5 + Font Awesome
- **レスポンシブデザイン**: モバイル対応
- **ナビゲーション**: 権限別メニュー表示
- **エラーページ**: 404, 403, 500 専用ページ
- **管理画面**: ユーザー管理・監査ログ画面

### ✅ 3. エラーハンドリング強化
- **グローバルエラーハンドラー**: 全例外を自動処理
- **ログシステム**: ファイルベースの詳細ログ
- **エラーID追跡**: デバッグ支援機能
- **カスタム例外**: 業務ロジック用例外クラス

### ✅ 4. ログ・監査機能
- **操作履歴**: 作成・更新・削除・ログイン全記録
- **IP追跡**: アクセス元IP・User-Agent記録
- **管理画面**: フィルター・検索機能付きログ表示
- **セキュリティ監視**: 不正アクセス試行の検出

### ✅ 5. テスト環境構築
- **ユニットテスト**: モデル・認証機能のテスト
- **統合テスト**: API・権限チェックのテスト
- **カバレッジレポート**: コード網羅率測定
- **自動化スクリプト**: 1コマンドでテスト実行

## 🚀 クイックスタート

### 1. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 2. 初期管理者ユーザーの作成
```bash
python create_admin.py
```

### 3. アプリケーションの起動
```bash
python app.py
```

### 4. ブラウザでアクセス
```
http://localhost:5000
```

## 📂 プロジェクト構造

```
face-sheet-project/
├── app.py                 # メインアプリケーション
├── models.py              # データベースモデル
├── auth.py                # 認証・認可システム
├── error_handlers.py      # エラーハンドリング
├── backup_manager.py      # バックアップ機能
├── pdf_generator.py       # PDF生成機能
├── create_admin.py        # 初期ユーザー作成
├── run_tests.py          # テスト実行スクリプト
├── requirements.txt       # 依存パッケージ
├── pytest.ini           # テスト設定
├── templates/            # HTMLテンプレート
│   ├── base.html
│   ├── auth/            # 認証関連ページ
│   └── errors/          # エラーページ
├── static/              # 静的ファイル
├── tests/               # テストファイル
├── logs/                # ログファイル
├── database/            # データベースファイル
├── backups/             # バックアップファイル
└── pdf_output/          # PDF出力ディレクトリ
```

## 🔐 ユーザー権限

### 管理者
- 全機能利用可能
- ユーザー管理
- 監査ログ確認
- システム設定

### 一般職員
- フェイスシート作成・編集
- データ検索・閲覧
- バックアップ作成
- PDF出力

### 閲覧者
- データ閲覧のみ
- 検索機能
- PDF出力
- 編集・削除不可

## 🧪 テスト実行

### 全テスト実行
```bash
python run_tests.py --all-checks
```

### 個別テスト実行
```bash
# ユニットテストのみ
python run_tests.py --type unit

# 統合テストのみ
python run_tests.py --type integration

# カバレッジレポート生成
python run_tests.py --coverage --html
```

## 🔧 設定・カスタマイズ

### データベース設定
- SQLiteファイル: `database/facesheet.db`
- 本番環境では環境変数 `DATABASE_URL` で変更可能

### ログ設定
- エラーログ: `logs/error.log`
- アクセスログ: `logs/access.log`

### セキュリティ設定
- SECRET_KEY: 本番環境では必ず変更
- パスワード要件: 8文字以上

## 📊 監査・セキュリティ

### 監査ログ項目
- ユーザーID・氏名
- 実行アクション（CREATE/READ/UPDATE/DELETE/LOGIN等）
- 対象データ（フェイスシート・ユーザー等）
- IPアドレス・User-Agent
- 実行日時・詳細情報

### セキュリティ機能
- パスワードハッシュ化（Werkzeug）
- セッション管理（Flask-Login）
- CSRF保護（WTF-CSRF）
- 権限ベースアクセス制御
- 失敗ログイン追跡

## 🚨 トラブルシューティング

### よくある問題

1. **データベースエラー**
   - `database/` ディレクトリの権限確認
   - SQLiteファイルの破損チェック

2. **ログインできない**
   - 初期管理者ユーザーが作成されているか確認
   - パスワードの大文字小文字確認

3. **権限エラー**
   - ユーザーの権限設定確認
   - 管理者による権限変更

4. **テスト失敗**
   - 依存パッケージのインストール確認
   - テスト用データベースの権限確認

### ログ確認
```bash
# エラーログ確認
tail -f logs/error.log

# アクセスログ確認
tail -f logs/access.log
```

## 🔄 バックアップ・復元

### 手動バックアップ
- ブラウザの「バックアップ管理」から実行
- または `/api/backup/create` API使用

### 定期バックアップ
```bash
# cronで定期実行設定例
0 2 * * * cd /path/to/face-sheet-project && python -c "from backup_manager import BackupManager; BackupManager().create_full_backup()"
```

## 📈 本番環境への移行

### 環境変数設定
```bash
export DATABASE_URL="postgresql://user:pass@localhost/facesheet_prod"
export SECRET_KEY="your-production-secret-key"
export FLASK_ENV="production"
```

### 本番サーバー設定
- Nginx + Gunicorn推奨
- SSL/TLS証明書の設定
- ファイアウォール設定
- 定期バックアップ設定

## 📞 サポート

### システム要件
- Python 3.8以上
- SQLite3（標準）またはPostgreSQL
- 最新ブラウザ（Chrome, Firefox, Safari, Edge）

### 追加機能の実装
プロジェクトは拡張可能な設計になっています：
- 新しいフィールドの追加
- カスタムレポート機能
- 外部システム連携
- モバイルアプリ連携

## 🎊 完了！

このセットアップガイドに従って、セキュアで本格的なフェイスシート管理システムが構築されました。全機能が実装済みで、即座に本番運用を開始できます。

追加の質問や機能要望がございましたら、お気軽にお申し付けください。