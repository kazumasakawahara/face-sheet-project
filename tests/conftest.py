#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
テスト設定・フィクスチャ
pytest用の共通設定
"""

import pytest
import tempfile
import os
import sys
from datetime import datetime

# アプリケーションのパスを追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from models import db, User, FaceSheet, AuditLog

@pytest.fixture
def client():
    """テスト用Flaskクライアント"""
    # テスト用の一時データベースファイル
    db_fd, temp_db_path = tempfile.mkstemp()
    app.config['DATABASE'] = temp_db_path
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{temp_db_path}'
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    with app.app_context():
        # データベースを初期化
        db.drop_all()
        db.create_all()
        
        with app.test_client() as test_client:
            yield test_client
        
        # テスト後のクリーンアップ
        db.session.remove()
        db.drop_all()
    
    os.close(db_fd)
    os.unlink(temp_db_path)

@pytest.fixture
def admin_user_data():
    """テスト用管理者ユーザーデータ"""
    return {
        'username': 'admin_test',
        'email': 'admin@test.com',
        'full_name': 'テスト管理者',
        'role': '管理者',
        'password': 'testpassword123'
    }

@pytest.fixture
def admin_user(client, admin_user_data):
    """テスト用管理者ユーザー"""
    with app.app_context():
        user = User(
            username=admin_user_data['username'],
            email=admin_user_data['email'],
            full_name=admin_user_data['full_name'],
            role=admin_user_data['role'],
            is_active=True
        )
        user.set_password(admin_user_data['password'])
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        return user_id  # IDだけを返す

@pytest.fixture
def staff_user_data():
    """テスト用一般職員ユーザーデータ"""
    return {
        'username': 'staff_test',
        'email': 'staff@test.com',
        'full_name': 'テスト職員',
        'role': '一般職員',
        'password': 'testpassword123'
    }

@pytest.fixture
def staff_user(client, staff_user_data):
    """テスト用一般職員ユーザー"""
    with app.app_context():
        user = User(
            username=staff_user_data['username'],
            email=staff_user_data['email'],
            full_name=staff_user_data['full_name'],
            role=staff_user_data['role'],
            is_active=True
        )
        user.set_password(staff_user_data['password'])
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        return user_id

@pytest.fixture
def viewer_user_data():
    """テスト用閲覧者ユーザーデータ"""
    return {
        'username': 'viewer_test',
        'email': 'viewer@test.com',
        'full_name': 'テスト閲覧者',
        'role': '閲覧者',
        'password': 'testpassword123'
    }

@pytest.fixture
def viewer_user(client, viewer_user_data):
    """テスト用閲覧者ユーザー"""
    with app.app_context():
        user = User(
            username=viewer_user_data['username'],
            email=viewer_user_data['email'],
            full_name=viewer_user_data['full_name'],
            role=viewer_user_data['role'],
            is_active=True
        )
        user.set_password(viewer_user_data['password'])
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        return user_id

@pytest.fixture
def sample_facesheet(client, staff_user, staff_user_data):
    """テスト用フェイスシートデータ"""
    with app.app_context():
        facesheet = FaceSheet(
            user_id='test-uuid-12345',
            name='テスト利用者',
            furigana='てすとりようしゃ',
            age=25,
            gender='男性',
            disability_grade='区分3',
            disability_type='知的障害',
            created_by=staff_user_data['username']
        )
        db.session.add(facesheet)
        db.session.commit()
        facesheet_id = facesheet.id
        return facesheet_id

@pytest.fixture
def authenticated_admin(client, admin_user):
    """認証済み管理者のセッション"""
    with app.app_context():
        with client.session_transaction() as sess:
            sess['_user_id'] = str(admin_user)
            sess['_fresh'] = True
    return client

@pytest.fixture
def authenticated_staff(client, staff_user):
    """認証済み職員のセッション"""
    with app.app_context():
        with client.session_transaction() as sess:
            sess['_user_id'] = str(staff_user)
            sess['_fresh'] = True
    return client

@pytest.fixture
def authenticated_viewer(client, viewer_user):
    """認証済み閲覧者のセッション"""
    with app.app_context():
        with client.session_transaction() as sess:
            sess['_user_id'] = str(viewer_user)
            sess['_fresh'] = True
    return client