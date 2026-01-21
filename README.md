# CSV自動集計ツール

**WEBアプリケーション版** - 複数のCSVファイルを一括アップロードして自動集計

![Version](https://img.shields.io/badge/version-1.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## 📋 概要

このツールは、従来手作業で行っていた複数CSVファイルの集計作業をPythonで自動化し、**作業時間を90%削減**（30分→3分）することを目的としたWEBアプリケーションです。

### 主な機能

- ✅ **複数CSVファイルの一括アップロード**：ドラッグ&ドロップまたはファイル選択で簡単アップロード
- ✅ **自動データ整形**：欠損値の検出・除外、重複行の削除、データ型の自動変換
- ✅ **多次元集計**：担当者別、日付別などの自動集計
- ✅ **柔軟な出力形式**：Excel (.xlsx) またはCSV形式で結果をダウンロード
- ✅ **ファイル管理**：過去の集計結果の一覧表示・ダウンロード・削除
- ✅ **モダンなUI**：直感的で使いやすいインターフェース

---

## 🚀 クイックスタート

### 1. 必要な環境

- **Python 3.8以上**
- **OS**: Windows 10以上 / macOS 10.15以上 / Linux (Ubuntu 20.04以上)
- **メモリ**: 4GB以上推奨

### 2. インストール

```bash
# リポジトリのクローン（または解凍）
cd csvpy

# 必要なパッケージのインストール
pip install -r requirements.txt
```

### 3. 実行

```bash
# WEBアプリケーションの起動
python main.py
```

ブラウザで以下のURLにアクセス：
```
http://localhost:5000
```

---

## 📁 プロジェクト構成

```
csvpy/
├── main.py              # Flaskアプリケーション（メイン）
├── config.py            # 設定ファイル
├── utils.py             # データ処理関数集
├── requirements.txt     # 依存パッケージ
├── README.md            # このファイル
│
├── templates/           # HTMLテンプレート
│   └── index.html      # メインUI
│
├── static/             # 静的ファイル
│   ├── css/
│   │   └── style.css   # スタイルシート
│   └── js/
│       └── main.js     # クライアントサイドJS
│
├── csv_data/           # 入力CSVファイル格納フォルダ
├── output/             # 集計結果出力フォルダ
└── uploads/            # アップロード一時保存フォルダ
```

---

## 💡 使い方

### WEBインターフェース

1. **ブラウザでアクセス** - `http://localhost:5000` を開く
2. **CSVファイルをアップロード** - ドラッグ&ドロップまたは「ファイルを選択」ボタン
3. **出力形式を選択** - Excel (.xlsx) またはCSV
4. **「集計処理を開始」をクリック** - 自動で集計が実行されます
5. **結果をダウンロード** - 完了後、結果ファイルをダウンロード

### コマンドライン（オプション）

コマンドラインから直接実行することも可能です：

```python
from utils import process_csv_files

# CSVファイルの処理
results, output_file = process_csv_files(
    input_folder='./csv_data',
    output_folder='./output',
    output_format='excel'
)
```

---

## ⚙️ 設定

[config.py](config.py) で以下の設定を変更できます：

```python
# 入力/出力フォルダ
INPUT_FOLDER = './csv_data'
OUTPUT_FOLDER = './output'

# 出力形式（'excel' または 'csv'）
OUTPUT_FORMAT = 'excel'

# CSVエンコーディング
CSV_ENCODING = 'utf-8'  # または 'shift_jis', 'cp932'

# アップロード制限
MAX_FILE_SIZE_MB = 16

# 集計対象の列（カスタマイズ可能）
TARGET_COLUMNS = ['日付', '担当者', '金額', '商品名', '数量']
GROUP_BY_COLUMNS = ['担当者', '日付']
```

---

## 📊 処理フロー

```
[CSVファイルアップロード]
        ↓
[ファイル検証・保存]
        ↓
[データ読み込み・結合]
        ↓
[データ整形]
 ├─ 欠損値の処理
 ├─ 重複行の削除
 └─ データ型の変換
        ↓
[集計処理]
 ├─ 基本統計量
 ├─ 担当者別集計
 ├─ 日付別集計
 └─ 全体合計
        ↓
[結果出力（Excel/CSV）]
        ↓
[ダウンロード可能]
```

---

## 🎯 期待効果

| 項目 | 従来 | 導入後 | 削減率 |
|------|------|--------|--------|
| 作業時間 | 30分 | 3分 | **90%削減** |
| 転記ミス | 頻発 | ゼロ | **100%削減** |
| 属人化 | 高い | なし | **解消** |

---

## 🔐 セキュリティ

- アップロードされたファイルは一時フォルダに保存され、処理後自動削除されます
- 個人情報を含むCSVを扱う場合は、アクセス権限を適切に設定してください
- 本番環境では `config.py` の `SECRET_KEY` を必ず変更してください

---

## 🐛 トラブルシューティング

### エラー: `ModuleNotFoundError: No module named 'flask'`

```bash
pip install -r requirements.txt
```

### エラー: `UnicodeDecodeError`

[config.py](config.py) の `CSV_ENCODING` を変更してください：

```python
CSV_ENCODING = 'shift_jis'  # または 'cp932'
```

### ポート5000が使用中

[main.py](main.py) の最終行でポート番号を変更：

```python
app.run(debug=True, host='0.0.0.0', port=8000)  # 5000 → 8000
```

---

## 📈 今後の拡張計画

### 短期（3ヶ月以内）
- [ ] 処理結果のログ出力機能
- [ ] エラー詳細メッセージの改善
- [ ] グラフ生成機能（プレビュー）

### 中期（6ヶ月以内）
- [ ] Slack/Teams通知機能
- [ ] スケジュール実行機能
- [ ] 複数部署での共有フォルダ対応

### 長期（1年以内）
- [ ] ダッシュボード機能
- [ ] リアルタイム集計
- [ ] REST API化

---

## 📝 ライセンス

MIT License

---

## 👨‍💻 作成者

CSV自動集計ツール開発チーム

---

## 📞 サポート

質問や問題がある場合は、GitHubのIssuesまでお願いします。

---

**バージョン履歴**

| バージョン | 日付 | 内容 |
|-----------|------|------|
| 1.0 | 2026/01/21 | 初版リリース（WEBアプリケーション版） |

---

**END OF DOCUMENT**
