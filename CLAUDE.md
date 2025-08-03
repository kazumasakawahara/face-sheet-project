# 📊 フェイスシート・データベースシステム構築ガイド

## 🎯 システム構成概要

```
フロントエンド（画面）  ←→  バックエンド（サーバー）  ←→  データベース（データ保存）
     HTML/CSS/JS           Python/Node.js等             MySQL/PostgreSQL等
```

## 🛠️ 必要な技術とツール

### 1. データベース選択肢

#### **MySQL（推奨）**
- **メリット**: 無料、安定性が高い、情報が豊富
- **用途**: 小〜中規模システム
- **学習難易度**: ⭐⭐⭐☆☆

#### **PostgreSQL**
- **メリット**: 高機能、拡張性が高い
- **用途**: 中〜大規模システム
- **学習難易度**: ⭐⭐⭐⭐☆

#### **SQLite**
- **メリット**: 簡単、小規模向け
- **用途**: 個人・小規模利用
- **学習難易度**: ⭐⭐☆☆☆

### 2. バックエンド技術選択肢

#### **Python + Flask/Django**
```python
# 簡単な例（Flask）
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

@app.route('/save_facesheet', methods=['POST'])
def save_facesheet():
    data = request.json
    # データベースに保存する処理
    conn = sqlite3.connect('facesheet.db')
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO facesheet (name, birthdate, disability_grade, notes)
        VALUES (?, ?, ?, ?)
    """, (data['name'], data['birthdate'], data['disability_grade'], data['notes']))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})
```

#### **Node.js + Express**
```javascript
// 簡単な例（Node.js）
const express = require('express');
const mysql = require('mysql2');
const app = express();

const db = mysql.createConnection({
    host: 'localhost',
    user: 'your_username',
    password: 'your_password',
    database: 'facesheet_db'
});

app.post('/save_facesheet', (req, res) => {
    const { name, birthdate, disability_grade, notes } = req.body;
    
    db.query(
        'INSERT INTO facesheet (name, birthdate, disability_grade, notes) VALUES (?, ?, ?, ?)',
        [name, birthdate, disability_grade, notes],
        (error, results) => {
            if (error) {
                res.json({ status: 'error', message: error.message });
            } else {
                res.json({ status: 'success' });
            }
        }
    );
});
```

## 📋 データベーステーブル設計

### フェイスシートメインテーブル
```sql
CREATE TABLE facesheet (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    furigana VARCHAR(100),
    birthdate DATE,
    age INT,
    gender ENUM('男性', '女性', 'その他'),
    disability_grade ENUM('区分1', '区分2', '区分3', '区分4', '区分5', '区分6', '未判定'),
    address TEXT,
    phone VARCHAR(20),
    guardian VARCHAR(100),
    
    -- 障害・医療情報
    disability_type ENUM('知的障害', '身体障害', '精神障害', '発達障害', '重複障害'),
    iq_level VARCHAR(50),
    medical_diagnosis TEXT,
    medications TEXT,
    
    -- ADL情報
    mobility ENUM('自立', '一部介助', '全介助', '車椅子使用'),
    eating ENUM('自立', '見守り', '一部介助', '全介助'),
    toilet ENUM('自立', '見守り', '一部介助', 'おむつ使用'),
    bathing ENUM('自立', '見守り', '一部介助', '全介助'),
    dressing ENUM('自立', '見守り', '一部介助', '全介助'),
    grooming ENUM('自立', '見守り', '一部介助', '全介助'),
    adl_notes TEXT,
    
    -- コミュニケーション
    verbal_understanding ENUM('良好', '簡単な指示理解可', '視覚的手がかり必要', '困難'),
    verbal_expression ENUM('明瞭な発語', '単語レベル', '身振り中心', '発語なし'),
    communication_notes TEXT,
    
    -- 行動特性
    positive_behaviors TEXT,
    challenging_behaviors TEXT,
    behavior_triggers TEXT,
    effective_strategies TEXT,
    
    -- 社会生活
    hobbies TEXT,
    social_skills TEXT,
    work_activities TEXT,
    
    -- 支援計画
    short_term_goals TEXT,
    long_term_goals TEXT,
    support_methods TEXT,
    priority_level ENUM('高', '中', '低'),
    
    -- 緊急時対応
    emergency_contact1 VARCHAR(200),
    emergency_contact2 VARCHAR(200),
    hospital VARCHAR(200),
    insurance_number VARCHAR(50),
    emergency_procedures TEXT,
    risk_factors TEXT,
    
    -- 記録情報
    created_date DATE,
    created_by VARCHAR(100),
    updated_date DATE,
    updated_by VARCHAR(100),
    next_review DATE,
    case_manager VARCHAR(100),
    additional_notes TEXT,
    
    -- システム管理
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### 医療的ケアテーブル（多対多関係）
```sql
CREATE TABLE medical_care (
    id INT PRIMARY KEY AUTO_INCREMENT,
    facesheet_id INT,
    care_type ENUM('経管栄養', '痰吸引', '酸素吸入', 'てんかん発作対応', 'インスリン注射'),
    FOREIGN KEY (facesheet_id) REFERENCES facesheet(id)
);
```

### コミュニケーション手段テーブル（多対多関係）
```sql
CREATE TABLE communication_tools (
    id INT PRIMARY KEY AUTO_INCREMENT,
    facesheet_id INT,
    tool_type ENUM('音声言語', '身振り・サイン', '絵カード', '文字・筆談', 'コミュニケーション機器'),
    FOREIGN KEY (facesheet_id) REFERENCES facesheet(id)
);
```

## 🔐 セキュリティ考慮事項

### 1. データ保護
- **暗号化**: 機密情報は暗号化して保存
- **アクセス制御**: 権限管理システムの実装
- **バックアップ**: 定期的なデータバックアップ

### 2. 法的コンプライアンス
- **個人情報保護法**: 適切な同意取得と管理
- **データ保持期間**: 法定保存期間の遵守
- **アクセスログ**: 誰がいつアクセスしたかの記録

## 🚀 導入手順（段階的アプローチ）

### フェーズ1: 簡易版（1-2週間）
1. Google Sheets連携システムの構築
2. 基本的なデータ入力・保存機能
3. 簡単な検索・閲覧機能

### フェーズ2: 中級版（1-2ヶ月）
1. SQLiteを使用したローカルデータベース
2. Pythonによる簡単なWebアプリケーション
3. 基本的なセキュリティ機能

### フェーズ3: 本格版（3-6ヶ月）
1. MySQL/PostgreSQLによる本格データベース
2. 多人数での同時利用対応
3. 高度なセキュリティとバックアップ機能
4. 帳票出力機能

## 💡 推奨する学習の順序

### 初心者向け学習パス
1. **Google Sheets + Apps Script** (1週間)
   - 実際に動くシステムを短期間で構築
   
2. **HTML/CSS/JavaScript基礎** (2-3週間)
   - フロントエンドの基本を理解
   
3. **Python基礎 + Flask** (1-2ヶ月)
   - サーバーサイドプログラミングの習得
   
4. **データベース基礎（SQL）** (2-3週間)
   - データベース操作の基本
   
5. **セキュリティ基礎** (1週間)
   - 安全なシステム構築の知識

## 🛡️ 運用時の注意点

### データ管理
- **定期バックアップ**: 毎日自動バックアップ
- **アクセス権限**: 最小権限の原則
- **データ品質**: 入力チェック機能の実装

### システム保守
- **定期的なアップデート**: セキュリティパッチの適用
- **パフォーマンス監視**: レスポンス時間の測定
- **障害対応**: 緊急時の対応手順

## 📞 サポートリソース

### 技術サポート
- **MySQL公式ドキュメント**: https://dev.mysql.com/doc/
- **Python Flask公式**: https://flask.palletsprojects.com/
- **セキュリティガイドライン**: OWASP Top 10

### 法的サポート
- **個人情報保護委員会**: 法的要件の確認
- **業界団体**: 福祉業界特有の要件

このガイドに従って段階的にシステムを構築することで、安全で実用的なフェイスシート管理システムを実現できます。