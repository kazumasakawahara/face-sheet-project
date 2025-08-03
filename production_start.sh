#!/bin/bash
# =============================================================================
# Face-Sheet管理システム 本番運用開始スクリプト
# =============================================================================

set -e

echo "🏥 Face-Sheet管理システム 本番運用開始"
echo "======================================"

# 色付きメッセージ関数
print_status() {
    echo -e "\033[1;34m[INFO]\033[0m $1"
}

print_success() {
    echo -e "\033[1;32m[SUCCESS]\033[0m $1"
}

print_warning() {
    echo -e "\033[1;33m[WARNING]\033[0m $1"
}

print_error() {
    echo -e "\033[1;31m[ERROR]\033[0m $1"
}

# 1. 環境チェック
print_status "環境をチェックしています..."

if [ ! -f ".env" ]; then
    print_warning ".envファイルがありません。テンプレートからコピーしています..."
    cp .env.production .env
    print_warning "⚠️  .envファイルを編集して、本番用の設定値に変更してください"
    read -p "設定を完了してからEnterを押してください..."
fi

# 2. Docker環境チェック
if ! command -v docker &> /dev/null; then
    print_error "Dockerがインストールされていません"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Composeがインストールされていません"
    exit 1
fi

# 3. セキュリティチェック
print_status "セキュリティ設定をチェックしています..."

if grep -q "CHANGE_ME" .env; then
    print_error "❌ .envファイルにデフォルト値が残っています！"
    print_error "   本番運用前に全ての 'CHANGE_ME' を実際の値に変更してください"
    exit 1
fi

SECRET_KEY=$(grep "^SECRET_KEY=" .env | cut -d'=' -f2)
if [ ${#SECRET_KEY} -lt 32 ]; then
    print_error "❌ SECRET_KEYが短すぎます（最低32文字必要）"
    exit 1
fi

print_success "✅ セキュリティチェック完了"

# 4. ディレクトリ作成
print_status "必要なディレクトリを作成しています..."
mkdir -p database logs backups pdf_output nginx/ssl

# 5. データベース初期化
print_status "データベースを初期化しています..."

if [ ! -f "database/facesheet.db" ]; then
    print_status "初回起動：データベースを作成しています..."
    docker-compose run --rm facesheet-app python -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('データベーステーブルが作成されました')
"
    print_success "✅ データベース初期化完了"
else
    print_status "既存のデータベースを使用します"
fi

# 6. 管理者ユーザー作成
if [ ! -f "database/.admin_created" ]; then
    print_status "管理者ユーザーを作成してください..."
    docker-compose run --rm facesheet-app python create_admin.py
    touch database/.admin_created
    print_success "✅ 管理者ユーザー作成完了"
fi

# 7. SSL証明書チェック（本番環境の場合）
if [ -f "nginx/nginx.conf" ]; then
    if [ ! -f "nginx/ssl/cert.pem" ] || [ ! -f "nginx/ssl/key.pem" ]; then
        print_warning "⚠️  SSL証明書が見つかりません"
        print_warning "   HTTPSを使用する場合は、SSL証明書を nginx/ssl/ に配置してください"
    fi
fi

# 8. システム起動
print_status "システムを起動しています..."

# 本番環境プロファイルで起動
docker-compose --profile production up -d

# 9. ヘルスチェック
print_status "システムの起動を確認しています..."
sleep 10

if curl -f http://localhost:5000/auth/login > /dev/null 2>&1; then
    print_success "✅ システムが正常に起動しました"
else
    print_error "❌ システムの起動に失敗しました"
    print_error "ログを確認してください: docker-compose logs facesheet-app"
    exit 1
fi

# 10. 起動完了メッセージ
echo ""
echo "🎉 Face-Sheet管理システムが正常に起動しました！"
echo ""
echo "📋 アクセス情報:"
echo "   - Webアプリケーション: http://localhost:5000"
if [ -f "nginx/nginx.conf" ]; then
    echo "   - Nginx経由: http://localhost (HTTPS: https://localhost)"
fi
echo ""
echo "🔧 管理コマンド:"
echo "   - ログ確認: docker-compose logs -f facesheet-app"
echo "   - システム停止: docker-compose down"
echo "   - システム再起動: docker-compose restart"
echo "   - バックアップ作成: docker-compose exec facesheet-app python auto_backup.py"
echo ""
echo "📚 運用ガイド:"
echo "   - PRODUCTION_CHECKLIST.md をご確認ください"
echo "   - 定期的なバックアップを忘れずに実行してください"
echo "   - ログファイルのローテーションを設定してください"
echo ""

# 11. 最終チェックリスト表示
print_warning "📋 運用開始前の最終チェックリスト:"
echo "   □ SSL証明書の設定（HTTPS使用の場合）"
echo "   □ ファイアウォール設定"
echo "   □ バックアップスケジュールの確認"
echo "   □ 監視・アラート設定"
echo "   □ ユーザーアカウントの作成"
echo "   □ 運用手順書の確認"
echo ""

print_success "本番運用を開始できます！"