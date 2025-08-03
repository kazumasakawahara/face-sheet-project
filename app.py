"""
知的障害者支援フェイスシート管理システム
Flask Webアプリケーション
"""

import os
import uuid
from datetime import datetime, date
from flask import Flask, render_template, request, jsonify, send_file
from flask_login import LoginManager, login_required, current_user
from sqlalchemy import or_
from werkzeug.utils import secure_filename
from models import db, FaceSheet, MedicalCare, CommunicationTool, Handbook, User
from backup_manager import BackupManager
from pdf_generator import PDFGenerator
from auth import auth_bp, require_permission
from error_handlers import error_handler, log_request_info, log_response_info

# Flask アプリケーション初期化
app = Flask(__name__)

# 環境変数からSECRET_KEYを取得（テスト環境用のフォールバック付き）
dev_key = 'dev-secret-key-not-for-production'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', dev_key)

# 本番環境でのセキュリティチェック
if (app.config['SECRET_KEY'] == dev_key and 
        not app.config.get('TESTING')):
    print("WARNING: 本番環境では環境変数SECRET_KEYを設定してください！")
    print("WARNING: Please set SECRET_KEY environment variable in production!")

# データベース設定
basedir = os.path.abspath(os.path.dirname(__file__))
default_db_path = os.path.join(basedir, "database", "facesheet.db")
db_uri = os.environ.get('DATABASE_URL') or f'sqlite:///{default_db_path}'
app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 追加のセキュリティ設定
csrf_enabled = os.environ.get('WTF_CSRF_ENABLED', 'true').lower() == 'true'
app.config['WTF_CSRF_ENABLED'] = csrf_enabled

# データベース初期化
db.init_app(app)

# Login Manager初期化
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'このページにアクセスするにはログインが必要です'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Blueprintの登録
app.register_blueprint(auth_bp)

# エラーハンドラーの初期化
error_handler.init_app(app)

# リクエスト前後のログ記録
app.before_request(log_request_info)
app.after_request(log_response_info)

# データベースディレクトリ作成
os.makedirs(os.path.join(basedir, 'database'), exist_ok=True)

# バックアップマネージャーの初期化
backup_manager = BackupManager()

# PDFジェネレーターの初期化
pdf_generator = PDFGenerator()

# メインルート
@app.route('/')
@login_required
def index():
    """メインページ"""
    return render_template('facesheet.html', user=current_user)

@app.route('/backup')
@login_required
@require_permission('backup')
def backup_page():
    """バックアップ管理ページ"""
    return render_template('backup.html', user=current_user)

@app.route('/api/save', methods=['POST'])
def save_facesheet():
    """フェイスシート保存API"""
    try:
        data = request.get_json()
        
        # 既存レコードの検索（UUIDで）
        existing = FaceSheet.query.filter_by(user_id=data.get('user_id')).first()
        
        if existing:
            # 更新
            facesheet = existing
            facesheet.updated_date = date.today()
            facesheet.updated_at = datetime.utcnow()
        else:
            # 新規作成
            facesheet = FaceSheet()
            facesheet.user_id = data.get('user_id') or str(uuid.uuid4())
            facesheet.created_date = date.today()
            facesheet.created_at = datetime.utcnow()
        
        # 基本情報の更新
        update_basic_info(facesheet, data)
        
        # データベースに保存
        if not existing:
            db.session.add(facesheet)
        
        # 関連データの更新
        update_related_data(facesheet, data)
        
        db.session.commit()
        
        return jsonify({
            'status': 'success', 
            'message': 'データが保存されました',
            'user_id': facesheet.user_id
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_facesheets():
    """フェイスシート検索API"""
    try:
        query = request.args.get('q', '').strip()
        category = request.args.get('category', 'all')
        
        if not query:
            return jsonify({'status': 'success', 'results': []})
        
        # 検索クエリの構築
        search_query = build_search_query(query, category)
        facesheets = search_query.limit(20).all()
        
        # 結果を辞書形式に変換
        results = []
        for fs in facesheets:
            result = {
                'user_id': fs.user_id,
                'name': fs.name,
                'furigana': fs.furigana,
                'age': fs.age,
                'disability_grade': fs.disability_grade,
                'disability_type': fs.disability_type,
                'case_manager': fs.case_manager,
                'created_by': fs.created_by,
                'handbook_types': [h.handbook_type for h in fs.handbooks] if fs.handbooks else []
            }
            results.append(result)
        
        return jsonify({'status': 'success', 'results': results})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/generate-uuid', methods=['POST'])
def generate_uuid_api():
    """UUID生成API"""
    try:
        new_uuid = str(uuid.uuid4())
        return jsonify({'status': 'success', 'uuid': new_uuid})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/load/<user_id>', methods=['GET'])
def load_facesheet(user_id):
    """フェイスシート読み込みAPI"""
    try:
        facesheet = FaceSheet.query.filter_by(user_id=user_id).first()
        if not facesheet:
            return jsonify({'status': 'error', 'message': 'データが見つかりません'}), 404
        
        # フェイスシートデータを辞書形式に変換
        data = facesheet.to_dict()
        
        # 関連データの追加
        data['medical_care'] = [mc.care_type for mc in facesheet.medical_care]
        data['communication_tools'] = [ct.tool_type for ct in facesheet.communication_tools]
        data['handbooks'] = [h.to_dict() for h in facesheet.handbooks]
        
        # 手帳交付機関の追加（各手帳タイプ別）
        for handbook in facesheet.handbooks:
            if handbook.handbook_type == '身体障害者手帳':
                data['physical_handbook_authority'] = handbook.authority
                data['physical_handbook_number'] = handbook.handbook_number
                data['physical_handbook_grade'] = handbook.grade
                data['physical_handbook_issue_date'] = handbook.issue_date.isoformat() if handbook.issue_date else None
                data['physical_handbook_expiry'] = handbook.expiry_date.isoformat() if handbook.expiry_date else None
                data['physical_disability_details'] = handbook.disability_details
            elif handbook.handbook_type == '療育手帳':
                data['intellectual_handbook_authority'] = handbook.authority
                data['intellectual_handbook_number'] = handbook.handbook_number
                data['intellectual_handbook_grade'] = handbook.judgment
                data['intellectual_handbook_issue_date'] = handbook.issue_date.isoformat() if handbook.issue_date else None
                data['intellectual_handbook_expiry'] = handbook.expiry_date.isoformat() if handbook.expiry_date else None
                data['intellectual_next_assessment'] = handbook.next_assessment.isoformat() if handbook.next_assessment else None
            elif handbook.handbook_type == '精神障害者保健福祉手帳':
                data['mental_handbook_authority'] = handbook.authority
                data['mental_handbook_number'] = handbook.handbook_number
                data['mental_handbook_grade'] = handbook.grade
                data['mental_handbook_issue_date'] = handbook.issue_date.isoformat() if handbook.issue_date else None
                data['mental_handbook_expiry'] = handbook.expiry_date.isoformat() if handbook.expiry_date else None
                data['mental_disability_details'] = handbook.disability_details
        
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

def update_basic_info(facesheet, data):
    """基本情報の更新"""
    # 文字列フィールド
    string_fields = [
        'name', 'furigana', 'gender', 'address', 'phone', 'guardian',
        'disability_grade', 'support_grade_authority', 'disability_type',
        'iq_level', 'medical_diagnosis', 'medications', 'mobility', 'eating',
        'toilet', 'bathing', 'dressing', 'grooming', 'adl_notes',
        'verbal_understanding', 'verbal_expression', 'communication_notes',
        'positive_behaviors', 'challenging_behaviors', 'behavior_triggers',
        'effective_strategies', 'hobbies', 'social_skills', 'work_activities',
        'short_term_goals', 'long_term_goals', 'support_methods', 'priority_level',
        'emergency_contact1', 'emergency_contact2', 'hospital', 'insurance_number',
        'emergency_procedures', 'risk_factors', 'created_by', 'updated_by',
        'case_manager', 'additional_notes'
    ]
    
    for field in string_fields:
        if field in data:
            setattr(facesheet, field, data[field] or None)
    
    # 整数フィールド
    if 'age' in data and data['age']:
        facesheet.age = int(data['age'])
    
    # 日付フィールド
    date_fields = [
        'birthdate', 'support_grade_date', 'support_grade_expiry',
        'created_date', 'updated_date', 'next_review'
    ]
    
    for field in date_fields:
        if field in data and data[field]:
            try:
                setattr(facesheet, field, datetime.strptime(data[field], '%Y-%m-%d').date())
            except (ValueError, TypeError):
                pass

def update_related_data(facesheet, data):
    """関連データの更新"""
    # 医療的ケアの更新
    if 'medical_care' in data:
        # 既存の医療的ケアを削除
        MedicalCare.query.filter_by(facesheet_id=facesheet.id).delete()
        
        # 新しい医療的ケアを追加
        medical_care_list = data['medical_care']
        if isinstance(medical_care_list, str):
            medical_care_list = [medical_care_list]
        
        for care_type in medical_care_list:
            if care_type and care_type != 'なし':
                medical_care = MedicalCare(
                    facesheet_id=facesheet.id,
                    care_type=care_type
                )
                db.session.add(medical_care)
    
    # コミュニケーション手段の更新
    if 'communication_tools' in data:
        # 既存のコミュニケーション手段を削除
        CommunicationTool.query.filter_by(facesheet_id=facesheet.id).delete()
        
        # 新しいコミュニケーション手段を追加
        comm_tools_list = data['communication_tools']
        if isinstance(comm_tools_list, str):
            comm_tools_list = [comm_tools_list]
        
        for tool_type in comm_tools_list:
            if tool_type:
                comm_tool = CommunicationTool(
                    facesheet_id=facesheet.id,
                    tool_type=tool_type
                )
                db.session.add(comm_tool)
    
    # 手帳情報の更新
    update_handbook_data(facesheet, data)

def update_handbook_data(facesheet, data):
    """手帳情報の更新"""
    # 既存の手帳情報を削除
    Handbook.query.filter_by(facesheet_id=facesheet.id).delete()
    
    # 手帳タイプの確認
    handbook_types = data.get('handbook_types', [])
    if isinstance(handbook_types, str):
        handbook_types = [handbook_types]
    
    # 各手帳タイプの処理
    for handbook_type in handbook_types:
        if handbook_type == 'なし':
            continue
            
        handbook = Handbook(
            facesheet_id=facesheet.id,
            handbook_type=handbook_type
        )
        
        # 手帳タイプ別の詳細情報設定
        if handbook_type == '身体障害者手帳':
            set_physical_handbook_data(handbook, data)
        elif handbook_type == '療育手帳':
            set_intellectual_handbook_data(handbook, data)
        elif handbook_type == '精神障害者保健福祉手帳':
            set_mental_handbook_data(handbook, data)
        
        db.session.add(handbook)

def set_physical_handbook_data(handbook, data):
    """身体障害者手帳データの設定"""
    handbook.handbook_number = data.get('physical_handbook_number')
    handbook.grade = data.get('physical_handbook_grade')
    handbook.authority = data.get('physical_handbook_authority')
    handbook.disability_details = data.get('physical_disability_details')
    
    # 日付フィールド
    if data.get('physical_handbook_issue_date'):
        try:
            handbook.issue_date = datetime.strptime(data['physical_handbook_issue_date'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass
    
    if data.get('physical_handbook_expiry'):
        try:
            handbook.expiry_date = datetime.strptime(data['physical_handbook_expiry'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass

def set_intellectual_handbook_data(handbook, data):
    """療育手帳データの設定"""
    handbook.handbook_number = data.get('intellectual_handbook_number')
    handbook.judgment = data.get('intellectual_handbook_grade')
    handbook.authority = data.get('intellectual_handbook_authority')
    
    # 日付フィールド
    if data.get('intellectual_handbook_issue_date'):
        try:
            handbook.issue_date = datetime.strptime(data['intellectual_handbook_issue_date'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass
    
    if data.get('intellectual_handbook_expiry'):
        try:
            handbook.expiry_date = datetime.strptime(data['intellectual_handbook_expiry'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass
    
    if data.get('intellectual_next_assessment'):
        try:
            handbook.next_assessment = datetime.strptime(data['intellectual_next_assessment'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass

def set_mental_handbook_data(handbook, data):
    """精神障害者保健福祉手帳データの設定"""
    handbook.handbook_number = data.get('mental_handbook_number')
    handbook.grade = data.get('mental_handbook_grade')
    handbook.authority = data.get('mental_handbook_authority')
    handbook.disability_details = data.get('mental_disability_details')
    
    # 日付フィールド
    if data.get('mental_handbook_issue_date'):
        try:
            handbook.issue_date = datetime.strptime(data['mental_handbook_issue_date'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass
    
    if data.get('mental_handbook_expiry'):
        try:
            handbook.expiry_date = datetime.strptime(data['mental_handbook_expiry'], '%Y-%m-%d').date()
        except (ValueError, TypeError, KeyError):
            pass

def build_search_query(query, category):
    """検索クエリの構築"""
    base_query = FaceSheet.query
    
    if category == 'name':
        return base_query.filter(
            or_(
                FaceSheet.name.contains(query),
                FaceSheet.furigana.contains(query)
            )
        )
    elif category == 'id':
        return base_query.filter(FaceSheet.user_id.contains(query))
    elif category == 'basic':
        return base_query.filter(
            or_(
                FaceSheet.address.contains(query),
                FaceSheet.phone.contains(query),
                FaceSheet.guardian.contains(query)
            )
        )
    elif category == 'disability':
        return base_query.filter(
            or_(
                FaceSheet.disability_grade.contains(query),
                FaceSheet.disability_type.contains(query),
                FaceSheet.medical_diagnosis.contains(query)
            )
        )
    elif category == 'staff':
        return base_query.filter(
            or_(
                FaceSheet.created_by.contains(query),
                FaceSheet.updated_by.contains(query),
                FaceSheet.case_manager.contains(query)
            )
        )
    else:  # all
        return base_query.filter(
            or_(
                FaceSheet.name.contains(query),
                FaceSheet.furigana.contains(query),
                FaceSheet.user_id.contains(query),
                FaceSheet.address.contains(query),
                FaceSheet.phone.contains(query),
                FaceSheet.guardian.contains(query),
                FaceSheet.disability_grade.contains(query),
                FaceSheet.disability_type.contains(query),
                FaceSheet.medical_diagnosis.contains(query),
                FaceSheet.created_by.contains(query),
                FaceSheet.updated_by.contains(query),
                FaceSheet.case_manager.contains(query)
            )
        )

# バックアップ関連のAPIエンドポイント
@app.route('/api/backup/create', methods=['POST'])
def create_backup():
    """バックアップ作成API"""
    try:
        data = request.get_json() or {}
        backup_type = data.get('type', 'full')
        backup_name = data.get('name')
        user_id = data.get('user_id')
        
        if backup_type == 'full':
            backup_file = backup_manager.create_full_backup(backup_name)
            message = f"完全バックアップが作成されました"
        elif backup_type == 'individual' and user_id:
            backup_file = backup_manager.create_individual_backup(user_id, backup_name)
            message = f"個別バックアップが作成されました"
        else:
            return jsonify({'status': 'error', 'message': '無効なバックアップタイプです'}), 400
        
        return jsonify({
            'status': 'success',
            'message': message,
            'backup_file': os.path.basename(backup_file)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/backup/list', methods=['GET'])
def list_backups():
    """バックアップ一覧API"""
    try:
        backups = backup_manager.list_backups()
        return jsonify({'status': 'success', 'backups': backups})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/backup/download/<filename>')
def download_backup(filename):
    """バックアップファイルのダウンロード"""
    try:
        backup_file = backup_manager.backup_dir / secure_filename(filename)
        if not backup_file.exists():
            return jsonify({'status': 'error', 'message': 'ファイルが見つかりません'}), 404
        
        return send_file(
            backup_file,
            as_attachment=True,
            download_name=filename,
            mimetype='application/zip' if filename.endswith('.zip') else 'application/json'
        )
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/backup/restore', methods=['POST'])
def restore_backup():
    """バックアップ復元API"""
    try:
        if 'backup_file' not in request.files:
            return jsonify({'status': 'error', 'message': 'バックアップファイルが指定されていません'}), 400
        
        file = request.files['backup_file']
        if file.filename == '':
            return jsonify({'status': 'error', 'message': 'ファイルが選択されていません'}), 400
        
        restore_mode = request.form.get('restore_mode', 'replace')
        
        # 一時ファイルとして保存
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            file.save(tmp_file.name)
            
            # 復元実行
            result = backup_manager.restore_from_backup(tmp_file.name, restore_mode)
            
            # 一時ファイルを削除
            os.unlink(tmp_file.name)
        
        return jsonify({
            'status': 'success',
            'message': f"復元が完了しました。インポート: {result['imported']}件, 更新: {result['updated']}件, スキップ: {result['skipped']}件",
            'result': result
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/backup/delete/<filename>', methods=['DELETE'])
def delete_backup(filename):
    """バックアップファイル削除API"""
    try:
        if backup_manager.delete_backup(secure_filename(filename)):
            return jsonify({'status': 'success', 'message': 'バックアップファイルが削除されました'})
        else:
            return jsonify({'status': 'error', 'message': 'ファイルが見つかりません'}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# PDF出力関連のAPIエンドポイント
@app.route('/api/pdf/individual/<user_id>')
def generate_individual_pdf(user_id):
    """個別フェイスシートPDF生成API"""
    try:
        pdf_file = pdf_generator.create_individual_facesheet_pdf(user_id)
        
        return send_file(
            pdf_file,
            as_attachment=True,
            download_name=os.path.basename(pdf_file),
            mimetype='application/pdf'
        )
    except ValueError as e:
        return jsonify({'status': 'error', 'message': str(e)}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/pdf/list')
def generate_list_pdf():
    """一覧表PDF生成API"""
    try:
        search_params = request.args.to_dict()
        pdf_file = pdf_generator.create_summary_list_pdf(search_params)
        
        return send_file(
            pdf_file,
            as_attachment=True,
            download_name=os.path.basename(pdf_file),
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/pdf/preview/<user_id>')
def preview_individual_pdf(user_id):
    """個別フェイスシートPDFプレビューAPI"""
    try:
        pdf_file = pdf_generator.create_individual_facesheet_pdf(user_id)
        
        return send_file(
            pdf_file,
            as_attachment=False,
            download_name=os.path.basename(pdf_file),
            mimetype='application/pdf'
        )
    except ValueError as e:
        return jsonify({'status': 'error', 'message': str(e)}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)