#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF生成システム
フェイスシートのPDF出力機能
"""

import os
import sys
from datetime import datetime, date
from pathlib import Path
import tempfile
import io

# Flaskアプリのパスを追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# PDF生成ライブラリ
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.frames import Frame
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate
from reportlab.lib.units import mm, cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 循環インポートを避けるため、必要時にインポート
from models import db, FaceSheet, MedicalCare, CommunicationTool, Handbook

class PDFGenerator:
    """PDF生成クラス"""
    
    def __init__(self, output_dir="pdf_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # フォント設定（日本語対応）
        self.setup_fonts()
        
        # スタイル設定
        self.setup_styles()
    
    def setup_fonts(self):
        """日本語フォントの設定"""
        try:
            # システムの日本語フォントを探す
            font_paths = [
                "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",  # macOS
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",   # Linux
                "C:/Windows/Fonts/msgothic.ttc",                     # Windows
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"  # Ubuntu
            ]
            
            self.font_name = "HeiseiKakuGo-W5"  # デフォルトフォント
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont("Japanese", font_path))
                        self.font_name = "Japanese"
                        break
                    except:
                        continue
                        
        except Exception as e:
            print(f"フォント設定エラー: {e}")
            self.font_name = "Helvetica"  # フォールバック
    
    def setup_styles(self):
        """スタイルの設定"""
        self.styles = getSampleStyleSheet()
        
        # カスタムスタイル
        self.styles.add(ParagraphStyle(
            name='JapaneseTitle',
            fontName=self.font_name,
            fontSize=16,
            spaceAfter=12,
            alignment=1  # 中央揃え
        ))
        
        self.styles.add(ParagraphStyle(
            name='JapaneseHeading',
            fontName=self.font_name,
            fontSize=12,
            spaceBefore=8,
            spaceAfter=4,
            textColor=colors.black
        ))
        
        self.styles.add(ParagraphStyle(
            name='JapaneseNormal',
            fontName=self.font_name,
            fontSize=9,
            spaceBefore=2,
            spaceAfter=2
        ))
        
        self.styles.add(ParagraphStyle(
            name='JapaneseSmall',
            fontName=self.font_name,
            fontSize=8,
            spaceBefore=1,
            spaceAfter=1
        ))
    
    def create_individual_facesheet_pdf(self, user_id, filename=None):
        """
        個別フェイスシートPDFの作成
        
        Args:
            user_id (str): 利用者ID
            filename (str): 出力ファイル名
            
        Returns:
            str: 作成されたPDFファイルのパス
        """
        from flask import current_app
        
        with current_app.app_context() if current_app else self._get_app_context():
            facesheet = FaceSheet.query.filter_by(user_id=user_id).first()
            if not facesheet:
                raise ValueError(f"利用者ID {user_id} のデータが見つかりません")
            
            if not filename:
                safe_name = "".join(c for c in facesheet.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"facesheet_{safe_name}_{timestamp}.pdf"
            
            pdf_file = self.output_dir / filename
            
            # PDFドキュメントの作成
            doc = SimpleDocTemplate(
                str(pdf_file),
                pagesize=A4,
                rightMargin=20*mm,
                leftMargin=20*mm,
                topMargin=20*mm,
                bottomMargin=20*mm
            )
            
            # コンテンツの構築
            story = []
            story.extend(self._build_facesheet_content(facesheet))
            
            # PDF生成
            doc.build(story)
            
            return str(pdf_file)
    
    def _build_facesheet_content(self, facesheet):
        """フェイスシートコンテンツの構築"""
        story = []
        
        # タイトル
        title = Paragraph("知的障害者支援フェイスシート", self.styles['JapaneseTitle'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # 基本情報セクション
        story.extend(self._build_basic_info_section(facesheet))
        story.append(PageBreak())
        
        # 手帳情報セクション
        story.extend(self._build_handbook_section(facesheet))
        
        # 障害・医療情報セクション
        story.extend(self._build_medical_section(facesheet))
        story.append(PageBreak())
        
        # ADL情報セクション
        story.extend(self._build_adl_section(facesheet))
        
        # コミュニケーション情報セクション
        story.extend(self._build_communication_section(facesheet))
        story.append(PageBreak())
        
        # 行動特性セクション
        story.extend(self._build_behavior_section(facesheet))
        
        # 支援計画セクション
        story.extend(self._build_support_section(facesheet))
        story.append(PageBreak())
        
        # 緊急時対応セクション
        story.extend(self._build_emergency_section(facesheet))
        
        return story
    
    def _build_basic_info_section(self, facesheet):
        """基本情報セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("1. 基本情報", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # 基本情報テーブル
        data = [
            ["利用者ID", facesheet.user_id or ""],
            ["氏名", facesheet.name or ""],
            ["ふりがな", facesheet.furigana or ""],
            ["生年月日", facesheet.birthdate.strftime('%Y年%m月%d日') if facesheet.birthdate else ""],
            ["年齢", f"{facesheet.age}歳" if facesheet.age else ""],
            ["性別", facesheet.gender or ""],
            ["住所", facesheet.address or ""],
            ["電話番号", facesheet.phone or ""],
            ["保護者・家族", facesheet.guardian or ""],
            ["障害支援区分", facesheet.disability_grade or ""],
            ["担当者", facesheet.case_manager or ""],
        ]
        
        table = Table(data, colWidths=[4*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 12))
        
        return story
    
    def _build_handbook_section(self, facesheet):
        """手帳情報セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("2. 障害者手帳情報", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        if facesheet.handbooks:
            for handbook in facesheet.handbooks:
                # 手帳種別ごとのタイトル
                sub_heading = Paragraph(f"【{handbook.handbook_type}】", self.styles['JapaneseNormal'])
                story.append(sub_heading)
                
                # 手帳詳細情報
                handbook_data = [
                    ["手帳番号", handbook.handbook_number or ""],
                    ["交付機関", handbook.authority or ""],
                    ["交付日", handbook.issue_date.strftime('%Y年%m月%d日') if handbook.issue_date else ""],
                    ["有効期限", handbook.expiry_date.strftime('%Y年%m月%d日') if handbook.expiry_date else ""],
                ]
                
                if handbook.handbook_type == '身体障害者手帳':
                    handbook_data.extend([
                        ["等級", handbook.grade or ""],
                        ["障害名・部位", handbook.disability_details or ""]
                    ])
                elif handbook.handbook_type == '療育手帳':
                    handbook_data.extend([
                        ["判定", handbook.judgment or ""],
                        ["次回判定日", handbook.next_assessment.strftime('%Y年%m月%d日') if handbook.next_assessment else ""]
                    ])
                elif handbook.handbook_type == '精神障害者保健福祉手帳':
                    handbook_data.extend([
                        ["等級", handbook.grade or ""],
                        ["診断名", handbook.disability_details or ""]
                    ])
                
                handbook_table = Table(handbook_data, colWidths=[3*cm, 13*cm])
                handbook_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, -1), self.font_name),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ]))
                
                story.append(handbook_table)
                story.append(Spacer(1, 8))
        else:
            no_handbook = Paragraph("手帳情報なし", self.styles['JapaneseNormal'])
            story.append(no_handbook)
        
        story.append(Spacer(1, 12))
        return story
    
    def _build_medical_section(self, facesheet):
        """障害・医療情報セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("3. 障害・医療情報", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # 医療情報テーブル
        medical_care_list = [mc.care_type for mc in facesheet.medical_care] if facesheet.medical_care else ["なし"]
        
        data = [
            ["障害種別", facesheet.disability_type or ""],
            ["IQ・知能レベル", facesheet.iq_level or ""],
            ["医学的診断名", facesheet.medical_diagnosis or ""],
            ["服薬情報", facesheet.medications or ""],
            ["医療的ケア", "、".join(medical_care_list)],
        ]
        
        table = Table(data, colWidths=[4*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 12))
        
        return story
    
    def _build_adl_section(self, facesheet):
        """ADL情報セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("4. ADL（日常生活動作）", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # ADLテーブル
        data = [
            ["移動", facesheet.mobility or ""],
            ["食事", facesheet.eating or ""],
            ["排泄", facesheet.toilet or ""],
            ["入浴", facesheet.bathing or ""],
            ["更衣", facesheet.dressing or ""],
            ["整容", facesheet.grooming or ""],
        ]
        
        table = Table(data, colWidths=[3*cm, 6*cm, 3*cm, 6*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('BACKGROUND', (2, 0), (2, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        
        # ADL備考
        if facesheet.adl_notes:
            story.append(Spacer(1, 6))
            notes_para = Paragraph(f"備考: {facesheet.adl_notes}", self.styles['JapaneseSmall'])
            story.append(notes_para)
        
        story.append(Spacer(1, 12))
        return story
    
    def _build_communication_section(self, facesheet):
        """コミュニケーション情報セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("5. コミュニケーション", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # コミュニケーション手段
        comm_tools = [ct.tool_type for ct in facesheet.communication_tools] if facesheet.communication_tools else ["なし"]
        
        data = [
            ["言語理解", facesheet.verbal_understanding or ""],
            ["言語表出", facesheet.verbal_expression or ""],
            ["コミュニケーション手段", "、".join(comm_tools)],
        ]
        
        table = Table(data, colWidths=[4*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        
        # コミュニケーション備考
        if facesheet.communication_notes:
            story.append(Spacer(1, 6))
            notes_para = Paragraph(f"備考: {facesheet.communication_notes}", self.styles['JapaneseSmall'])
            story.append(notes_para)
        
        story.append(Spacer(1, 12))
        return story
    
    def _build_behavior_section(self, facesheet):
        """行動特性セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("6. 行動特性", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # 行動特性テーブル
        data = [
            ["良い行動・強み", facesheet.positive_behaviors or ""],
            ["課題となる行動", facesheet.challenging_behaviors or ""],
            ["行動のきっかけ", facesheet.behavior_triggers or ""],
            ["効果的な支援方法", facesheet.effective_strategies or ""],
            ["趣味・余暇活動", facesheet.hobbies or ""],
            ["社会性", facesheet.social_skills or ""],
            ["作業活動", facesheet.work_activities or ""],
        ]
        
        table = Table(data, colWidths=[4*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 12))
        return story
    
    def _build_support_section(self, facesheet):
        """支援計画セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("7. 支援計画", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # 支援計画テーブル
        data = [
            ["短期目標", facesheet.short_term_goals or ""],
            ["長期目標", facesheet.long_term_goals or ""],
            ["支援方法", facesheet.support_methods or ""],
            ["優先度", facesheet.priority_level or ""],
            ["次回見直し予定日", facesheet.next_review.strftime('%Y年%m月%d日') if facesheet.next_review else ""],
        ]
        
        table = Table(data, colWidths=[4*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 12))
        return story
    
    def _build_emergency_section(self, facesheet):
        """緊急時対応セクションの構築"""
        story = []
        
        # セクションタイトル
        heading = Paragraph("8. 緊急時対応", self.styles['JapaneseHeading'])
        story.append(heading)
        story.append(Spacer(1, 6))
        
        # 緊急時対応テーブル
        data = [
            ["緊急連絡先1", facesheet.emergency_contact1 or ""],
            ["緊急連絡先2", facesheet.emergency_contact2 or ""],
            ["かかりつけ病院", facesheet.hospital or ""],
            ["保険証番号", facesheet.insurance_number or ""],
            ["緊急時対応手順", facesheet.emergency_procedures or ""],
            ["リスク要因", facesheet.risk_factors or ""],
        ]
        
        table = Table(data, colWidths=[4*cm, 12*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightyellow),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(table)
        
        # 追加備考
        if facesheet.additional_notes:
            story.append(Spacer(1, 12))
            notes_heading = Paragraph("9. 追加備考", self.styles['JapaneseHeading'])
            story.append(notes_heading)
            story.append(Spacer(1, 6))
            notes_para = Paragraph(facesheet.additional_notes, self.styles['JapaneseNormal'])
            story.append(notes_para)
        
        # フッター情報
        story.append(Spacer(1, 20))
        footer_data = [
            ["作成日", facesheet.created_date.strftime('%Y年%m月%d日') if facesheet.created_date else ""],
            ["作成者", facesheet.created_by or ""],
            ["更新日", facesheet.updated_date.strftime('%Y年%m月%d日') if facesheet.updated_date else ""],
            ["更新者", facesheet.updated_by or ""],
            ["PDF作成日時", datetime.now().strftime('%Y年%m月%d日 %H:%M')],
        ]
        
        footer_table = Table(footer_data, colWidths=[4*cm, 12*cm])
        footer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(footer_table)
        return story
    
    def create_summary_list_pdf(self, search_params=None, filename=None):
        """
        フェイスシート一覧表PDFの作成
        
        Args:
            search_params (dict): 検索条件
            filename (str): 出力ファイル名
            
        Returns:
            str: 作成されたPDFファイルのパス
        """
        from flask import current_app
        
        with current_app.app_context() if current_app else self._get_app_context():
            # データ取得
            query = FaceSheet.query
            
            if search_params:
                # 検索条件の適用（実装は省略、必要に応じて追加）
                pass
            
            facesheets = query.all()
            
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"facesheet_list_{timestamp}.pdf"
            
            pdf_file = self.output_dir / filename
            
            # 横向きで作成
            doc = SimpleDocTemplate(
                str(pdf_file),
                pagesize=landscape(A4),
                rightMargin=15*mm,
                leftMargin=15*mm,
                topMargin=15*mm,
                bottomMargin=15*mm
            )
            
            # コンテンツの構築
            story = []
            
            # タイトル
            title = Paragraph("フェイスシート一覧表", self.styles['JapaneseTitle'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # 作成日時
            date_para = Paragraph(f"作成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}", 
                                self.styles['JapaneseSmall'])
            story.append(date_para)
            story.append(Spacer(1, 8))
            
            # 一覧テーブル
            if facesheets:
                # ヘッダー
                header = ["氏名", "年齢", "性別", "障害区分", "障害種別", "担当者", "更新日"]
                data = [header]
                
                # データ行
                for fs in facesheets:
                    row = [
                        fs.name or "",
                        f"{fs.age}歳" if fs.age else "",
                        fs.gender or "",
                        fs.disability_grade or "",
                        fs.disability_type or "",
                        fs.case_manager or "",
                        fs.updated_date.strftime('%Y/%m/%d') if fs.updated_date else ""
                    ]
                    data.append(row)
                
                # テーブル作成
                table = Table(data, colWidths=[3.5*cm, 1.5*cm, 1.5*cm, 2*cm, 2.5*cm, 3*cm, 2*cm])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, -1), self.font_name),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                
                story.append(table)
                
                # 合計件数
                story.append(Spacer(1, 12))
                total_para = Paragraph(f"合計: {len(facesheets)}件", self.styles['JapaneseNormal'])
                story.append(total_para)
            else:
                no_data_para = Paragraph("データがありません", self.styles['JapaneseNormal'])
                story.append(no_data_para)
            
            # PDF生成
            doc.build(story)
            
            return str(pdf_file)
    
    def _get_app_context(self):
        """Flaskアプリケーションコンテキストの取得"""
        try:
            from app import app
            return app.app_context()
        except ImportError:
            return None


def main():
    """メイン実行関数（テスト用）"""
    from app import app
    
    with app.app_context():
        pdf_gen = PDFGenerator()
        
        print("🖨️ PDF生成システムテスト")
        print("=" * 40)
        
        # 個別フェイスシートPDF作成テスト
        try:
            facesheet = FaceSheet.query.first()
            if facesheet:
                pdf_file = pdf_gen.create_individual_facesheet_pdf(facesheet.user_id)
                print(f"✅ 個別フェイスシートPDF作成: {pdf_file}")
            else:
                print("❌ テスト用データが見つかりません")
        except Exception as e:
            print(f"❌ 個別PDF作成エラー: {e}")
        
        # 一覧表PDF作成テスト
        try:
            list_pdf = pdf_gen.create_summary_list_pdf()
            print(f"✅ 一覧表PDF作成: {list_pdf}")
        except Exception as e:
            print(f"❌ 一覧PDF作成エラー: {e}")


if __name__ == '__main__':
    main()