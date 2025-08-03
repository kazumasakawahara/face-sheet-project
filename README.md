# 知的・精神障害者支援フェイスシート管理システム

知的障害者支援施設で使用する包括的なフェイスシート管理システムです。利用者の基本情報、障害者手帳情報、医療・ケア情報、支援計画などを一元管理し、効率的な個別支援計画の策定をサポートします。

## 🌟 主な機能

### ✅ 完成済み機能
- **基本情報管理**: 氏名、生年月日、年齢自動計算、支援区分等
- **UUID管理**: RFC 4122準拠の一意識別子自動生成
- **障害者手帳管理**: 身体・療育・精神手帳の詳細情報管理
- **医療・ケア情報**: 診断名、服薬、医療的ケア、ADL評価
- **コミュニケーション**: 理解力・表出力評価、使用手段管理
- **行動特性**: 強み・課題・対応方法の記録
- **支援計画**: 短期・長期目標、具体的支援方法
- **緊急時対応**: 連絡先、医療機関、対応手順
- **高度検索**: 氏名、ID、カテゴリ別検索、リアルタイム検索
- **データ永続化**: SQLiteデータベースによる安全な保存

## 🛠️ 技術スタック

- **バックエンド**: Python 3.8+ / Flask 2.3.3
- **データベース**: SQLite（開発・テスト用）
- **フロントエンド**: HTML5 / CSS3 / Vanilla JavaScript
- **ORM**: SQLAlchemy 3.0.5
- **API**: RESTful API設計

## 📋 必要環境

- Python 3.8以上
- pip（パッケージ管理）
- Webブラウザ（Chrome, Firefox, Safari, Edge）

## 🚀 セットアップ手順

### 1. リポジトリのクローン
```bash
git clone <repository-url>
cd face-sheet-project
```

### 2. 仮想環境の作成・有効化
```bash
# Windows
python -m venv venv
venv\\Scripts\\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 4. データベースの初期化
```bash
python app.py
```
初回起動時に自動的にSQLiteデータベースが作成されます。

### 5. アプリケーションの起動
```bash
python app.py
```

### 6. アクセス
ブラウザで以下のURLにアクセス:
```
http://localhost:5000
```

## 📖 使用方法

### 基本操作

1. **新規フェイスシート作成**
   - ページアクセス時に自動的にUUIDが生成されます
   - 各セクションに必要な情報を入力
   - 「フェイスシート保存」ボタンで保存

2. **既存データの検索・編集**
   - ヘッダーの検索ボックスを使用
   - 氏名、ID、カテゴリ別で検索可能
   - 検索結果をクリックしてデータを読み込み
   - 編集後、再度保存ボタンで更新

3. **手帳情報の管理**
   - 所持手帳をチェックボックスで選択
   - 選択した手帳の詳細入力フォームが表示
   - 複数手帳の同時管理が可能

### データ項目

#### 基本情報
- 利用者ID（UUID自動生成）
- 氏名・ふりがな
- 生年月日・年齢（自動計算）
- 性別・住所・連絡先

#### 障害支援区分
- 認定日・認定機関・有効期限

#### 障害者手帳情報
- **身体障害者手帳**: 等級、障害部位
- **療育手帳**: A/B判定、次回判定日
- **精神障害者保健福祉手帳**: 等級、診断名

#### 医療・ケア
- 医学的診断名
- 服薬情報（薬剤名、用法用量）
- 医療的ケア（経管栄養、痰吸引等）
- ADL評価（移動、食事、排泄、入浴、更衣、整容）

#### コミュニケーション
- 言語理解・表出能力
- 使用するコミュニケーション手段

#### 行動特性
- 強み・好ましい行動
- 課題となる行動
- 効果的な対応方法

#### 支援計画
- 短期目標（6ヶ月）
- 長期目標（1年以上）
- 具体的支援方法
- 支援優先度（高・中・低）

#### 緊急時対応
- 緊急連絡先（複数）
- かかりつけ医療機関
- 対応手順・リスク要因

## 🔍 API エンドポイント

### データ保存
```
POST /api/save
Content-Type: application/json
```

### データ検索
```
GET /api/search?q={検索語}&category={カテゴリ}
```

### データ読み込み
```
GET /api/load/{user_id}
```

### UUID生成
```
POST /api/generate-uuid
```

## 🗃️ データベース構造

### メインテーブル
- **facesheet**: 利用者基本情報
- **handbooks**: 障害者手帳情報
- **medical_care**: 医療的ケア（多対多）
- **communication_tools**: コミュニケーション手段（多対多）

### セキュリティ機能
- SQLインジェクション対策
- XSS対策
- CSRF保護（本番環境時）

## 📁 プロジェクト構造

```
face-sheet-project/
├── app.py                 # メインアプリケーション
├── models.py              # データベースモデル
├── config.py              # 設定ファイル
├── requirements.txt       # 依存関係
├── README.md             # 本ファイル
├── CLAUDE.md            # 設計ガイドライン
├── templates/           # HTMLテンプレート
│   ├── base.html        # ベーステンプレート
│   └── facesheet.html   # メインページ
├── static/              # 静的ファイル
│   ├── css/
│   │   └── style.css    # スタイルシート
│   └── js/
│       └── main.js      # JavaScript
└── database/            # データベースファイル
    └── facesheet.db     # SQLiteデータベース
```

## 🔧 カスタマイズ

### 1. 項目の追加・変更
`models.py`でデータベースモデルを編集し、対応するHTMLフォームとJavaScriptを更新

### 2. 検索機能の拡張
`app.py`の`build_search_query()`関数をカスタマイズ

### 3. デザインの変更
`static/css/style.css`を編集

## 🚨 本番環境での注意事項

### セキュリティ設定
1. **SECRET_KEY**の変更
2. **DEBUG=False**に設定
3. データベースをMySQLまたはPostgreSQLに変更
4. SSL/HTTPS の有効化
5. 適切なファイアウォール設定

### データバックアップ
```bash
# SQLiteデータベースのバックアップ
cp database/facesheet.db database/backup_$(date +%Y%m%d).db
```

## 📞 サポート・お問い合わせ

### 技術サポート
- Flask公式ドキュメント: https://flask.palletsprojects.com/
- SQLAlchemy公式ドキュメント: https://www.sqlalchemy.org/

### ライセンス
MIT License

### 免責事項
本システムは個人情報を取り扱うため、個人情報保護法等の関連法規を遵守して使用してください。データの安全性確保は利用者の責任となります。

---

**Version**: 1.0.0  
**Last Updated**: 2024-12-21  
**Author**: Claude Code Assistant