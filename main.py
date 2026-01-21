"""
CSV自動集計ツール - WEBアプリケーション版
Flask を使用したブラウザベースのインターフェース
"""
import os
import shutil
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
import config
import utils

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE_MB * 1024 * 1024

# アップロードフォルダが存在しない場合は作成
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.OUTPUT_FOLDER, exist_ok=True)


@app.route('/')
def index():
    """
    メインページの表示
    """
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_files():
    """
    CSVファイルのアップロードと処理
    """
    try:
        # アップロードされたファイルを取得
        if 'files[]' not in request.files:
            return jsonify({'error': 'ファイルが選択されていません。'}), 400
        
        files = request.files.getlist('files[]')
        
        if not files or files[0].filename == '':
            return jsonify({'error': 'ファイルが選択されていません。'}), 400
        
        # 出力形式の取得
        output_format = request.form.get('format', 'excel')
        
        # 一時アップロードフォルダを作成（タイムスタンプ付き）
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_folder = os.path.join(config.UPLOAD_FOLDER, f'temp_{timestamp}')
        os.makedirs(temp_folder, exist_ok=True)
        
        uploaded_files = []
        
        # ファイルを保存
        for file in files:
            if file and utils.allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_path = os.path.join(temp_folder, filename)
                file.save(file_path)
                uploaded_files.append(filename)
            else:
                # 一時フォルダを削除
                shutil.rmtree(temp_folder, ignore_errors=True)
                return jsonify({'error': f'ファイル形式が不正です: {file.filename}'}), 400
        
        if not uploaded_files:
            return jsonify({'error': 'アップロード可能なファイルがありません。'}), 400
        
        # CSVファイルの処理
        results, output_file = utils.process_csv_files(
            input_folder=temp_folder,
            output_folder=config.OUTPUT_FOLDER,
            output_format=output_format
        )
        
        # 一時フォルダを削除
        shutil.rmtree(temp_folder, ignore_errors=True)
        
        # 結果の概要を生成
        summary = {
            'uploaded_files': uploaded_files,
            'total_files': len(uploaded_files),
            'output_file': os.path.basename(output_file),
            'output_path': output_file,
            'format': output_format,
            'timestamp': timestamp
        }
        
        # 集計結果の詳細情報
        if '元データ' in results:
            original_df = results['元データ']
            summary['total_rows'] = len(original_df)
            summary['total_columns'] = len(original_df.columns)
            summary['columns'] = original_df.columns.tolist()
        
        # 各集計結果のサマリー
        aggregation_summary = {}
        for key, df in results.items():
            if key != '元データ':
                try:
                    aggregation_summary[key] = {
                        'rows': len(df),
                        'columns': len(df.columns)
                    }
                except:
                    pass
        
        summary['aggregations'] = aggregation_summary
        
        return jsonify({
            'success': True,
            'message': '集計処理が正常に完了しました！',
            'summary': summary
        })
        
    except Exception as e:
        # エラー時は一時フォルダを削除
        if 'temp_folder' in locals():
            shutil.rmtree(temp_folder, ignore_errors=True)
        
        return jsonify({
            'success': False,
            'error': f'処理中にエラーが発生しました: {str(e)}'
        }), 500


@app.route('/download/<filename>')
def download_file(filename):
    """
    集計結果のダウンロード
    """
    try:
        file_path = os.path.join(config.OUTPUT_FOLDER, filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'ファイルが見つかりません。'}), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': f'ダウンロード中にエラーが発生しました: {str(e)}'}), 500


@app.route('/files')
def list_files():
    """
    出力フォルダ内のファイル一覧を取得
    """
    try:
        files = []
        for filename in os.listdir(config.OUTPUT_FOLDER):
            file_path = os.path.join(config.OUTPUT_FOLDER, filename)
            if os.path.isfile(file_path):
                file_info = {
                    'name': filename,
                    'size': os.path.getsize(file_path),
                    'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d %H:%M:%S')
                }
                files.append(file_info)
        
        # 更新日時でソート（新しい順）
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({'files': files})
        
    except Exception as e:
        return jsonify({'error': f'ファイル一覧の取得中にエラーが発生しました: {str(e)}'}), 500


@app.route('/delete/<filename>', methods=['DELETE'])
def delete_file(filename):
    """
    出力ファイルの削除
    """
    try:
        file_path = os.path.join(config.OUTPUT_FOLDER, filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'ファイルが見つかりません。'}), 404
        
        os.remove(file_path)
        
        return jsonify({'success': True, 'message': 'ファイルを削除しました。'})
        
    except Exception as e:
        return jsonify({'error': f'削除中にエラーが発生しました: {str(e)}'}), 500


if __name__ == '__main__':
    print("=" * 70)
    print("CSV自動集計ツール - WEBアプリケーション")
    print("=" * 70)
    print("ブラウザで以下のURLにアクセスしてください:")
    print("  http://localhost:5000")
    print("=" * 70)
    print("\n終了するには Ctrl+C を押してください。\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
