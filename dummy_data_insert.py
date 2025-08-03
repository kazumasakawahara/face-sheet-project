#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
北九州市ゆかりのダミーデータ投入スクリプト
フェイスシート管理システム用テストデータ
"""

import os
import sys
import uuid
from datetime import datetime, date, timedelta
import random

# Flaskアプリのパスを追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import FaceSheet, MedicalCare, CommunicationTool, Handbook

# 北九州市ゆかりのダミーデータ
KITAKYUSHU_DUMMY_DATA = [
    {
        "name": "小倉 太郎",
        "furigana": "こくら たろう",
        "age": 25,
        "gender": "男性",
        "address": "北九州市小倉北区城内1-1-1",
        "phone": "093-582-2001",
        "guardian": "小倉 花子（母親）",
        "disability_grade": "区分3",
        "disability_type": "知的障害",
        "iq_level": "軽度",
        "medical_diagnosis": "軽度知的障害、自閉スペクトラム症",
        "case_manager": "小倉北区保健福祉課 田中",
        "district": "小倉北区",
        "handbook_info": {
            "types": ["療育手帳"],
            "intellectual_grade": "B1",
            "authority": "小倉北区保健福祉課"
        }
    },
    {
        "name": "門司 美咲",
        "furigana": "もじ みさき",
        "age": 30,
        "gender": "女性", 
        "address": "北九州市門司区港町5-18",
        "phone": "093-321-1234",
        "guardian": "門司 健一（配偶者）",
        "disability_grade": "区分4",
        "disability_type": "身体障害",
        "medical_diagnosis": "脳性麻痺、知的障害",
        "case_manager": "門司区保健福祉課 佐藤",
        "district": "門司区",
        "handbook_info": {
            "types": ["身体障害者手帳", "療育手帳"],
            "physical_grade": "2級",
            "intellectual_grade": "A2",
            "authority": "門司区保健福祉課"
        }
    },
    {
        "name": "八幡 健志",
        "furigana": "やはた けんし",
        "age": 22,
        "gender": "男性",
        "address": "北九州市八幡東区大蔵2-1-1",
        "phone": "093-671-2345",
        "guardian": "八幡 良子（母親）",
        "disability_grade": "区分2",
        "disability_type": "発達障害",
        "iq_level": "境界域",
        "medical_diagnosis": "注意欠陥多動性障害（ADHD）、学習障害",
        "case_manager": "八幡東区保健福祉課 山田",
        "district": "八幡東区",
        "handbook_info": {
            "types": ["精神障害者保健福祉手帳"],
            "mental_grade": "3級",
            "authority": "精神保健福祉センター"
        }
    },
    {
        "name": "若松 桜子",
        "furigana": "わかまつ さくらこ",
        "age": 28,
        "gender": "女性",
        "address": "北九州市若松区古前1-3-15",
        "phone": "093-761-3456",
        "guardian": "若松 正雄（父親）",
        "disability_grade": "区分5",
        "disability_type": "重複障害",
        "medical_diagnosis": "重度知的障害、てんかん",
        "medications": "バルプロ酸ナトリウム、レベチラセタム",
        "case_manager": "若松区保健福祉課 鈴木",
        "district": "若松区",
        "handbook_info": {
            "types": ["療育手帳"],
            "intellectual_grade": "A1",
            "authority": "若松区保健福祉課"
        }
    },
    {
        "name": "戸畑 翔太",
        "furigana": "とばた しょうた",
        "age": 35,
        "gender": "男性",
        "address": "北九州市戸畑区新川町1-5-7",
        "phone": "093-871-4567",
        "guardian": "戸畑 由美（妻）",
        "disability_grade": "区分3",
        "disability_type": "精神障害",
        "medical_diagnosis": "統合失調症",
        "medications": "リスペリドン、ハロペリドール",
        "case_manager": "戸畑区保健福祉課 高橋",
        "district": "戸畑区",
        "handbook_info": {
            "types": ["精神障害者保健福祉手帳"],
            "mental_grade": "2級",
            "authority": "精神保健福祉センター"
        }
    },
    {
        "name": "小倉南 愛美",
        "furigana": "こくらみなみ あいみ",
        "age": 24,
        "gender": "女性",
        "address": "北九州市小倉南区下曽根3-10-20",
        "phone": "093-471-5678",
        "guardian": "小倉南 信夫（父親）",
        "disability_grade": "区分1",
        "disability_type": "知的障害",
        "iq_level": "軽度",
        "medical_diagnosis": "軽度知的障害",
        "case_manager": "小倉南区保健福祉課 伊藤",
        "district": "小倉南区",
        "handbook_info": {
            "types": ["療育手帳"],
            "intellectual_grade": "B2",
            "authority": "小倉南区保健福祉課"
        }
    },
    {
        "name": "八幡西 大輔",
        "furigana": "やはたにし だいすけ",
        "age": 27,
        "gender": "男性",
        "address": "北九州市八幡西区黒崎3-15-8",
        "phone": "093-631-6789",
        "guardian": "八幡西 恵子（母親）",
        "disability_grade": "区分4",
        "disability_type": "身体障害",
        "medical_diagnosis": "筋ジストロフィー",
        "case_manager": "八幡西区保健福祉課 渡辺",
        "district": "八幡西区",
        "handbook_info": {
            "types": ["身体障害者手帳"],
            "physical_grade": "1級",
            "authority": "八幡西区保健福祉課"
        }
    },
    {
        "name": "関門 優子",
        "furigana": "かんもん ゆうこ",
        "age": 32,
        "gender": "女性",
        "address": "北九州市門司区西海岸1-2-10",
        "phone": "093-331-7890",
        "guardian": "関門 隆司（夫）",
        "disability_grade": "区分6",
        "disability_type": "重複障害",
        "medical_diagnosis": "重度脳性麻痺、重度知的障害",
        "medications": "バクロフェン、ジアゼパム",
        "case_manager": "門司区保健福祉課 中村",
        "district": "門司区",
        "handbook_info": {
            "types": ["身体障害者手帳", "療育手帳"],
            "physical_grade": "1級",
            "intellectual_grade": "A1",
            "authority": "門司区保健福祉課"
        }
    },
    {
        "name": "響灘 竜也",
        "furigana": "ひびきなだ たつや",
        "age": 26,
        "gender": "男性",
        "address": "北九州市若松区響町2-7-5",
        "phone": "093-751-8901",
        "guardian": "響灘 千代子（母親）",
        "disability_grade": "区分2",
        "disability_type": "発達障害",
        "medical_diagnosis": "自閉スペクトラム症",
        "case_manager": "若松区保健福祉課 松本",
        "district": "若松区",
        "handbook_info": {
            "types": ["精神障害者保健福祉手帳"],
            "mental_grade": "3級",
            "authority": "精神保健福祉センター"
        }
    },
    {
        "name": "平尾台 陸斗",
        "furigana": "ひらおだい りくと",
        "age": 23,
        "gender": "男性",
        "address": "北九州市小倉南区平尾台1-1-20",
        "phone": "093-451-9012",
        "guardian": "平尾台 和美（母親）",
        "disability_grade": "区分3",
        "disability_type": "知的障害",
        "iq_level": "中度",
        "medical_diagnosis": "中度知的障害、てんかん",
        "medications": "カルバマゼピン",
        "case_manager": "小倉南区保健福祉課 岡田",
        "district": "小倉南区",
        "handbook_info": {
            "types": ["療育手帳"],
            "intellectual_grade": "A2",
            "authority": "小倉南区保健福祉課"
        }
    }
]

# ADL選択肢
ADL_OPTIONS = {
    'mobility': ['自立', '一部介助', '全介助', '車椅子使用'],
    'eating': ['自立', '見守り', '一部介助', '全介助'],
    'toilet': ['自立', '見守り', '一部介助', 'おむつ使用'],
    'bathing': ['自立', '見守り', '一部介助', '全介助'],
    'dressing': ['自立', '見守り', '一部介助', '全介助'],
    'grooming': ['自立', '見守り', '一部介助', '全介助']
}

# コミュニケーション選択肢
COMMUNICATION_OPTIONS = {
    'understanding': ['良好', '簡単な指示理解可', '視覚的手がかり必要', '困難'],
    'expression': ['明瞭な発語', '単語レベル', '身振り中心', '発語なし'],
    'tools': ['音声言語', '身振り・サイン', '絵カード', '文字・筆談', 'コミュニケーション機器']
}

# 医療的ケア選択肢
MEDICAL_CARE_OPTIONS = ['経管栄養', '痰吸引', '酸素吸入', 'てんかん発作対応', 'インスリン注射']

def generate_birthdate(age):
    """年齢から生年月日を生成"""
    today = date.today()
    birth_year = today.year - age
    birth_month = random.randint(1, 12)
    birth_day = random.randint(1, 28)  # 月末を避ける
    return date(birth_year, birth_month, birth_day)

def insert_dummy_data():
    """ダミーデータの投入"""
    print("🚀 北九州市ゆかりのダミーデータを投入開始...")
    
    with app.app_context():
        # 既存データの削除（テスト用）
        print("📋 既存のテストデータをクリア...")
        Handbook.query.delete()
        CommunicationTool.query.delete()
        MedicalCare.query.delete()
        FaceSheet.query.delete()
        db.session.commit()
        
        success_count = 0
        
        for i, data in enumerate(KITAKYUSHU_DUMMY_DATA, 1):
            try:
                print(f"📝 {i}/10: {data['name']}さんのデータを作成中...")
                
                # フェイスシート基本データ作成
                facesheet = FaceSheet()
                facesheet.user_id = str(uuid.uuid4())
                facesheet.name = data['name']
                facesheet.furigana = data['furigana']
                facesheet.age = data['age']
                facesheet.birthdate = generate_birthdate(data['age'])
                facesheet.gender = data['gender']
                facesheet.address = data['address']
                facesheet.phone = data['phone']
                facesheet.guardian = data['guardian']
                facesheet.disability_grade = data['disability_grade']
                facesheet.disability_type = data['disability_type']
                facesheet.iq_level = data.get('iq_level')
                facesheet.medical_diagnosis = data['medical_diagnosis']
                facesheet.medications = data.get('medications')
                facesheet.case_manager = data['case_manager']
                
                # ADLのランダム設定
                facesheet.mobility = random.choice(ADL_OPTIONS['mobility'])
                facesheet.eating = random.choice(ADL_OPTIONS['eating'])
                facesheet.toilet = random.choice(ADL_OPTIONS['toilet'])
                facesheet.bathing = random.choice(ADL_OPTIONS['bathing'])
                facesheet.dressing = random.choice(ADL_OPTIONS['dressing'])
                facesheet.grooming = random.choice(ADL_OPTIONS['grooming'])
                
                # コミュニケーション
                facesheet.verbal_understanding = random.choice(COMMUNICATION_OPTIONS['understanding'])
                facesheet.verbal_expression = random.choice(COMMUNICATION_OPTIONS['expression'])
                
                # 日付設定
                facesheet.created_date = date.today() - timedelta(days=random.randint(30, 365))
                facesheet.updated_date = date.today()
                facesheet.next_review = date.today() + timedelta(days=random.randint(90, 365))
                facesheet.created_by = f"{data['district']}保健福祉課"
                facesheet.updated_by = data['case_manager']
                
                # 行動特性（サンプル）
                facesheet.positive_behaviors = "笑顔が多い、挨拶ができる、集中力がある"
                facesheet.challenging_behaviors = "大きな音が苦手、人混みで不安になる"
                facesheet.behavior_triggers = "環境の変化、予定の変更"
                facesheet.effective_strategies = "視覚的支援、事前の説明、落ち着いた環境"
                
                # 支援計画
                facesheet.short_term_goals = "日常生活スキルの向上"
                facesheet.long_term_goals = "社会参加と自立支援"
                facesheet.support_methods = "個別支援計画に基づく包括的支援"
                facesheet.priority_level = random.choice(['高', '中', '低'])
                
                db.session.add(facesheet)
                db.session.flush()  # IDを取得するため
                
                # 手帳情報の追加
                handbook_info = data['handbook_info']
                for handbook_type in handbook_info['types']:
                    handbook = Handbook()
                    handbook.facesheet_id = facesheet.id
                    handbook.handbook_type = handbook_type
                    handbook.authority = handbook_info['authority']
                    handbook.issue_date = facesheet.created_date
                    handbook.expiry_date = facesheet.created_date + timedelta(days=730)  # 2年後
                    
                    if handbook_type == '身体障害者手帳':
                        handbook.grade = handbook_info.get('physical_grade')
                        handbook.handbook_number = f"身体-{random.randint(100000, 999999)}"
                    elif handbook_type == '療育手帳':
                        handbook.judgment = handbook_info.get('intellectual_grade')
                        handbook.handbook_number = f"療育-{random.randint(100000, 999999)}"
                        handbook.next_assessment = facesheet.created_date + timedelta(days=365)
                    elif handbook_type == '精神障害者保健福祉手帳':
                        handbook.grade = handbook_info.get('mental_grade')
                        handbook.handbook_number = f"精神-{random.randint(100000, 999999)}"
                    
                    db.session.add(handbook)
                
                # コミュニケーション手段の追加
                comm_tools = random.sample(COMMUNICATION_OPTIONS['tools'], 
                                         random.randint(1, 3))
                for tool in comm_tools:
                    comm_tool = CommunicationTool()
                    comm_tool.facesheet_id = facesheet.id
                    comm_tool.tool_type = tool
                    db.session.add(comm_tool)
                
                # 医療的ケアの追加（重度の場合）
                if facesheet.disability_grade in ['区分4', '区分5', '区分6']:
                    medical_cares = random.sample(MEDICAL_CARE_OPTIONS, 
                                                random.randint(1, 2))
                    for care in medical_cares:
                        medical_care = MedicalCare()
                        medical_care.facesheet_id = facesheet.id
                        medical_care.care_type = care
                        db.session.add(medical_care)
                
                db.session.commit()
                success_count += 1
                print(f"✅ {data['name']}さんのデータ作成完了")
                
            except Exception as e:
                print(f"❌ {data['name']}さんのデータ作成でエラー: {e}")
                db.session.rollback()
                continue
        
        print(f"\n🎉 ダミーデータ投入完了！")
        print(f"✅ 成功: {success_count}件")
        print(f"❌ 失敗: {len(KITAKYUSHU_DUMMY_DATA) - success_count}件")

if __name__ == '__main__':
    insert_dummy_data()