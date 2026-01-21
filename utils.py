"""
データ処理関数集 - CSVの読み込み、整形、集計処理
"""
import os
import glob
import pandas as pd
from datetime import datetime
import config


def allowed_file(filename):
    """
    ファイル拡張子が許可されているかチェック
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS


def read_csv_files(folder_path):
    """
    指定フォルダ内のすべてのCSVファイルを読み込み、結合する
    
    Args:
        folder_path (str): CSVファイルが格納されているフォルダパス
    
    Returns:
        pandas.DataFrame: 結合されたデータフレーム
    """
    csv_files = glob.glob(os.path.join(folder_path, '*.csv'))
    
    if not csv_files:
        raise FileNotFoundError(f"フォルダ '{folder_path}' にCSVファイルが見つかりません。")
    
    dataframes = []
    
    for file_path in csv_files:
        try:
            # エンコーディングを試行
            try:
                df = pd.read_csv(file_path, encoding=config.CSV_ENCODING)
            except UnicodeDecodeError:
                # Shift-JISを試行
                df = pd.read_csv(file_path, encoding='shift_jis')
            except:
                # CP932を試行
                df = pd.read_csv(file_path, encoding='cp932')
            
            # ファイル名を追加（トレーサビリティのため）
            df['ソースファイル'] = os.path.basename(file_path)
            dataframes.append(df)
            
            print(f"✓ 読み込み成功: {os.path.basename(file_path)} ({len(df)}行)")
            
        except Exception as e:
            print(f"✗ 読み込みエラー: {os.path.basename(file_path)} - {str(e)}")
            continue
    
    if not dataframes:
        raise ValueError("読み込み可能なCSVファイルがありませんでした。")
    
    # すべてのデータフレームを結合
    combined_df = pd.concat(dataframes, ignore_index=True)
    print(f"\n合計 {len(csv_files)} ファイル、{len(combined_df)} 行を読み込みました。")
    
    return combined_df


def clean_data(df):
    """
    データの整形と欠損値処理
    
    Args:
        df (pandas.DataFrame): 元のデータフレーム
    
    Returns:
        pandas.DataFrame: 整形後のデータフレーム
    """
    print("\nデータ整形処理を開始...")
    
    # 欠損値のチェック
    missing_count = df.isnull().sum().sum()
    if missing_count > 0:
        print(f"欠損値を {missing_count} 件検出しました。")
        # 欠損値を含む行を削除
        df = df.dropna()
        print(f"欠損値を含む行を削除しました。残り {len(df)} 行。")
    
    # 重複行の削除
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        print(f"重複行を {duplicate_count} 件検出しました。")
        df = df.drop_duplicates()
        print(f"重複行を削除しました。残り {len(df)} 行。")
    
    # 数値列の型変換（可能な場合）
    for col in df.columns:
        if '金額' in col or '数量' in col or '価格' in col:
            try:
                # カンマを削除して数値に変換
                df[col] = df[col].astype(str).str.replace(',', '').str.replace('¥', '').str.replace('円', '')
                df[col] = pd.to_numeric(df[col], errors='coerce')
            except:
                pass
    
    # 日付列の型変換（可能な場合）
    for col in df.columns:
        if '日付' in col or 'date' in col.lower():
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except:
                pass
    
    print("データ整形処理が完了しました。\n")
    return df


def aggregate_data(df):
    """
    データの集計処理
    
    Args:
        df (pandas.DataFrame): 整形済みデータフレーム
    
    Returns:
        dict: 複数の集計結果を含む辞書
    """
    print("データ集計処理を開始...")
    
    results = {}
    
    # 利用可能な列を確認
    available_columns = df.columns.tolist()
    print(f"利用可能な列: {', '.join(available_columns)}")
    
    # 基本統計量
    numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
    if 'ソースファイル' in numeric_columns:
        numeric_columns.remove('ソースファイル')
    
    if numeric_columns:
        summary_stats = df[numeric_columns].describe()
        results['基本統計量'] = summary_stats
        print(f"✓ 基本統計量を算出しました。")
    
    # 担当者別集計（担当者列が存在する場合）
    staff_cols = [col for col in available_columns if '担当' in col]
    if staff_cols and numeric_columns:
        staff_col = staff_cols[0]
        staff_summary = df.groupby(staff_col)[numeric_columns].sum()
        results['担当者別集計'] = staff_summary
        print(f"✓ {staff_col}別の集計を実施しました。")
    
    # 日付別集計（日付列が存在する場合）
    date_cols = [col for col in available_columns if '日付' in col or 'date' in col.lower()]
    if date_cols and numeric_columns:
        date_col = date_cols[0]
        try:
            # 日付でソート
            df_sorted = df.sort_values(date_col)
            date_summary = df_sorted.groupby(date_col)[numeric_columns].sum()
            results['日付別集計'] = date_summary
            print(f"✓ {date_col}別の集計を実施しました。")
        except:
            pass
    
    # 全体合計
    if numeric_columns:
        total = df[numeric_columns].sum()
        results['全体合計'] = total.to_frame(name='合計')
        print(f"✓ 全体合計を算出しました。")
    
    # 元データも含める（オプション）
    results['元データ'] = df
    
    print(f"集計処理が完了しました。{len(results)}種類の集計結果を生成しました。\n")
    return results


def save_results(results, output_folder, format='excel'):
    """
    集計結果をファイルに保存
    
    Args:
        results (dict): 集計結果の辞書
        output_folder (str): 出力先フォルダ
        format (str): 出力形式（'excel' または 'csv'）
    
    Returns:
        str: 保存されたファイルのパス
    """
    # 出力フォルダが存在しない場合は作成
    os.makedirs(output_folder, exist_ok=True)
    
    # 現在日時をファイル名に含める
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if format == 'excel':
        output_file = os.path.join(output_folder, f'{config.OUTPUT_FILE_PREFIX}_{timestamp}.xlsx')
        
        # Excelファイルに複数シートとして保存
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            for sheet_name, df in results.items():
                # シート名の長さ制限（Excelは31文字まで）
                sheet_name = sheet_name[:31]
                df.to_excel(writer, sheet_name=sheet_name)
        
        print(f"✓ Excel形式で保存しました: {output_file}")
        
    else:  # CSV
        # 各集計結果を個別のCSVファイルとして保存
        output_files = []
        for name, df in results.items():
            safe_name = name.replace('/', '_').replace('\\', '_')
            csv_file = os.path.join(output_folder, f'{config.OUTPUT_FILE_PREFIX}_{safe_name}_{timestamp}.csv')
            df.to_csv(csv_file, encoding=config.CSV_ENCODING, index=True)
            output_files.append(csv_file)
            print(f"✓ CSV形式で保存しました: {csv_file}")
        
        output_file = output_files[0] if output_files else None
    
    return output_file


def process_csv_files(input_folder, output_folder=None, output_format=None):
    """
    メイン処理関数：CSVファイルの読み込みから集計・保存まで一括実行
    
    Args:
        input_folder (str): 入力フォルダパス
        output_folder (str, optional): 出力フォルダパス
        output_format (str, optional): 出力形式
    
    Returns:
        tuple: (集計結果の辞書, 保存されたファイルパス)
    """
    if output_folder is None:
        output_folder = config.OUTPUT_FOLDER
    
    if output_format is None:
        output_format = config.OUTPUT_FORMAT
    
    print("=" * 60)
    print("CSV自動集計ツール - 処理開始")
    print("=" * 60)
    print(f"入力フォルダ: {input_folder}")
    print(f"出力フォルダ: {output_folder}")
    print(f"出力形式: {output_format}")
    print("=" * 60 + "\n")
    
    try:
        # 1. CSVファイルの読み込み
        df = read_csv_files(input_folder)
        
        # 2. データの整形
        df = clean_data(df)
        
        # 3. データの集計
        results = aggregate_data(df)
        
        # 4. 結果の保存
        output_file = save_results(results, output_folder, output_format)
        
        print("=" * 60)
        print("処理が正常に完了しました！")
        print("=" * 60)
        
        return results, output_file
        
    except Exception as e:
        print(f"\n✗ エラーが発生しました: {str(e)}")
        raise
