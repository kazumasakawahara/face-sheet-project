#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
認証・認可システム
ログイン、ログアウト、権限管理機能
"""

from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.urls import url_parse


from models import db, User, AuditLog

# Blueprintの作成
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """ログイン処理"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username', '').strip()
        password = data.get('password', '')
        remember_me = data.get('remember_me', False)
        
        if not username or not password:
            error_msg = 'ユーザー名とパスワードを入力してください'
            if request.is_json:
                return jsonify({'status': 'error', 'message': error_msg}), 400
            flash(error_msg, 'error')
            return render_template('auth/login.html')
        
        # ユーザー認証
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_active:
            # ログイン成功
            login_user(user, remember=remember_me)
            
            # 最終ログイン時刻の更新
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # 監査ログの記録
            log_audit_action(
                user_id=user.id,
                action='LOGIN',
                target_type='user',
                target_id=str(user.id),
                details=f'ユーザー {username} がログインしました'
            )
            
            # リダイレクト先の決定
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('index')
            
            if request.is_json:
                return jsonify({
                    'status': 'success',
                    'message': 'ログインしました',
                    'redirect': next_page,
                    'user': user.to_dict()
                })
            
            flash(f'ようこそ、{user.full_name}さん', 'success')
            return redirect(next_page)
        else:
            # ログイン失敗
            error_msg = 'ユーザー名またはパスワードが正しくありません'
            
            # 失敗ログの記録
            log_audit_action(
                user_id=None,
                action='LOGIN_FAILED',
                target_type='user',
                target_id=username,
                details=f'ログイン失敗: {username}'
            )
            
            if request.is_json:
                return jsonify({'status': 'error', 'message': error_msg}), 401
            flash(error_msg, 'error')
            return render_template('auth/login.html')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    """ログアウト処理"""
    user_id = current_user.id
    username = current_user.username
    
    # 監査ログの記録
    log_audit_action(
        user_id=user_id,
        action='LOGOUT',
        target_type='user',
        target_id=str(user_id),
        details=f'ユーザー {username} がログアウトしました'
    )
    
    logout_user()
    
    if request.is_json:
        return jsonify({'status': 'success', 'message': 'ログアウトしました'})
    
    flash('ログアウトしました', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
@login_required
def profile():
    """プロフィール表示"""
    return render_template('auth/profile.html', user=current_user)

@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """パスワード変更"""
    try:
        data = request.get_json() if request.is_json else request.form
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')
        
        # バリデーション
        if not current_password or not new_password or not confirm_password:
            raise ValueError('すべての項目を入力してください')
        
        if not current_user.check_password(current_password):
            raise ValueError('現在のパスワードが正しくありません')
        
        if new_password != confirm_password:
            raise ValueError('新しいパスワードが一致しません')
        
        if len(new_password) < 8:
            raise ValueError('パスワードは8文字以上で入力してください')
        
        # パスワード更新
        current_user.set_password(new_password)
        current_user.updated_at = datetime.utcnow()
        db.session.commit()
        
        # 監査ログの記録
        log_audit_action(
            user_id=current_user.id,
            action='UPDATE',
            target_type='user',
            target_id=str(current_user.id),
            details='パスワードを変更しました'
        )
        
        if request.is_json:
            return jsonify({'status': 'success', 'message': 'パスワードを変更しました'})
        
        flash('パスワードを変更しました', 'success')
        return redirect(url_for('auth.profile'))
        
    except ValueError as e:
        if request.is_json:
            return jsonify({'status': 'error', 'message': str(e)}), 400
        flash(str(e), 'error')
        return redirect(url_for('auth.profile'))
    except Exception as e:
        current_app.logger.error(f'パスワード変更エラー: {e}')
        db.session.rollback()
        if request.is_json:
            return jsonify({'status': 'error', 'message': 'パスワード変更に失敗しました'}), 500
        flash('パスワード変更に失敗しました', 'error')
        return redirect(url_for('auth.profile'))

@auth_bp.route('/admin/users')
@login_required
def admin_users():
    """ユーザー管理（管理者のみ）"""
    if not current_user.has_permission('admin'):
        flash('管理者権限が必要です', 'error')
        return redirect(url_for('index'))
    
    users = User.query.all()
    return render_template('auth/admin_users.html', users=users)

@auth_bp.route('/admin/users/create', methods=['POST'])
@login_required
def create_user():
    """ユーザー作成（管理者のみ）"""
    if not current_user.has_permission('admin'):
        return jsonify({'status': 'error', 'message': '管理者権限が必要です'}), 403
    
    try:
        data = request.get_json()
        
        # バリデーション
        required_fields = ['username', 'email', 'password', 'full_name', 'role']
        for field in required_fields:
            if not data.get(field):
                raise ValueError(f'{field} は必須項目です')
        
        # 重複チェック
        if User.query.filter_by(username=data['username']).first():
            raise ValueError('このユーザー名は既に使用されています')
        
        if User.query.filter_by(email=data['email']).first():
            raise ValueError('このメールアドレスは既に使用されています')
        
        # ユーザー作成
        user = User(
            username=data['username'],
            email=data['email'],
            full_name=data['full_name'],
            role=data['role'],
            is_active=data.get('is_active', True)
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # 監査ログの記録
        log_audit_action(
            user_id=current_user.id,
            action='CREATE',
            target_type='user',
            target_id=str(user.id),
            details=f'ユーザー {user.username} を作成しました'
        )
        
        return jsonify({
            'status': 'success',
            'message': 'ユーザーを作成しました',
            'user': user.to_dict()
        })
        
    except ValueError as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
    except Exception as e:
        current_app.logger.error(f'ユーザー作成エラー: {e}')
        db.session.rollback()
        return jsonify({'status': 'error', 'message': 'ユーザー作成に失敗しました'}), 500

@auth_bp.route('/admin/users/<int:user_id>/toggle', methods=['POST'])
@login_required
def toggle_user_active(user_id):
    """ユーザーの有効/無効切り替え（管理者のみ）"""
    if not current_user.has_permission('admin'):
        return jsonify({'status': 'error', 'message': '管理者権限が必要です'}), 403
    
    try:
        user = User.query.get_or_404(user_id)
        
        # 自分自身は無効化できない
        if user.id == current_user.id:
            return jsonify({'status': 'error', 'message': '自分自身を無効化することはできません'}), 400
        
        user.is_active = not user.is_active
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        # 監査ログの記録
        action_text = '有効化' if user.is_active else '無効化'
        log_audit_action(
            user_id=current_user.id,
            action='UPDATE',
            target_type='user',
            target_id=str(user.id),
            details=f'ユーザー {user.username} を{action_text}しました'
        )
        
        return jsonify({
            'status': 'success',
            'message': f'ユーザーを{action_text}しました',
            'user': user.to_dict()
        })
        
    except Exception as e:
        current_app.logger.error(f'ユーザー状態変更エラー: {e}')
        db.session.rollback()
        return jsonify({'status': 'error', 'message': 'ユーザー状態の変更に失敗しました'}), 500

@auth_bp.route('/admin/audit-logs')
@login_required
def audit_logs():
    """監査ログ表示（管理者のみ）"""
    if not current_user.has_permission('admin'):
        flash('管理者権限が必要です', 'error')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('auth/audit_logs.html', logs=logs)

def log_audit_action(user_id, action, target_type=None, target_id=None, details=None):
    """監査ログの記録"""
    try:
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR')),
            user_agent=request.environ.get('HTTP_USER_AGENT'),
            details=details
        )
        db.session.add(audit_log)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f'監査ログ記録エラー: {e}')
        db.session.rollback()

def require_permission(permission):
    """権限チェックデコレーター"""
    def decorator(f):
        @login_required
        def decorated_function(*args, **kwargs):
            if not current_user.has_permission(permission):
                if request.is_json:
                    return jsonify({'status': 'error', 'message': '権限が不足しています'}), 403
                flash('権限が不足しています', 'error')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        decorated_function.__name__ = f.__name__
        return decorated_function
    return decorator