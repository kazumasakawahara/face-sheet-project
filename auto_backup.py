#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自動バックアップ機能
定期的なバックアップの自動実行
"""

import os
import sys
import schedule
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Flaskアプリのパスを追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backup_manager import BackupManager

class AutoBackupManager:
    """自動バックアップ管理クラス"""
    
    def __init__(self, backup_dir="backups", log_dir="logs"):
        self.backup_manager = BackupManager(backup_dir)
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # ログ設定
        self.setup_logging()
        
        # 設定
        self.config = {
            "daily_backup_time": "02:00",  # 毎日2時
            "weekly_backup_day": "sunday",  # 毎週日曜日
            "monthly_backup_day": 1,  # 毎月1日
            "max_daily_backups": 7,  # 日次バックアップの保持数
            "max_weekly_backups": 4,  # 週次バックアップの保持数
            "max_monthly_backups": 12,  # 月次バックアップの保持数
            "emergency_backup_threshold": 50  # 緊急バックアップ実行の閾値（レコード数）
        }
    
    def setup_logging(self):
        """ログ設定の初期化"""
        log_file = self.log_dir / f"auto_backup_{datetime.now().strftime('%Y%m')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def schedule_backups(self):
        """バックアップスケジュールの設定"""
        self.logger.info("自動バックアップスケジュールを設定中...")
        
        # 日次バックアップ（毎日2時）
        schedule.every().day.at(self.config["daily_backup_time"]).do(
            self.daily_backup
        )
        
        # 週次バックアップ（毎週日曜日2時30分）
        getattr(schedule.every(), self.config["weekly_backup_day"]).at("02:30").do(
            self.weekly_backup
        )
        
        # 月次バックアップ（毎月1日3時）
        schedule.every().month.do(self.monthly_backup)
        
        self.logger.info("✅ バックアップスケジュールが設定されました")
        self.logger.info(f"  - 日次バックアップ: 毎日 {self.config['daily_backup_time']}")
        self.logger.info(f"  - 週次バックアップ: 毎週{self.config['weekly_backup_day']} 02:30")
        self.logger.info(f"  - 月次バックアップ: 毎月1日 03:00")
    
    def daily_backup(self):
        """日次バックアップの実行"""
        try:
            self.logger.info("📅 日次バックアップを開始...")
            
            timestamp = datetime.now().strftime("%Y%m%d")
            backup_name = f"daily_backup_{timestamp}"
            
            backup_file = self.backup_manager.create_full_backup(backup_name)
            self.logger.info(f"✅ 日次バックアップ完了: {backup_file}")
            
            # 古いバックアップのクリーンアップ
            self.cleanup_old_backups("daily", self.config["max_daily_backups"])
            
        except Exception as e:
            self.logger.error(f"❌ 日次バックアップでエラー: {e}")
    
    def weekly_backup(self):
        """週次バックアップの実行"""
        try:
            self.logger.info("📅 週次バックアップを開始...")
            
            timestamp = datetime.now().strftime("%Y%m%d")
            backup_name = f"weekly_backup_{timestamp}"
            
            backup_file = self.backup_manager.create_full_backup(backup_name)
            self.logger.info(f"✅ 週次バックアップ完了: {backup_file}")
            
            # 古いバックアップのクリーンアップ
            self.cleanup_old_backups("weekly", self.config["max_weekly_backups"])
            
        except Exception as e:
            self.logger.error(f"❌ 週次バックアップでエラー: {e}")
    
    def monthly_backup(self):
        """月次バックアップの実行"""
        try:
            self.logger.info("📅 月次バックアップを開始...")
            
            timestamp = datetime.now().strftime("%Y%m")
            backup_name = f"monthly_backup_{timestamp}"
            
            backup_file = self.backup_manager.create_full_backup(backup_name)
            self.logger.info(f"✅ 月次バックアップ完了: {backup_file}")
            
            # 古いバックアップのクリーンアップ
            self.cleanup_old_backups("monthly", self.config["max_monthly_backups"])
            
        except Exception as e:
            self.logger.error(f"❌ 月次バックアップでエラー: {e}")
    
    def cleanup_old_backups(self, backup_type, max_keep):
        """古いバックアップファイルのクリーンアップ"""
        try:
            backups = self.backup_manager.list_backups()
            
            # 指定タイプのバックアップをフィルタリング
            type_backups = [
                b for b in backups 
                if backup_type in b['filename'] and b['filename'].endswith('.zip')
            ]
            
            # 作成日時でソート（新しい順）
            type_backups.sort(key=lambda x: x['created'], reverse=True)
            
            # 保持数を超えるファイルを削除
            if len(type_backups) > max_keep:
                for backup in type_backups[max_keep:]:
                    if self.backup_manager.delete_backup(backup['filename']):
                        self.logger.info(f"🗑️ 古いバックアップを削除: {backup['filename']}")
                    else:
                        self.logger.warning(f"⚠️ バックアップ削除に失敗: {backup['filename']}")
        
        except Exception as e:
            self.logger.error(f"❌ バックアップクリーンアップでエラー: {e}")
    
    def emergency_backup(self, reason="Manual trigger"):
        """緊急バックアップの実行"""
        try:
            self.logger.info(f"🚨 緊急バックアップを開始... 理由: {reason}")
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"emergency_backup_{timestamp}"
            
            backup_file = self.backup_manager.create_full_backup(backup_name)
            self.logger.info(f"✅ 緊急バックアップ完了: {backup_file}")
            
            return backup_file
            
        except Exception as e:
            self.logger.error(f"❌ 緊急バックアップでエラー: {e}")
            raise
    
    def check_backup_health(self):
        """バックアップの健全性チェック"""
        try:
            backups = self.backup_manager.list_backups()
            
            if not backups:
                self.logger.warning("⚠️ バックアップファイルが存在しません")
                return False
            
            # 最新バックアップの確認
            latest_backup = max(backups, key=lambda x: x['created'])
            latest_date = datetime.fromisoformat(latest_backup['created'])
            days_old = (datetime.now() - latest_date).days
            
            if days_old > 1:
                self.logger.warning(f"⚠️ 最新バックアップが{days_old}日前です")
                return False
            
            # バックアップファイルサイズの確認
            if latest_backup['size'] < 1024:  # 1KB未満
                self.logger.warning("⚠️ 最新バックアップのサイズが異常に小さいです")
                return False
            
            self.logger.info("✅ バックアップの健全性チェック正常")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ バックアップ健全性チェックでエラー: {e}")
            return False
    
    def run_scheduler(self):
        """スケジューラーの実行"""
        self.logger.info("🚀 自動バックアップサービスを開始...")
        
        # スケジュール設定
        self.schedule_backups()
        
        # 初回健全性チェック
        self.check_backup_health()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 1分間隔でチェック
                
        except KeyboardInterrupt:
            self.logger.info("👋 自動バックアップサービスを停止...")
        except Exception as e:
            self.logger.error(f"❌ スケジューラーでエラー: {e}")
    
    def get_next_backup_times(self):
        """次回バックアップ予定時刻の取得"""
        jobs = schedule.jobs
        next_runs = []
        
        for job in jobs:
            next_run = job.next_run
            if next_run:
                job_name = str(job.job_func).split()[1] if hasattr(job.job_func, '__name__') else "Unknown"
                next_runs.append({
                    "type": job_name,
                    "next_run": next_run.isoformat()
                })
        
        return sorted(next_runs, key=lambda x: x['next_run'])
    
    def create_backup_config_file(self):
        """バックアップ設定ファイルの作成"""
        config_file = Path("backup_config.json")
        
        import json
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"📄 バックアップ設定ファイルを作成: {config_file}")
    
    def load_backup_config(self, config_file="backup_config.json"):
        """バックアップ設定ファイルの読み込み"""
        config_path = Path(config_file)
        
        if config_path.exists():
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                loaded_config = json.load(f)
                self.config.update(loaded_config)
            
            self.logger.info(f"📄 バックアップ設定ファイルを読み込み: {config_file}")
        else:
            self.logger.info("📄 設定ファイルが見つかりません。デフォルト設定を使用します。")


def main():
    """メイン実行関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='自動バックアップ管理システム')
    parser.add_argument('--action', choices=['start', 'emergency', 'health-check', 'schedule'], 
                       default='start', help='実行するアクション')
    parser.add_argument('--config', help='設定ファイルのパス')
    
    args = parser.parse_args()
    
    # 自動バックアップマネージャーの初期化
    auto_backup = AutoBackupManager()
    
    # 設定ファイルの読み込み
    if args.config:
        auto_backup.load_backup_config(args.config)
    else:
        auto_backup.load_backup_config()
    
    if args.action == 'start':
        # スケジューラー開始
        auto_backup.run_scheduler()
        
    elif args.action == 'emergency':
        # 緊急バックアップ実行
        backup_file = auto_backup.emergency_backup("手動実行")
        print(f"緊急バックアップ完了: {backup_file}")
        
    elif args.action == 'health-check':
        # 健全性チェック
        is_healthy = auto_backup.check_backup_health()
        print(f"バックアップ健全性: {'正常' if is_healthy else '異常'}")
        
    elif args.action == 'schedule':
        # 次回実行予定の表示
        auto_backup.schedule_backups()
        next_backups = auto_backup.get_next_backup_times()
        print("次回バックアップ予定:")
        for backup in next_backups:
            print(f"  - {backup['type']}: {backup['next_run']}")


if __name__ == '__main__':
    main()