#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初期管理者ユーザー作成スクリプト
"""

import os
import sys
from datetime import datetime

# Flaskアプリのパスを追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, User

def create_admin_user():
    """初期管理者ユーザーの作成"""
    with app.app_context():
        # データベースの初期化
        db.create_all()
        
        # 既存の管理者ユーザーをチェック
        admin_user = User.query.filter_by(username='admin').first()
        
        if admin_user:
            print("⚠️ 管理者ユーザー 'admin' は既に存在します")
            
            # パスワードリセットの選択肢を提供
            reset_password = input("パスワードをリセットしますか？ (y/N): ").strip().lower()
            if reset_password == 'y':
                new_password = input("新しいパスワードを入力してください: ").strip()
                if len(new_password) < 8:
                    print("❌ パスワードは8文字以上で入力してください")
                    return
                
                admin_user.set_password(new_password)
                admin_user.updated_at = datetime.utcnow()
                db.session.commit()
                print("✅ 管理者ユーザーのパスワードをリセットしました")
            return
        
        # 新しい管理者ユーザーの作成
        print("🔧 初期管理者ユーザーを作成します")
        print("=" * 40)
        
        # ユーザー情報の入力
        username = input("ユーザー名 (デフォルト: admin): ").strip() or "admin"
        email = input("メールアドレス: ").strip()
        full_name = input("フルネーム: ").strip()
        password = input("パスワード (8文字以上): ").strip()
        
        # バリデーション
        if not email:
            print("❌ メールアドレスは必須です")
            return
        
        if not full_name:
            print("❌ フルネームは必須です")
            return
        
        if len(password) < 8:
            print("❌ パスワードは8文字以上で入力してください")
            return
        
        # 重複チェック
        if User.query.filter_by(username=username).first():
            print(f"❌ ユーザー名 '{username}' は既に使用されています")
            return
        
        if User.query.filter_by(email=email).first():
            print(f"❌ メールアドレス '{email}' は既に使用されています")
            return
        
        # ユーザー作成
        try:
            admin_user = User(
                username=username,
                email=email,
                full_name=full_name,
                role='管理者',
                is_active=True
            )
            admin_user.set_password(password)
            
            db.session.add(admin_user)
            db.session.commit()
            
            print("✅ 管理者ユーザーを作成しました")
            print(f"   ユーザー名: {username}")
            print(f"   メール: {email}")
            print(f"   氏名: {full_name}")
            print(f"   権限: 管理者")
            print("\n🔐 このユーザー名とパスワードでログインできます")
            
        except Exception as e:
            print(f"❌ ユーザー作成エラー: {e}")
            db.session.rollback()

def create_sample_users():
    """サンプルユーザーの作成"""
    with app.app_context():
        sample_users = [
            {
                'username': 'staff1',
                'email': 'staff1@example.com',
                'full_name': '一般職員1',
                'role': '一般職員',
                'password': 'password123'
            },
            {
                'username': 'viewer1',
                'email': 'viewer1@example.com',
                'full_name': '閲覧者1',
                'role': '閲覧者',
                'password': 'password123'
            }
        ]
        
        created_count = 0
        
        for user_data in sample_users:
            # 既存チェック
            if User.query.filter_by(username=user_data['username']).first():
                print(f"⚠️ ユーザー '{user_data['username']}' は既に存在します")
                continue
            
            try:
                user = User(
                    username=user_data['username'],
                    email=user_data['email'],
                    full_name=user_data['full_name'],
                    role=user_data['role'],
                    is_active=True
                )
                user.set_password(user_data['password'])
                
                db.session.add(user)
                created_count += 1
                
            except Exception as e:
                print(f"❌ ユーザー '{user_data['username']}' 作成エラー: {e}")
                continue
        
        if created_count > 0:
            try:
                db.session.commit()
                print(f"✅ {created_count}件のサンプルユーザーを作成しました")
                
                print("\n📋 作成されたサンプルユーザー:")
                for user_data in sample_users:
                    print(f"   - {user_data['username']} ({user_data['role']}) / password: {user_data['password']}")
                    
            except Exception as e:
                print(f"❌ サンプルユーザー作成エラー: {e}")
                db.session.rollback()

def main():
    """メイン実行関数"""
    print("🏥 フェイスシート管理システム - ユーザー初期設定")
    print("=" * 50)
    
    # 管理者ユーザーの作成
    create_admin_user()
    
    # サンプルユーザーの作成選択
    print("\n" + "=" * 50)
    create_samples = input("サンプルユーザーも作成しますか？ (y/N): ").strip().lower()
    if create_samples == 'y':
        create_sample_users()
    
    print("\n🎉 セットアップが完了しました！")
    print("   以下のコマンドでアプリケーションを起動してください:")
    print("   python app.py")

if __name__ == '__main__':
    main()