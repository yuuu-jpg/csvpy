// CSV自動集計ツール - クライアントサイドJavaScript

let selectedFiles = [];
let currentOutputFile = null;

// DOM要素の取得
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const selectedFilesDiv = document.getElementById('selectedFiles');
const fileList = document.getElementById('fileList');
const clearFilesBtn = document.getElementById('clearFiles');
const processBtn = document.getElementById('processBtn');
const processingSection = document.getElementById('processingSection');
const resultSection = document.getElementById('resultSection');
const errorSection = document.getElementById('errorSection');
const resultSummary = document.getElementById('resultSummary');
const errorMessage = document.getElementById('errorMessage');
const downloadBtn = document.getElementById('downloadBtn');
const newProcessBtn = document.getElementById('newProcessBtn');
const retryBtn = document.getElementById('retryBtn');
const refreshFilesBtn = document.getElementById('refreshFiles');
const filesList = document.getElementById('filesList');

// 初期化
document.addEventListener('DOMContentLoaded', () => {
    loadFilesList();
});

// ファイル選択（クリック）
fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
});

// ドラッグ&ドロップ
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    handleFiles(e.dataTransfer.files);
});

// ファイル処理
function handleFiles(files) {
    selectedFiles = Array.from(files).filter(file => 
        file.name.endsWith('.csv') || file.name.endsWith('.CSV')
    );
    
    if (selectedFiles.length === 0) {
        alert('CSVファイルを選択してください。');
        return;
    }
    
    displaySelectedFiles();
}

// 選択されたファイルを表示
function displaySelectedFiles() {
    fileList.innerHTML = '';
    
    selectedFiles.forEach((file, index) => {
        const li = document.createElement('li');
        const fileName = document.createElement('span');
        fileName.textContent = file.name;
        
        const fileSize = document.createElement('span');
        fileSize.textContent = formatFileSize(file.size);
        fileSize.style.color = '#999';
        fileSize.style.fontSize = '0.9em';
        
        li.appendChild(fileName);
        li.appendChild(fileSize);
        fileList.appendChild(li);
    });
    
    selectedFilesDiv.style.display = 'block';
    processBtn.style.display = 'block';
}

// ファイルサイズのフォーマット
function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
}

// クリアボタン
clearFilesBtn.addEventListener('click', () => {
    selectedFiles = [];
    fileInput.value = '';
    selectedFilesDiv.style.display = 'none';
    processBtn.style.display = 'none';
});

// 集計処理開始
processBtn.addEventListener('click', () => {
    if (selectedFiles.length === 0) {
        alert('ファイルが選択されていません。');
        return;
    }
    
    // 出力形式の取得
    const format = document.querySelector('input[name="format"]:checked').value;
    
    // FormDataの作成
    const formData = new FormData();
    selectedFiles.forEach(file => {
        formData.append('files[]', file);
    });
    formData.append('format', format);
    
    // UIの更新
    selectedFilesDiv.style.display = 'none';
    processBtn.style.display = 'none';
    processingSection.style.display = 'block';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';
    
    // サーバーへ送信
    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        processingSection.style.display = 'none';
        
        if (data.success) {
            // 成功時
            displayResult(data.summary);
            loadFilesList();
        } else {
            // エラー時
            displayError(data.error);
        }
    })
    .catch(error => {
        processingSection.style.display = 'none';
        displayError('通信エラーが発生しました: ' + error.message);
    });
});

// 結果表示
function displayResult(summary) {
    currentOutputFile = summary.output_file;
    
    let summaryHTML = '<h4>📊 集計結果サマリー</h4>';
    summaryHTML += `<p><strong>処理ファイル数:</strong> ${summary.total_files} 件</p>`;
    
    if (summary.total_rows) {
        summaryHTML += `<p><strong>総データ行数:</strong> ${summary.total_rows.toLocaleString()} 行</p>`;
    }
    
    if (summary.columns) {
        summaryHTML += `<p><strong>データ列:</strong> ${summary.columns.join(', ')}</p>`;
    }
    
    if (summary.aggregations && Object.keys(summary.aggregations).length > 0) {
        summaryHTML += '<p><strong>生成された集計:</strong></p><ul>';
        for (const [key, value] of Object.entries(summary.aggregations)) {
            summaryHTML += `<li>${key} (${value.rows}行)</li>`;
        }
        summaryHTML += '</ul>';
    }
    
    summaryHTML += `<p><strong>出力形式:</strong> ${summary.format === 'excel' ? 'Excel (.xlsx)' : 'CSV'}</p>`;
    summaryHTML += `<p><strong>出力ファイル:</strong> ${summary.output_file}</p>`;
    
    resultSummary.innerHTML = summaryHTML;
    resultSection.style.display = 'block';
}

// エラー表示
function displayError(message) {
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
}

// ダウンロードボタン
downloadBtn.addEventListener('click', () => {
    if (currentOutputFile) {
        window.location.href = `/download/${currentOutputFile}`;
    }
});

// 新規処理ボタン
newProcessBtn.addEventListener('click', () => {
    resetUI();
});

// 再試行ボタン
retryBtn.addEventListener('click', () => {
    resetUI();
});

// UI初期化
function resetUI() {
    selectedFiles = [];
    currentOutputFile = null;
    fileInput.value = '';
    selectedFilesDiv.style.display = 'none';
    processBtn.style.display = 'none';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';
    uploadArea.style.display = 'block';
}

// ファイル一覧の読み込み
function loadFilesList() {
    fetch('/files')
        .then(response => response.json())
        .then(data => {
            displayFilesList(data.files);
        })
        .catch(error => {
            filesList.innerHTML = '<p class="error">ファイル一覧の読み込みに失敗しました。</p>';
        });
}

// ファイル一覧の表示
function displayFilesList(files) {
    if (files.length === 0) {
        filesList.innerHTML = '<p class="loading">出力ファイルはまだありません。</p>';
        return;
    }
    
    filesList.innerHTML = '';
    
    files.forEach(file => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        
        const fileInfo = document.createElement('div');
        fileInfo.className = 'file-info-item';
        
        const fileName = document.createElement('div');
        fileName.className = 'file-name';
        fileName.textContent = file.name;
        
        const fileMeta = document.createElement('div');
        fileMeta.className = 'file-meta';
        fileMeta.textContent = `${formatFileSize(file.size)} | ${file.modified}`;
        
        fileInfo.appendChild(fileName);
        fileInfo.appendChild(fileMeta);
        
        const fileActions = document.createElement('div');
        fileActions.className = 'file-actions';
        
        const downloadBtn = document.createElement('button');
        downloadBtn.className = 'download-file-btn';
        downloadBtn.textContent = 'ダウンロード';
        downloadBtn.onclick = () => {
            window.location.href = `/download/${file.name}`;
        };
        
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'delete-file-btn';
        deleteBtn.textContent = '削除';
        deleteBtn.onclick = () => {
            if (confirm(`${file.name} を削除しますか？`)) {
                deleteFile(file.name);
            }
        };
        
        fileActions.appendChild(downloadBtn);
        fileActions.appendChild(deleteBtn);
        
        fileItem.appendChild(fileInfo);
        fileItem.appendChild(fileActions);
        
        filesList.appendChild(fileItem);
    });
}

// ファイル削除
function deleteFile(filename) {
    fetch(`/delete/${filename}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadFilesList();
        } else {
            alert('削除に失敗しました: ' + data.error);
        }
    })
    .catch(error => {
        alert('削除中にエラーが発生しました: ' + error.message);
    });
}

// 更新ボタン
refreshFilesBtn.addEventListener('click', () => {
    loadFilesList();
});
