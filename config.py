"""
設定ファイル - フォルダパスや出力形式などの設定を管理
"""
import os

# プロジェクトのルートディレクトリ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 入力フォルダ（CSVファイルが格納されているフォルダ）
INPUT_FOLDER = os.path.join(BASE_DIR, 'csv_data')

# 出力フォルダ（集計結果の保存先）
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output')

# アップロードフォルダ（WEBからのアップロードファイル一時保存）
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')

# 出力形式（'excel' または 'csv'）
OUTPUT_FORMAT = 'excel'

# CSVファイルのエンコーディング
CSV_ENCODING = 'utf-8'  # または 'shift_jis', 'cp932' など

# 集計対象の列名（必要に応じて変更）
TARGET_COLUMNS = ['日付', '担当者', '金額', '商品名', '数量']

# 集計キー（グルーピングする列）
GROUP_BY_COLUMNS = ['担当者', '日付']

# 集計する列と集計方法
AGGREGATION_CONFIG = {
    '金額': 'sum',  # 合計
    '数量': 'sum'   # 合計
}

# 出力ファイル名のプレフィックス
OUTPUT_FILE_PREFIX = '集計結果'

# アップロード可能なファイルサイズ（MB）
MAX_FILE_SIZE_MB = 16

# アップロード可能なファイル拡張子
ALLOWED_EXTENSIONS = {'csv'}

# Flaskの設定
SECRET_KEY = 'your-secret-key-change-this-in-production'
