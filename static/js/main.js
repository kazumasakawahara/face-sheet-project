// グローバル変数
let currentFacesheetId = null;
let searchCache = new Map();
let searchDebounceTimer = null;

// ページ読み込み時の初期化
document.addEventListener('DOMContentLoaded', function() {
    updateDate();
    initializeForm();
    setupEventListeners();
});

// 現在の日付を表示
function updateDate() {
    const now = new Date();
    const options = { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric',
        weekday: 'long'
    };
    document.getElementById('currentDate').textContent = 
        now.toLocaleDateString('ja-JP', options);
}

// フォーム初期化
function initializeForm() {
    // 作成日に今日の日付を設定
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('created_date').value = today;
    
    // 次回見直し予定日を6ヶ月後に設定
    const sixMonthsLater = new Date();
    sixMonthsLater.setMonth(sixMonthsLater.getMonth() + 6);
    document.getElementById('next_review').value = sixMonthsLater.toISOString().split('T')[0];
    
    // 初回アクセス時にUUIDを自動生成
    const userIdField = document.getElementById('user_id');
    if (!userIdField.value) {
        generateNewUUID();
    }
}

// イベントリスナーの設定
function setupEventListeners() {
    // 手帳チェックボックスのイベントリスナー設定
    const handbookCheckboxes = document.querySelectorAll('input[name="handbook_types"]');
    handbookCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', toggleHandbookDetails);
    });
    
    // 生年月日の変更時に年齢を自動計算
    const birthdateInput = document.getElementById('birthdate');
    birthdateInput.addEventListener('change', calculateAge);
    birthdateInput.addEventListener('input', calculateAge);
    
    // 検索機能のイベントリスナー
    const searchInput = document.getElementById('searchInput');
    searchInput.addEventListener('keyup', function(event) {
        if (event.key === 'Enter') {
            performSearch();
        }
    });
    
    // リアルタイム検索（入力から500ms後に実行）
    let searchTimeout;
    searchInput.addEventListener('input', function() {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            if (this.value.length >= 2) {
                performSearch();
            } else if (this.value.length === 0) {
                clearSearch();
            }
        }, 500);
    });
    
    // 医療的ケアの「なし」チェック時の制御
    setupMedicalCareCheckboxes();
    
    // ドロップダウン機関選択の初期化
    initializeAuthorityDropdowns();
}

// 医療的ケアチェックボックスの制御
function setupMedicalCareCheckboxes() {
    const noneCheckbox = document.getElementById('medical_none');
    const otherCheckboxes = document.querySelectorAll('input[name="medical_care"]:not(#medical_none)');
    
    if (noneCheckbox) {
        noneCheckbox.addEventListener('change', function() {
            if (this.checked) {
                otherCheckboxes.forEach(cb => {
                    cb.checked = false;
                });
            }
        });
    }
    
    otherCheckboxes.forEach(cb => {
        cb.addEventListener('change', function() {
            if (this.checked && noneCheckbox) {
                noneCheckbox.checked = false;
            }
        });
    });
}

// UUID生成関数
function generateUUID() {
    // RFC 4122 バージョン4 UUID生成
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0;
        const v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

// 新しいUUIDを生成してフィールドに設定
function generateNewUUID() {
    fetch('/api/generate-uuid', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            const userIdField = document.getElementById('user_id');
            userIdField.value = data.uuid;
            currentFacesheetId = data.uuid;
        } else {
            // フォールバック：クライアントサイドでUUID生成
            const userIdField = document.getElementById('user_id');
            const newUUID = generateUUID();
            userIdField.value = newUUID;
            currentFacesheetId = newUUID;
        }
    })
    .catch(error => {
        console.error('UUID生成エラー:', error);
        // フォールバック：クライアントサイドでUUID生成
        const userIdField = document.getElementById('user_id');
        const newUUID = generateUUID();
        userIdField.value = newUUID;
        currentFacesheetId = newUUID;
    });
}

// 年齢計算
function calculateAge() {
    const birthdateInput = document.getElementById('birthdate');
    const ageInput = document.getElementById('age');
    
    if (!birthdateInput.value) {
        ageInput.value = '';
        return;
    }
    
    const birthdate = new Date(birthdateInput.value);
    const today = new Date();
    
    // 年齢計算
    let age = today.getFullYear() - birthdate.getFullYear();
    const monthDiff = today.getMonth() - birthdate.getMonth();
    
    // 誕生日がまだ来ていない場合は年齢を1減らす
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthdate.getDate())) {
        age--;
    }
    
    // 負の年齢は表示しない（未来の日付が入力された場合）
    if (age < 0) {
        ageInput.value = '';
        highlightErrorField(birthdateInput);
        showMessage('生年月日が未来の日付になっています。正しい日付を入力してください。', 'error');
        return;
    } else {
        clearErrorField(birthdateInput);
    }
    
    ageInput.value = age;
}

// 優先度設定
function setPriority(level, button) {
    // 全ボタンのactiveクラスを削除
    document.querySelectorAll('.priority-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // クリックされたボタンにactiveクラスを追加
    button.classList.add('active');
    
    // 隠し入力フィールドに値を設定
    document.getElementById('priority_level').value = level;
}

// フォームバリデーション
function validateForm() {
    const errors = [];
    
    // 必須項目のチェック
    const requiredFields = [
        { id: 'name', name: '氏名' },
        { id: 'user_id', name: '利用者ID' }
    ];
    
    requiredFields.forEach(field => {
        const element = document.getElementById(field.id);
        if (!element.value.trim()) {
            errors.push(`${field.name}は必須項目です。`);
            highlightErrorField(element, `${field.name}は必須項目です。`);
        } else {
            clearErrorField(element);
        }
    });
    
    // 生年月日の妥当性チェック
    const birthdateElement = document.getElementById('birthdate');
    if (birthdateElement.value) {
        const birthdate = new Date(birthdateElement.value);
        const today = new Date();
        if (birthdate > today) {
            errors.push('生年月日が未来の日付になっています。');
            highlightErrorField(birthdateElement, '生年月日が未来の日付になっています。');
        } else {
            clearErrorField(birthdateElement);
        }
    }
    
    // 電話番号の形式チェック（入力されている場合のみ）
    const phoneElement = document.getElementById('phone');
    if (phoneElement.value.trim()) {
        const phonePattern = /^[\d\-\+\(\)\s]+$/;
        if (!phonePattern.test(phoneElement.value)) {
            errors.push('電話番号の形式が正しくありません。');
            highlightErrorField(phoneElement, '電話番号の形式が正しくありません。');
        } else {
            clearErrorField(phoneElement);
        }
    }
    
    // エラーがある場合は表示
    if (errors.length > 0) {
        showMessage('入力内容に問題があります：\n' + errors.join('\n'), 'error');
        return false;
    }
    
    return true;
}

// エラーフィールドのハイライト
function highlightErrorField(element, message = '') {
    element.style.borderColor = '#e74c3c';
    element.style.boxShadow = '0 0 0 3px rgba(231, 76, 60, 0.1)';
    
    // エラーメッセージの表示
    const errorId = element.getAttribute('aria-describedby');
    if (errorId) {
        const errorElement = document.getElementById(errorId);
        if (errorElement && message) {
            errorElement.textContent = message;
            errorElement.classList.add('active');
        }
    }
}

// エラーフィールドのクリア
function clearErrorField(element) {
    element.style.borderColor = '';
    element.style.boxShadow = '';
    
    // エラーメッセージの非表示
    const errorId = element.getAttribute('aria-describedby');
    if (errorId) {
        const errorElement = document.getElementById(errorId);
        if (errorElement) {
            errorElement.textContent = '';
            errorElement.classList.remove('active');
        }
    }
}

// メッセージ表示機能
function showMessage(message, type = 'info') {
    // 既存のメッセージを削除
    const existingMessage = document.getElementById('messageDisplay');
    if (existingMessage) {
        existingMessage.remove();
    }
    
    // メッセージ要素を作成
    const messageDiv = document.createElement('div');
    messageDiv.id = 'messageDisplay';
    messageDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        max-width: 400px;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        font-weight: 500;
        line-height: 1.4;
    `;
    
    // タイプ別のスタイル設定
    switch(type) {
        case 'success':
            messageDiv.style.backgroundColor = '#d4edda';
            messageDiv.style.color = '#155724';
            messageDiv.style.borderLeft = '4px solid #28a745';
            break;
        case 'error':
            messageDiv.style.backgroundColor = '#f8d7da';
            messageDiv.style.color = '#721c24';
            messageDiv.style.borderLeft = '4px solid #dc3545';
            break;
        case 'loading':
            messageDiv.style.backgroundColor = '#d1ecf1';
            messageDiv.style.color = '#0c5460';
            messageDiv.style.borderLeft = '4px solid #17a2b8';
            break;
        default:
            messageDiv.style.backgroundColor = '#d6d8db';
            messageDiv.style.color = '#383d41';
            messageDiv.style.borderLeft = '4px solid #6c757d';
    }
    
    messageDiv.textContent = message;
    
    // 閉じるボタンを追加
    if (type !== 'loading') {
        const closeBtn = document.createElement('span');
        closeBtn.innerHTML = '×';
        closeBtn.style.cssText = `
            float: right;
            margin-left: 15px;
            cursor: pointer;
            font-size: 18px;
            font-weight: bold;
        `;
        closeBtn.onclick = () => messageDiv.remove();
        messageDiv.appendChild(closeBtn);
    }
    
    document.body.appendChild(messageDiv);
    
    // 自動で消す（ローディング以外）
    if (type !== 'loading') {
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.remove();
            }
        }, type === 'error' ? 8000 : 5000);
    }
}

// ローディングメッセージの表示
function showLoadingMessage(message, type = 'loading') {
    showMessage(message, type);
}

// ローディングメッセージの非表示
function hideLoadingMessage() {
    const messageDisplay = document.getElementById('messageDisplay');
    if (messageDisplay) {
        messageDisplay.remove();
    }
}

// データ保存
function saveData() {
    // バリデーション実行
    if (!validateForm()) {
        return;
    }
    
    const formData = collectFormData();
    
    // ローディング表示
    showLoadingMessage('保存中...', 'loading');
    
    fetch('/api/save', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        hideLoadingMessage();
        if (data.status === 'success') {
            showMessage('フェイスシートが正常に保存されました。', 'success');
            currentFacesheetId = data.user_id;
            
            // 更新日を今日に設定
            document.getElementById('updated_date').value = new Date().toISOString().split('T')[0];
        } else {
            showMessage('保存中にエラーが発生しました: ' + data.message, 'error');
        }
    })
    .catch(error => {
        hideLoadingMessage();
        console.error('保存エラー:', error);
        showMessage('保存中にエラーが発生しました。ネットワーク接続を確認してください。', 'error');
    });
}

// フォームデータの収集
function collectFormData() {
    const formData = {};
    
    // 全入力フィールドからデータを取得
    const inputs = document.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        if (input.type === 'checkbox') {
            if (!formData[input.name]) formData[input.name] = [];
            if (input.checked) {
                formData[input.name].push(input.value);
            }
        } else {
            formData[input.name] = input.value;
        }
    });
    
    // 機関選択のドロップダウンとその他入力の処理
    const authorityFields = [
        'physical_handbook_authority',
        'intellectual_handbook_authority',
        'mental_handbook_authority',
        'support_grade_authority'
    ];
    
    authorityFields.forEach(fieldId => {
        const value = getAuthorityValue(fieldId);
        if (value) {
            formData[fieldId] = value;
        }
    });
    
    return formData;
}

// 検索機能（最適化版を使用）
function performSearch() {
    performOptimizedSearch();
}

// 検索結果の表示
function displaySearchResults(results, searchTerm) {
    const resultsContainer = document.getElementById('searchResults');
    resultsContainer.innerHTML = '';
    
    if (results.length === 0) {
        resultsContainer.innerHTML = '<div class="no-results">📝 検索条件に一致するデータが見つかりませんでした</div>';
    } else {
        results.forEach((result, index) => {
            const resultItem = createResultItem(result, searchTerm, index);
            resultsContainer.appendChild(resultItem);
        });
    }
    
    resultsContainer.style.display = 'block';
}

// 検索結果アイテムの作成
function createResultItem(result, searchTerm, index) {
    const item = document.createElement('div');
    item.className = 'search-result-item';
    item.setAttribute('tabindex', '0');
    item.setAttribute('role', 'button');
    item.setAttribute('aria-label', `検索結果 ${index + 1}: ${result.name || '名前未入力'}`);
    
    // クリック・キーボード操作でのデータ読み込み
    const loadData = () => loadFaceSheet(result.user_id);
    item.onclick = loadData;
    item.onkeypress = (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            loadData();
        }
    };
    
    const mainInfo = document.createElement('div');
    mainInfo.className = 'result-main';
    mainInfo.innerHTML = highlightText(result.name || '名前未入力', searchTerm);
    
    const subInfo = document.createElement('div');
    subInfo.className = 'result-sub';
    
    const details = [];
    if (result.user_id) details.push(`ID: ${highlightText(result.user_id.substring(0, 8) + '...', searchTerm)}`);
    if (result.age) details.push(`年齢: ${result.age}歳`);
    if (result.disability_grade) details.push(`支援区分: ${highlightText(result.disability_grade, searchTerm)}`);
    if (result.handbook_types && result.handbook_types.length > 0) {
        details.push(`手帳: ${result.handbook_types.map(type => highlightText(type, searchTerm)).join(', ')}`);
    }
    if (result.case_manager) details.push(`担当: ${highlightText(result.case_manager, searchTerm)}`);
    
    subInfo.innerHTML = details.join(' | ');
    
    item.appendChild(mainInfo);
    item.appendChild(subInfo);
    
    return item;
}

// テキストのハイライト
function highlightText(text, searchTerm) {
    if (!searchTerm || !text) return text;
    const regex = new RegExp(`(${searchTerm})`, 'gi');
    return text.replace(regex, '<span class="result-highlight">$1</span>');
}

// フェイスシートの読み込み
function loadFaceSheet(userId) {
    showLoadingMessage('データを読み込み中...', 'loading');
    
    fetch(`/api/load/${userId}`)
    .then(response => response.json())
    .then(data => {
        hideLoadingMessage();
        if (data.status === 'success') {
            populateForm(data.data);
            currentFacesheetId = userId;
            
            // 検索結果を閉じる
            clearSearch();
            
            // フォームエリアまでスクロール
            document.querySelector('.form-container').scrollIntoView({ behavior: 'smooth' });
            
            showMessage(`"${data.data.name || 'データ'}" の情報を読み込みました。`, 'success');
        } else {
            showMessage('データの読み込みに失敗しました: ' + data.message, 'error');
        }
    })
    .catch(error => {
        hideLoadingMessage();
        console.error('読み込みエラー:', error);
        showMessage('データの読み込み中にエラーが発生しました。ネットワーク接続を確認してください。', 'error');
    });
}

// フォームにデータを設定
function populateForm(data) {
    // 基本フィールドの設定
    Object.keys(data).forEach(key => {
        const element = document.getElementById(key);
        if (element) {
            if (element.type === 'checkbox') {
                element.checked = Array.isArray(data[key]) ? 
                    data[key].includes(element.value) : 
                    data[key] === element.value;
            } else {
                element.value = Array.isArray(data[key]) ? 
                    data[key].join(', ') : 
                    data[key] || '';
            }
        }
    });
    
    // チェックボックス配列の処理
    populateCheckboxArrays(data);
    
    // 手帳情報の処理
    populateHandbookData(data);
    
    // 手帳詳細表示の更新
    toggleHandbookDetails();
    
    // 機関選択ドロップダウンの設定
    setAuthorityValues(data);
    
    // 優先度ボタンの設定
    if (data.priority_level) {
        const priorityButtons = document.querySelectorAll('.priority-btn');
        priorityButtons.forEach(btn => {
            btn.classList.remove('active');
            if ((data.priority_level === '高' && btn.classList.contains('high')) ||
                (data.priority_level === '中' && btn.classList.contains('medium')) ||
                (data.priority_level === '低' && btn.classList.contains('low'))) {
                btn.classList.add('active');
            }
        });
    }
}

// チェックボックス配列の設定
function populateCheckboxArrays(data) {
    // 医療的ケア
    if (data.medical_care && Array.isArray(data.medical_care)) {
        data.medical_care.forEach(care => {
            const checkbox = document.querySelector(`input[name="medical_care"][value="${care}"]`);
            if (checkbox) checkbox.checked = true;
        });
    }
    
    // コミュニケーション手段
    if (data.communication_tools && Array.isArray(data.communication_tools)) {
        data.communication_tools.forEach(tool => {
            const checkbox = document.querySelector(`input[name="communication_tools"][value="${tool}"]`);
            if (checkbox) checkbox.checked = true;
        });
    }
}

// 手帳データの設定
function populateHandbookData(data) {
    if (data.handbooks && Array.isArray(data.handbooks)) {
        // 手帳タイプのチェックボックスを設定
        const handbookTypes = data.handbooks.map(h => h.handbook_type);
        handbookTypes.forEach(type => {
            if (type === '身体障害者手帳') {
                document.getElementById('handbook_physical').checked = true;
            } else if (type === '療育手帳') {
                document.getElementById('handbook_intellectual').checked = true;
            } else if (type === '精神障害者保健福祉手帳') {
                document.getElementById('handbook_mental').checked = true;
            }
        });
        
        // 各手帳の詳細情報を設定
        data.handbooks.forEach(handbook => {
            setHandbookDetails(handbook);
        });
    }
}

// 手帳詳細情報の設定
function setHandbookDetails(handbook) {
    const type = handbook.handbook_type;
    let prefix = '';
    
    if (type === '身体障害者手帳') {
        prefix = 'physical_handbook_';
    } else if (type === '療育手帳') {
        prefix = 'intellectual_handbook_';
    } else if (type === '精神障害者保健福祉手帳') {
        prefix = 'mental_handbook_';
    }
    
    if (prefix) {
        // 共通フィールド
        setFieldValue(prefix + 'number', handbook.handbook_number);
        setFieldValue(prefix + 'issue_date', handbook.issue_date);
        setFieldValue(prefix + 'authority', handbook.authority);
        setFieldValue(prefix + 'expiry', handbook.expiry_date);
        
        // タイプ別フィールド
        if (type === '身体障害者手帳' || type === '精神障害者保健福祉手帳') {
            setFieldValue(prefix + 'grade', handbook.grade);
            if (type === '身体障害者手帳') {
                setFieldValue('physical_disability_details', handbook.disability_details);
            } else {
                setFieldValue('mental_disability_details', handbook.disability_details);
            }
        } else if (type === '療育手帳') {
            setFieldValue(prefix + 'grade', handbook.judgment);
            setFieldValue('intellectual_next_assessment', handbook.next_assessment);
        }
    }
}

// フィールドに値を設定するヘルパー関数
function setFieldValue(fieldId, value) {
    const element = document.getElementById(fieldId);
    if (element && value) {
        element.value = value;
    }
}

// 検索のクリア
function clearSearch() {
    document.getElementById('searchInput').value = '';
    document.getElementById('searchCategory').value = 'all';
    document.getElementById('searchResults').style.display = 'none';
}

// 手帳選択時の詳細表示制御
function toggleHandbookDetails() {
    const physicalCheck = document.getElementById('handbook_physical');
    const intellectualCheck = document.getElementById('handbook_intellectual');
    const mentalCheck = document.getElementById('handbook_mental');
    const noneCheck = document.getElementById('handbook_none');
    
    const physicalDetails = document.getElementById('physical_handbook_details');
    const intellectualDetails = document.getElementById('intellectual_handbook_details');
    const mentalDetails = document.getElementById('mental_handbook_details');
    
    // 「なし」がチェックされた場合、他のチェックを外す
    if (noneCheck && noneCheck.checked) {
        physicalCheck.checked = false;
        intellectualCheck.checked = false;
        mentalCheck.checked = false;
    }
    
    // 他がチェックされた場合、「なし」のチェックを外す
    if ((physicalCheck && physicalCheck.checked) || 
        (intellectualCheck && intellectualCheck.checked) || 
        (mentalCheck && mentalCheck.checked)) {
        if (noneCheck) noneCheck.checked = false;
    }
    
    // 詳細表示の制御
    physicalDetails.style.display = physicalCheck.checked ? 'block' : 'none';
    intellectualDetails.style.display = intellectualCheck.checked ? 'block' : 'none';
    mentalDetails.style.display = mentalCheck.checked ? 'block' : 'none';
}

// ドロップダウン機関選択の初期化
function initializeAuthorityDropdowns() {
    // 手帳交付機関のドロップダウンを初期化
    updateHandbookAuthorityDropdowns();
    
    // 支援区分判定機関のドロップダウンを初期化
    updateSupportGradeAuthorityDropdowns();
    
    // ドロップダウン変更時のイベントリスナーを設定
    setupAuthorityDropdownListeners();
}

// 機関選択ドロップダウンのイベントリスナー設定
function setupAuthorityDropdownListeners() {
    const authoritySelects = [
        'physical_handbook_authority',
        'intellectual_handbook_authority', 
        'mental_handbook_authority',
        'support_grade_authority'
    ];
    
    authoritySelects.forEach(selectId => {
        const select = document.getElementById(selectId);
        const otherInput = document.getElementById(selectId + '_other');
        
        if (select && otherInput) {
            select.addEventListener('change', function() {
                if (this.value === 'other') {
                    otherInput.style.display = 'block';
                    otherInput.focus();
                } else {
                    otherInput.style.display = 'none';
                    otherInput.value = '';
                }
            });
        }
    });
}

// データ保存時の機関名の処理
function getAuthorityValue(selectId) {
    const select = document.getElementById(selectId);
    const otherInput = document.getElementById(selectId + '_other');
    
    if (select && select.value) {
        if (select.value === 'other' && otherInput && otherInput.value) {
            return otherInput.value;
        } else if (select.value !== 'other') {
            return select.value;
        }
    }
    return '';
}

// データ読み込み時の機関名の処理
function setAuthorityValue(selectId, value) {
    const select = document.getElementById(selectId);
    const otherInput = document.getElementById(selectId + '_other');
    
    if (select && value) {
        // 既存の選択肢にあるかチェック
        const optionExists = Array.from(select.options).some(option => option.value === value);
        
        if (optionExists) {
            select.value = value;
            if (otherInput) {
                otherInput.style.display = 'none';
                otherInput.value = '';
            }
        } else {
            // 既存の選択肢にない場合は「その他」を選択してテキスト入力に設定
            select.value = 'other';
            if (otherInput) {
                otherInput.style.display = 'block';
                otherInput.value = value;
            }
        }
    }
}

// データ読み込み時の機関選択値の設定
function setAuthorityValues(data) {
    if (data.physical_handbook_authority) {
        setAuthorityValue('physical_handbook_authority', data.physical_handbook_authority);
    }
    if (data.intellectual_handbook_authority) {
        setAuthorityValue('intellectual_handbook_authority', data.intellectual_handbook_authority);
    }
    if (data.mental_handbook_authority) {
        setAuthorityValue('mental_handbook_authority', data.mental_handbook_authority);
    }
    if (data.support_grade_authority) {
        setAuthorityValue('support_grade_authority', data.support_grade_authority);
    }
}

// PDF出力機能
function exportToPDF(userId) {
    // 個別フェイスシートのPDF出力
    if (!userId) {
        showMessage('利用者IDが指定されていません。データを保存してからPDF出力してください。', 'error');
        return;
    }
    
    // PDF生成中の表示
    const loadingDiv = document.createElement('div');
    loadingDiv.innerHTML = `
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
                    background: rgba(0,0,0,0.5); z-index: 9999; display: flex; 
                    align-items: center; justify-content: center;">
            <div style="background: white; padding: 20px; border-radius: 8px; text-align: center;">
                <div style="border: 4px solid #f3f3f3; border-top: 4px solid #4CAF50; 
                           border-radius: 50%; width: 40px; height: 40px; 
                           animation: spin 1s linear infinite; margin: 0 auto 15px;"></div>
                <p>PDF生成中...</p>
            </div>
        </div>
    `;
    document.body.appendChild(loadingDiv);
    
    // PDFダウンロード
    const link = document.createElement('a');
    link.href = `/api/pdf/individual/${encodeURIComponent(userId)}`;
    link.download = '';
    
    link.onload = function() {
        document.body.removeChild(loadingDiv);
    };
    
    link.onerror = function() {
        document.body.removeChild(loadingDiv);
        showMessage('PDF生成中にエラーが発生しました。', 'error');
    };
    
    // タイムアウト設定
    setTimeout(() => {
        if (loadingDiv.parentNode) {
            document.body.removeChild(loadingDiv);
        }
    }, 10000);
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// ===== パフォーマンス最適化とエラーハンドリング強化 =====

// 検索キャッシュ機能
function getCachedSearchResult(cacheKey) {
    const cached = searchCache.get(cacheKey);
    if (cached && (Date.now() - cached.timestamp < 300000)) { // 5分間有効
        return cached.data;
    }
    return null;
}

function setCachedSearchResult(cacheKey, data) {
    // キャッシュサイズ制限（最大50件）
    if (searchCache.size >= 50) {
        const firstKey = searchCache.keys().next().value;
        searchCache.delete(firstKey);
    }
    
    searchCache.set(cacheKey, {
        data: data,
        timestamp: Date.now()
    });
}

// ネットワークエラーの詳細処理
function handleNetworkError(error, operation) {
    console.error(`${operation}エラー:`, error);
    
    let userMessage = '';
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
        userMessage = 'ネットワーク接続に問題があります。インターネット接続を確認してください。';
    } else if (error.name === 'AbortError') {
        userMessage = '処理がタイムアウトしました。しばらく時間をおいてから再度お試しください。';
    } else {
        userMessage = `${operation}中にエラーが発生しました。問題が継続する場合は、システム管理者にお問い合わせください。`;
    }
    
    showMessage(userMessage, 'error');
    
    // エラー情報をローカルストレージに記録（デバッグ用）
    try {
        const errorLog = {
            operation: operation,
            error: error.message,
            stack: error.stack,
            timestamp: new Date().toISOString(),
            userAgent: navigator.userAgent,
            url: window.location.href
        };
        
        const existingLogs = JSON.parse(localStorage.getItem('errorLogs') || '[]');
        existingLogs.push(errorLog);
        
        // 最新10件のみ保持
        if (existingLogs.length > 10) {
            existingLogs.splice(0, existingLogs.length - 10);
        }
        
        localStorage.setItem('errorLogs', JSON.stringify(existingLogs));
    } catch (storageError) {
        console.warn('エラーログの保存に失敗:', storageError);
    }
}

// 自動保存機能（フォーム入力時）
let autoSaveTimer = null;
function enableAutoSave() {
    const formInputs = document.querySelectorAll('#facesheetForm input, #facesheetForm select, #facesheetForm textarea');
    
    formInputs.forEach(input => {
        input.addEventListener('input', () => {
            clearTimeout(autoSaveTimer);
            autoSaveTimer = setTimeout(() => {
                saveFormDataToLocalStorage();
            }, 30000); // 30秒後に自動保存
        });
    });
}

// フォームデータのローカルストレージ保存
function saveFormDataToLocalStorage() {
    try {
        const formData = collectFormData();
        const saveData = {
            data: formData,
            timestamp: Date.now(),
            userId: currentFacesheetId
        };
        
        localStorage.setItem('facesheet_autosave', JSON.stringify(saveData));
        console.log('フォームデータを自動保存しました');
    } catch (error) {
        console.warn('自動保存に失敗:', error);
    }
}

// ローカルストレージからフォームデータの復元
function restoreFormDataFromLocalStorage() {
    try {
        const savedData = localStorage.getItem('facesheet_autosave');
        if (savedData) {
            const parsedData = JSON.parse(savedData);
            const ageThreshold = 24 * 60 * 60 * 1000; // 24時間
            
            if (Date.now() - parsedData.timestamp < ageThreshold) {
                if (confirm('前回の入力データが見つかりました。復元しますか？')) {
                    populateForm(parsedData.data);
                    currentFacesheetId = parsedData.userId;
                    showMessage('前回の入力データを復元しました。', 'success');
                }
            }
            
            // 復元後またはスキップ後は自動保存データを削除
            localStorage.removeItem('facesheet_autosave');
        }
    } catch (error) {
        console.warn('データ復元に失敗:', error);
        localStorage.removeItem('facesheet_autosave');
    }
}

// ページ離脱時の警告
function setupBeforeUnloadWarning() {
    let formModified = false;
    
    const formInputs = document.querySelectorAll('#facesheetForm input, #facesheetForm select, #facesheetForm textarea');
    formInputs.forEach(input => {
        input.addEventListener('input', () => {
            formModified = true;
        });
    });
    
    window.addEventListener('beforeunload', (e) => {
        if (formModified) {
            const message = '入力中のデータが失われる可能性があります。ページを離れますか？';
            e.preventDefault();
            e.returnValue = message;
            return message;
        }
    });
    
    // フォーム送信時は警告を無効化
    document.getElementById('facesheetForm').addEventListener('submit', () => {
        formModified = false;
    });
}

// 検索機能の最適化
function performOptimizedSearch() {
    const searchTerm = document.getElementById('searchInput').value.toLowerCase().trim();
    const category = document.getElementById('searchCategory').value;
    const resultsContainer = document.getElementById('searchResults');
    
    if (!searchTerm) {
        resultsContainer.style.display = 'none';
        return;
    }
    
    const cacheKey = `${searchTerm}_${category}`;
    
    // キャッシュから検索結果を取得
    const cachedResult = getCachedSearchResult(cacheKey);
    if (cachedResult) {
        displaySearchResults(cachedResult, searchTerm);
        return;
    }
    
    // デバウンス処理
    clearTimeout(searchDebounceTimer);
    searchDebounceTimer = setTimeout(() => {
        performActualSearch(searchTerm, category, cacheKey);
    }, 300);
}

function performActualSearch(searchTerm, category, cacheKey) {
    const resultsContainer = document.getElementById('searchResults');
    
    // 検索中の表示
    resultsContainer.innerHTML = '<div class="search-loading">検索中...</div>';
    resultsContainer.style.display = 'block';
    
    // AbortController for request timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000); // 10秒タイムアウト
    
    fetch(`/api/search?q=${encodeURIComponent(searchTerm)}&category=${category}`, {
        signal: controller.signal
    })
    .then(response => {
        clearTimeout(timeoutId);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        if (data.status === 'success') {
            // 結果をキャッシュに保存
            setCachedSearchResult(cacheKey, data.results);
            displaySearchResults(data.results, searchTerm);
        } else {
            console.error('検索エラー:', data.message);
            resultsContainer.innerHTML = '<div class="no-results">⚠️ 検索中にエラーが発生しました</div>';
            showMessage('検索中にエラーが発生しました: ' + data.message, 'error');
        }
    })
    .catch(error => {
        clearTimeout(timeoutId);
        resultsContainer.innerHTML = '<div class="no-results">⚠️ 検索中にエラーが発生しました</div>';
        handleNetworkError(error, '検索');
    });
}

// パフォーマンス監視
function initializePerformanceMonitoring() {
    // ページロード時間の測定
    window.addEventListener('load', () => {
        const loadTime = performance.now();
        console.log(`ページロード時間: ${Math.round(loadTime)}ms`);
        
        if (loadTime > 3000) {
            console.warn('ページロードが遅い可能性があります');
        }
    });
    
    // メモリ使用量の監視（対応ブラウザのみ）
    if (performance.memory) {
        setInterval(() => {
            const memoryInfo = performance.memory;
            const usedMemoryMB = Math.round(memoryInfo.usedJSHeapSize / 1048576);
            
            if (usedMemoryMB > 100) {
                console.warn(`メモリ使用量が多くなっています: ${usedMemoryMB}MB`);
            }
        }, 60000); // 1分ごとにチェック
    }
}

// 初期化時に追加機能を有効化
document.addEventListener('DOMContentLoaded', function() {
    // 既存の初期化に追加
    setTimeout(() => {
        restoreFormDataFromLocalStorage();
        enableAutoSave();
        setupBeforeUnloadWarning();
        initializePerformanceMonitoring();
    }, 1000);
});

function previewPDF(userId) {
    // PDFプレビュー
    if (!userId) {
        showMessage('利用者IDが指定されていません。データを保存してからプレビューしてください。', 'error');
        return;
    }
    
    // 新しいウィンドウでPDFを開く
    const previewUrl = `/api/pdf/preview/${encodeURIComponent(userId)}`;
    window.open(previewUrl, '_blank', 'width=800,height=600,scrollbars=yes,resizable=yes');
}

function exportListToPDF() {
    // 一覧表のPDF出力
    // PDF生成中の表示
    const loadingDiv = document.createElement('div');
    loadingDiv.innerHTML = `
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
                    background: rgba(0,0,0,0.5); z-index: 9999; display: flex; 
                    align-items: center; justify-content: center;">
            <div style="background: white; padding: 20px; border-radius: 8px; text-align: center;">
                <div style="border: 4px solid #f3f3f3; border-top: 4px solid #4CAF50; 
                           border-radius: 50%; width: 40px; height: 40px; 
                           animation: spin 1s linear infinite; margin: 0 auto 15px;"></div>
                <p>一覧表PDF生成中...</p>
            </div>
        </div>
    `;
    document.body.appendChild(loadingDiv);
    
    // 検索条件を取得
    const searchParams = new URLSearchParams();
    const searchInput = document.getElementById('searchInput');
    const searchCategory = document.getElementById('searchCategory');
    
    if (searchInput && searchInput.value) {
        searchParams.append('q', searchInput.value);
    }
    if (searchCategory && searchCategory.value) {
        searchParams.append('category', searchCategory.value);
    }
    
    // PDFダウンロード
    const link = document.createElement('a');
    link.href = `/api/pdf/list?${searchParams.toString()}`;
    link.download = '';
    
    // タイムアウト設定
    setTimeout(() => {
        if (loadingDiv.parentNode) {
            document.body.removeChild(loadingDiv);
        }
    }, 10000);
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}