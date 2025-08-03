#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
テスト実行スクリプト
"""

import subprocess
import sys
import os
import argparse

def run_command(command, description):
    """コマンド実行とエラーハンドリング"""
    print(f"\n🔧 {description}")
    print("=" * 50)
    
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("Warning:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ エラー: {e}")
        print(f"出力: {e.stdout}")
        print(f"エラー: {e.stderr}")
        return False

def check_dependencies():
    """テスト依存関係のチェック"""
    print("📦 テスト依存関係をチェック中...")
    
    required_packages = ['pytest', 'pytest-cov', 'pytest-html']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"⚠️ 以下のパッケージが必要です: {', '.join(missing_packages)}")
        install = input("インストールしますか？ (y/N): ").strip().lower()
        if install == 'y':
            for package in missing_packages:
                if not run_command(f"pip install {package}", f"{package}をインストール"):
                    return False
        else:
            print("❌ 必要なパッケージがインストールされていません")
            return False
    
    print("✅ 依存関係OK")
    return True

def run_tests(test_type='all', verbose=False, coverage=False, html_report=False):
    """テスト実行"""
    if not check_dependencies():
        return False
    
    # テストコマンドの構築
    base_cmd = "python -m pytest"
    
    if verbose:
        base_cmd += " -v"
    
    if coverage:
        base_cmd += " --cov=. --cov-report=term-missing"
        if html_report:
            base_cmd += " --cov-report=html:htmlcov"
    
    if html_report and not coverage:
        base_cmd += " --html=test_report.html --self-contained-html"
    
    # テストタイプ別の実行
    success = True
    
    if test_type in ['all', 'unit']:
        print("🧪 ユニットテストを実行中...")
        cmd = f"{base_cmd} tests/test_models.py tests/test_auth.py"
        if not run_command(cmd, "ユニットテスト実行"):
            success = False
    
    if test_type in ['all', 'integration']:
        print("🔗 統合テストを実行中...")
        cmd = f"{base_cmd} tests/test_facesheet_api.py"
        if not run_command(cmd, "統合テスト実行"):
            success = False
    
    if test_type == 'all':
        print("🎯 全テストを実行中...")
        cmd = f"{base_cmd} tests/"
        if not run_command(cmd, "全テスト実行"):
            success = False
    
    return success

def lint_check():
    """コード品質チェック"""
    print("🔍 コード品質をチェック中...")
    
    # Flake8でのリンティング
    lint_cmd = "python -m flake8 --max-line-length=120 --ignore=E501,W503 *.py tests/"
    if run_command(lint_cmd, "コードスタイルチェック"):
        print("✅ コードスタイルOK")
        return True
    else:
        print("⚠️ コードスタイルに問題があります")
        return False

def security_check():
    """セキュリティチェック"""
    print("🔒 セキュリティをチェック中...")
    
    # Banditでのセキュリティチェック
    security_cmd = "python -m bandit -r . -f json -o security_report.json"
    try:
        result = subprocess.run(security_cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ セキュリティチェックOK")
            return True
        else:
            print("⚠️ セキュリティ上の懸念が見つかりました")
            print("詳細は security_report.json を確認してください")
            return False
    except Exception as e:
        print(f"⚠️ セキュリティチェックでエラー: {e}")
        print("banditがインストールされていない可能性があります")
        return False

def performance_test():
    """パフォーマンステスト"""
    print("⚡ パフォーマンステストを実行中...")
    
    perf_cmd = "python -m pytest tests/ --benchmark-only"
    try:
        result = subprocess.run(perf_cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ パフォーマンステストOK")
            print(result.stdout)
            return True
        else:
            print("⚠️ パフォーマンステストでエラー")
            return False
    except Exception as e:
        print(f"⚠️ パフォーマンステストでエラー: {e}")
        print("pytest-benchmarkがインストールされていない可能性があります")
        return False

def main():
    """メイン実行関数"""
    parser = argparse.ArgumentParser(description='フェイスシート管理システム テスト実行')
    parser.add_argument('--type', choices=['all', 'unit', 'integration'], 
                       default='all', help='実行するテストタイプ')
    parser.add_argument('--verbose', '-v', action='store_true', help='詳細出力')
    parser.add_argument('--coverage', '-c', action='store_true', help='カバレッジレポート生成')
    parser.add_argument('--html', action='store_true', help='HTMLレポート生成')
    parser.add_argument('--lint', action='store_true', help='リントチェック実行')
    parser.add_argument('--security', action='store_true', help='セキュリティチェック実行')
    parser.add_argument('--performance', action='store_true', help='パフォーマンステスト実行')
    parser.add_argument('--all-checks', action='store_true', help='全チェック実行')
    
    args = parser.parse_args()
    
    print("🏥 フェイスシート管理システム - テスト実行")
    print("=" * 60)
    
    success = True
    
    # テスト実行
    if not run_tests(args.type, args.verbose, args.coverage, args.html):
        success = False
    
    # 追加チェック
    if args.lint or args.all_checks:
        if not lint_check():
            success = False
    
    if args.security or args.all_checks:
        if not security_check():
            success = False
    
    if args.performance or args.all_checks:
        if not performance_test():
            success = False
    
    # 結果サマリー
    print("\n" + "=" * 60)
    if success:
        print("🎉 全てのテストが正常に完了しました！")
        
        if args.coverage:
            print("📊 カバレッジレポートが生成されました")
        if args.html:
            print("📄 HTMLレポートが生成されました")
        
        print("\n✅ システムは本番環境にデプロイ可能です")
        return 0
    else:
        print("❌ テストで問題が発見されました")
        print("⚠️ 問題を修正してから再実行してください")
        return 1

if __name__ == '__main__':
    sys.exit(main())