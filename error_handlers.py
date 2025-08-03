#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
エラーハンドリングシステム
グローバルエラーハンドラー、ログ機能
"""

import logging
import traceback
import uuid
from datetime import datetime
from flask import render_template, request, jsonify, current_app, redirect, url_for
from flask_login import current_user
from werkzeug.exceptions import HTTPException
import os

from models import db, AuditLog

class ErrorHandler:
    """エラーハンドリングクラス"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Flaskアプリケーションにエラーハンドラーを登録"""
        # ログ設定の初期化
        self.setup_logging(app)
        
        # HTTPエラーハンドラーの登録
        app.register_error_handler(400, self.handle_bad_request)
        app.register_error_handler(401, self.handle_unauthorized)
        app.register_error_handler(403, self.handle_forbidden)
        app.register_error_handler(404, self.handle_not_found)
        app.register_error_handler(405, self.handle_method_not_allowed)
        app.register_error_handler(500, self.handle_internal_server_error)
        app.register_error_handler(503, self.handle_service_unavailable)
        
        # 一般的な例外ハンドラー
        app.register_error_handler(Exception, self.handle_general_exception)
        
        # カスタム例外ハンドラー
        app.register_error_handler(DatabaseError, self.handle_database_error)
        app.register_error_handler(ValidationError, self.handle_validation_error)
        app.register_error_handler(PermissionError, self.handle_permission_error)
    
    def setup_logging(self, app):
        """ログ設定"""
        # ログディレクトリの作成
        log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # ログファイルパス
        error_log_file = os.path.join(log_dir, 'error.log')
        access_log_file = os.path.join(log_dir, 'access.log')
        
        # エラーログの設定
        error_handler = logging.FileHandler(error_log_file, encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s: %(message)s\n'
            'Request: %(method)s %(url)s\n'
            'User: %(user)s\n'
            'IP: %(ip)s\n'
            'User-Agent: %(user_agent)s\n'
            '%(traceback)s\n' + '-' * 80,
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        error_handler.setFormatter(error_formatter)
        
        # アクセスログの設定
        access_handler = logging.FileHandler(access_log_file, encoding='utf-8')
        access_handler.setLevel(logging.INFO)
        access_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        access_handler.setFormatter(access_formatter)
        
        # ロガーの設定
        app.logger.setLevel(logging.INFO)
        app.logger.addHandler(error_handler)
        app.logger.addHandler(access_handler)
        
        # SQLAlchemyのログ設定
        logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    
    def log_error(self, error, error_id=None):
        """エラーログの記録"""
        try:
            if not error_id:
                error_id = str(uuid.uuid4())[:8]
            
            # ユーザー情報の取得
            user_info = 'Anonymous'
            user_id = None
            if current_user and current_user.is_authenticated:
                user_info = f"{current_user.username} ({current_user.full_name})"
                user_id = current_user.id
            
            # エラー情報の構築
            error_info = {
                'error_id': error_id,
                'error_type': type(error).__name__,
                'error_message': str(error),
                'method': request.method if request else 'Unknown',
                'url': request.url if request else 'Unknown',
                'user': user_info,
                'ip': request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR', 'Unknown')) if request else 'Unknown',
                'user_agent': request.environ.get('HTTP_USER_AGENT', 'Unknown') if request else 'Unknown',
                'traceback': traceback.format_exc() if hasattr(error, '__traceback__') else 'No traceback available'
            }
            
            # アプリケーションログに記録
            current_app.logger.error(
                f"Error ID: {error_id} - {error_info['error_type']}: {error_info['error_message']}",
                extra=error_info
            )
            
            # 監査ログに記録
            self.log_audit_error(user_id, error_info)
            
            return error_id
            
        except Exception as log_error:
            # ログ記録中にエラーが発生した場合
            print(f"Failed to log error: {log_error}")
            return None
    
    def log_audit_error(self, user_id, error_info):
        """監査ログにエラーを記録"""
        try:
            audit_log = AuditLog(
                user_id=user_id,
                action='ERROR',
                target_type='system',
                target_id=error_info.get('error_id'),
                ip_address=error_info.get('ip'),
                user_agent=error_info.get('user_agent'),
                details=f"Error: {error_info.get('error_type')} - {error_info.get('error_message')}"
            )
            db.session.add(audit_log)
            db.session.commit()
        except Exception as audit_error:
            print(f"Failed to log audit error: {audit_error}")
            # 監査ログ記録に失敗してもロールバックして継続
            try:
                db.session.rollback()
            except:
                pass
    
    def handle_bad_request(self, error):
        """400 Bad Request エラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': '不正なリクエストです',
                'error_code': 400,
                'error_id': error_id
            }), 400
        
        return render_template('errors/400.html', error_id=error_id), 400
    
    def handle_unauthorized(self, error):
        """401 Unauthorized エラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': '認証が必要です',
                'error_code': 401,
                'error_id': error_id
            }), 401
        
        # ログインページにリダイレクト
        return redirect(url_for('auth.login', next=request.url))
    
    def handle_forbidden(self, error):
        """403 Forbidden エラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'アクセス権限がありません',
                'error_code': 403,
                'error_id': error_id
            }), 403
        
        return render_template('errors/403.html', error_id=error_id), 403
    
    def handle_not_found(self, error):
        """404 Not Found エラー"""
        # 404エラーは頻繁に発生するためログレベルを下げる
        if current_app.debug:
            self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'リソースが見つかりません',
                'error_code': 404
            }), 404
        
        return render_template('errors/404.html'), 404
    
    def handle_method_not_allowed(self, error):
        """405 Method Not Allowed エラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': '許可されていないHTTPメソッドです',
                'error_code': 405,
                'error_id': error_id
            }), 405
        
        return render_template('errors/405.html', error_id=error_id), 405
    
    def handle_internal_server_error(self, error):
        """500 Internal Server Error エラー"""
        error_id = self.log_error(error)
        
        # データベースエラーの場合はロールバック
        try:
            db.session.rollback()
        except:
            pass
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'サーバー内部エラーが発生しました',
                'error_code': 500,
                'error_id': error_id
            }), 500
        
        return render_template('errors/500.html', error_id=error_id), 500
    
    def handle_service_unavailable(self, error):
        """503 Service Unavailable エラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'サービスが一時的に利用できません',
                'error_code': 503,
                'error_id': error_id
            }), 503
        
        return render_template('errors/503.html', error_id=error_id), 503
    
    def handle_general_exception(self, error):
        """一般的な例外のハンドラー"""
        # HTTPExceptionの場合は専用ハンドラーに委任
        if isinstance(error, HTTPException):
            return error
        
        error_id = self.log_error(error)
        
        # データベースエラーの場合はロールバック
        try:
            db.session.rollback()
        except:
            pass
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': '予期しないエラーが発生しました',
                'error_code': 500,
                'error_id': error_id
            }), 500
        
        return render_template('errors/500.html', error_id=error_id), 500
    
    def handle_database_error(self, error):
        """データベースエラーのハンドラー"""
        error_id = self.log_error(error)
        
        try:
            db.session.rollback()
        except:
            pass
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': 'データベースエラーが発生しました',
                'error_code': 500,
                'error_id': error_id
            }), 500
        
        return render_template('errors/500.html', 
                             error_id=error_id, 
                             error_type='database'), 500
    
    def handle_validation_error(self, error):
        """バリデーションエラーのハンドラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': str(error),
                'error_code': 400,
                'error_id': error_id
            }), 400
        
        return render_template('errors/400.html', 
                             error_id=error_id,
                             error_message=str(error)), 400
    
    def handle_permission_error(self, error):
        """権限エラーのハンドラー"""
        error_id = self.log_error(error)
        
        if request.is_json:
            return jsonify({
                'status': 'error',
                'message': str(error),
                'error_code': 403,
                'error_id': error_id
            }), 403
        
        return render_template('errors/403.html', 
                             error_id=error_id,
                             error_message=str(error)), 403


# カスタム例外クラス
class DatabaseError(Exception):
    """データベース関連のエラー"""
    pass

class ValidationError(Exception):
    """バリデーションエラー"""
    pass

class PermissionError(Exception):
    """権限不足エラー"""
    pass

class BusinessLogicError(Exception):
    """ビジネスロジックエラー"""
    pass


# リクエスト前後のログ記録
def log_request_info():
    """リクエスト情報のログ記録"""
    if current_app.debug:
        user_info = 'Anonymous'
        if current_user and current_user.is_authenticated:
            user_info = current_user.username
        
        current_app.logger.info(
            f"Request: {request.method} {request.url} - User: {user_info} - IP: {request.environ.get('REMOTE_ADDR')}"
        )

def log_response_info(response):
    """レスポンス情報のログ記録"""
    if current_app.debug:
        current_app.logger.info(f"Response: {response.status_code}")
    return response

# エラーハンドラーのインスタンス
error_handler = ErrorHandler()