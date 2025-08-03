"""
データベースモデル定義
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, Boolean, ForeignKey, Enum
from sqlalchemy.orm import relationship
import uuid

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """ユーザー認証テーブル"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(Enum('管理者', '一般職員', '閲覧者', name='user_role_enum'), default='一般職員')
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        """パスワードのハッシュ化"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """パスワードの確認"""
        return check_password_hash(self.password_hash, password)
    
    def has_permission(self, action):
        """権限チェック"""
        permissions = {
            '管理者': ['create', 'read', 'update', 'delete', 'backup', 'admin'],
            '一般職員': ['create', 'read', 'update', 'backup'],
            '閲覧者': ['read']
        }
        return action in permissions.get(self.role, [])
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class AuditLog(db.Model):
    """監査ログテーブル"""
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    action = Column(String(50), nullable=False)  # CREATE, READ, UPDATE, DELETE, LOGIN, LOGOUT
    target_type = Column(String(50))  # facesheet, user, backup, etc.
    target_id = Column(String(100))  # target record ID
    ip_address = Column(String(45))  # IPv4/IPv6 address
    user_agent = Column(Text)
    details = Column(Text)  # Additional details in JSON format
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # リレーション
    user = relationship('User', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.action} by {self.user_id}>'
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None,
            'action': self.action,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'details': self.details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

class FaceSheet(db.Model):
    """フェイスシートメインテーブル"""
    __tablename__ = 'facesheet'
    
    # 主キー
    id = Column(Integer, primary_key=True)
    user_id = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    
    # 基本情報
    name = Column(String(100), nullable=False)
    furigana = Column(String(100))
    birthdate = Column(Date)
    age = Column(Integer)
    gender = Column(Enum('男性', '女性', 'その他', name='gender_enum'))
    address = Column(Text)
    phone = Column(String(20))
    guardian = Column(String(100))
    
    # 障害支援区分情報
    disability_grade = Column(Enum('区分1', '区分2', '区分3', '区分4', '区分5', '区分6', '未判定', name='disability_grade_enum'))
    support_grade_date = Column(Date)
    support_grade_authority = Column(String(200))
    support_grade_expiry = Column(Date)
    
    # 障害・医療情報
    disability_type = Column(Enum('知的障害', '身体障害', '精神障害', '発達障害', '重複障害', name='disability_type_enum'))
    iq_level = Column(String(50))
    medical_diagnosis = Column(Text)
    medications = Column(Text)
    
    # ADL情報
    mobility = Column(Enum('自立', '一部介助', '全介助', '車椅子使用', name='mobility_enum'))
    eating = Column(Enum('自立', '見守り', '一部介助', '全介助', name='eating_enum'))
    toilet = Column(Enum('自立', '見守り', '一部介助', 'おむつ使用', name='toilet_enum'))
    bathing = Column(Enum('自立', '見守り', '一部介助', '全介助', name='bathing_enum'))
    dressing = Column(Enum('自立', '見守り', '一部介助', '全介助', name='dressing_enum'))
    grooming = Column(Enum('自立', '見守り', '一部介助', '全介助', name='grooming_enum'))
    adl_notes = Column(Text)
    
    # コミュニケーション
    verbal_understanding = Column(Enum('良好', '簡単な指示理解可', '視覚的手がかり必要', '困難', name='verbal_understanding_enum'))
    verbal_expression = Column(Enum('明瞭な発語', '単語レベル', '身振り中心', '発語なし', name='verbal_expression_enum'))
    communication_notes = Column(Text)
    
    # 行動特性
    positive_behaviors = Column(Text)
    challenging_behaviors = Column(Text)
    behavior_triggers = Column(Text)
    effective_strategies = Column(Text)
    
    # 社会生活
    hobbies = Column(Text)
    social_skills = Column(Text)
    work_activities = Column(Text)
    
    # 支援計画
    short_term_goals = Column(Text)
    long_term_goals = Column(Text)
    support_methods = Column(Text)
    priority_level = Column(Enum('高', '中', '低', name='priority_enum'))
    
    # 緊急時対応
    emergency_contact1 = Column(String(200))
    emergency_contact2 = Column(String(200))
    hospital = Column(String(200))
    insurance_number = Column(String(50))
    emergency_procedures = Column(Text)
    risk_factors = Column(Text)
    
    # 記録情報
    created_date = Column(Date)
    created_by = Column(String(100))
    updated_date = Column(Date)
    updated_by = Column(String(100))
    next_review = Column(Date)
    case_manager = Column(String(100))
    additional_notes = Column(Text)
    
    # システム管理
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # リレーション
    medical_care = relationship('MedicalCare', back_populates='facesheet', cascade='all, delete-orphan')
    communication_tools = relationship('CommunicationTool', back_populates='facesheet', cascade='all, delete-orphan')
    handbooks = relationship('Handbook', back_populates='facesheet', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<FaceSheet {self.name}>'
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'furigana': self.furigana,
            'birthdate': self.birthdate.isoformat() if self.birthdate else None,
            'age': self.age,
            'gender': self.gender,
            'address': self.address,
            'phone': self.phone,
            'guardian': self.guardian,
            'disability_grade': self.disability_grade,
            'support_grade_date': self.support_grade_date.isoformat() if self.support_grade_date else None,
            'support_grade_authority': self.support_grade_authority,
            'support_grade_expiry': self.support_grade_expiry.isoformat() if self.support_grade_expiry else None,
            'disability_type': self.disability_type,
            'iq_level': self.iq_level,
            'medical_diagnosis': self.medical_diagnosis,
            'medications': self.medications,
            'mobility': self.mobility,
            'eating': self.eating,
            'toilet': self.toilet,
            'bathing': self.bathing,
            'dressing': self.dressing,
            'grooming': self.grooming,
            'adl_notes': self.adl_notes,
            'verbal_understanding': self.verbal_understanding,
            'verbal_expression': self.verbal_expression,
            'communication_notes': self.communication_notes,
            'positive_behaviors': self.positive_behaviors,
            'challenging_behaviors': self.challenging_behaviors,
            'behavior_triggers': self.behavior_triggers,
            'effective_strategies': self.effective_strategies,
            'hobbies': self.hobbies,
            'social_skills': self.social_skills,
            'work_activities': self.work_activities,
            'short_term_goals': self.short_term_goals,
            'long_term_goals': self.long_term_goals,
            'support_methods': self.support_methods,
            'priority_level': self.priority_level,
            'emergency_contact1': self.emergency_contact1,
            'emergency_contact2': self.emergency_contact2,
            'hospital': self.hospital,
            'insurance_number': self.insurance_number,
            'emergency_procedures': self.emergency_procedures,
            'risk_factors': self.risk_factors,
            'created_date': self.created_date.isoformat() if self.created_date else None,
            'created_by': self.created_by,
            'updated_date': self.updated_date.isoformat() if self.updated_date else None,
            'updated_by': self.updated_by,
            'next_review': self.next_review.isoformat() if self.next_review else None,
            'case_manager': self.case_manager,
            'additional_notes': self.additional_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class MedicalCare(db.Model):
    """医療的ケア（多対多関係）"""
    __tablename__ = 'medical_care'
    
    id = Column(Integer, primary_key=True)
    facesheet_id = Column(Integer, ForeignKey('facesheet.id'), nullable=False)
    care_type = Column(Enum('経管栄養', '痰吸引', '酸素吸入', 'てんかん発作対応', 'インスリン注射', name='care_type_enum'))
    
    # リレーション
    facesheet = relationship('FaceSheet', back_populates='medical_care')
    
    def __repr__(self):
        return f'<MedicalCare {self.care_type}>'

class CommunicationTool(db.Model):
    """コミュニケーション手段（多対多関係）"""
    __tablename__ = 'communication_tools'
    
    id = Column(Integer, primary_key=True)
    facesheet_id = Column(Integer, ForeignKey('facesheet.id'), nullable=False)
    tool_type = Column(Enum('音声言語', '身振り・サイン', '絵カード', '文字・筆談', 'コミュニケーション機器', name='tool_type_enum'))
    
    # リレーション
    facesheet = relationship('FaceSheet', back_populates='communication_tools')
    
    def __repr__(self):
        return f'<CommunicationTool {self.tool_type}>'

class Handbook(db.Model):
    """障害者手帳情報"""
    __tablename__ = 'handbooks'
    
    id = Column(Integer, primary_key=True)
    facesheet_id = Column(Integer, ForeignKey('facesheet.id'), nullable=False)
    handbook_type = Column(Enum('身体障害者手帳', '療育手帳', '精神障害者保健福祉手帳', name='handbook_type_enum'))
    
    # 共通項目
    handbook_number = Column(String(50))
    issue_date = Column(Date)
    authority = Column(String(200))
    expiry_date = Column(Date)
    
    # 身体障害者手帳・精神障害者保健福祉手帳用（1-6級 / 1-3級）
    grade = Column(String(10))
    
    # 療育手帳用（A/B判定）
    judgment = Column(String(20))
    next_assessment = Column(Date)
    
    # 障害詳細（身体障害者手帳・精神障害者保健福祉手帳）
    disability_details = Column(Text)
    
    # リレーション
    facesheet = relationship('FaceSheet', back_populates='handbooks')
    
    def __repr__(self):
        return f'<Handbook {self.handbook_type}>'
    
    def to_dict(self):
        """辞書形式に変換"""
        return {
            'id': self.id,
            'handbook_type': self.handbook_type,
            'handbook_number': self.handbook_number,
            'issue_date': self.issue_date.isoformat() if self.issue_date else None,
            'authority': self.authority,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'grade': self.grade,
            'judgment': self.judgment,
            'next_assessment': self.next_assessment.isoformat() if self.next_assessment else None,
            'disability_details': self.disability_details
        }