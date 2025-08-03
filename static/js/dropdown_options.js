/**
 * ドロップダウン選択肢定義
 * 地域別の手帳交付機関・支援区分判定機関リスト
 */

// 北九州市の機関一覧
const KITAKYUSHU_AUTHORITIES = {
    // 手帳交付機関（各区保健福祉課）
    handbook_authorities: [
        "門司区保健福祉課",
        "小倉北区保健福祉課", 
        "小倉南区保健福祉課",
        "若松区保健福祉課",
        "八幡東区保健福祉課",
        "八幡西区保健福祉課",
        "戸畑区保健福祉課",
        "北九州市保健福祉局障害福祉企画課",
        "北九州市精神保健福祉センター"
    ],
    
    // 支援区分判定機関
    support_grade_authorities: [
        "北九州市門司区保健福祉課",
        "北九州市小倉北区保健福祉課",
        "北九州市小倉南区保健福祉課", 
        "北九州市若松区保健福祉課",
        "北九州市八幡東区保健福祉課",
        "北九州市八幡西区保健福祉課",
        "北九州市戸畑区保健福祉課",
        "北九州市障害支援区分認定審査会"
    ]
};

// 一般的な機関（他地域対応用）
const GENERAL_AUTHORITIES = {
    // 手帳交付機関
    handbook_authorities: [
        "市町村保健福祉課",
        "市町村障害福祉課",
        "市町村社会福祉課",
        "都道府県保健所",
        "精神保健福祉センター",
        "児童相談所",
        "身体障害者更生相談所",
        "知的障害者更生相談所"
    ],
    
    // 支援区分判定機関
    support_grade_authorities: [
        "市町村障害福祉課",
        "市町村保健福祉課", 
        "市町村社会福祉課",
        "市町村障害支援区分認定審査会",
        "市町村介護認定審査会"
    ]
};

// 手帳種別と対応機関のマッピング
const HANDBOOK_AUTHORITY_MAPPING = {
    "身体障害者手帳": [
        "市町村保健福祉課",
        "市町村障害福祉課",
        "都道府県保健所",
        "身体障害者更生相談所"
    ],
    "療育手帳": [
        "市町村保健福祉課",
        "市町村障害福祉課", 
        "児童相談所",
        "知的障害者更生相談所"
    ],
    "精神障害者保健福祉手帳": [
        "精神保健福祉センター",
        "市町村保健福祉課",
        "市町村障害福祉課",
        "都道府県保健所"
    ]
};

// 現在の設定地域（将来的に動的に変更予定）
let currentRegion = "kitakyushu";

/**
 * 地域に応じた機関リストを取得
 * @param {string} type - "handbook" または "support_grade"
 * @returns {Array} 機関リスト
 */
function getAuthorities(type) {
    const key = type + "_authorities";
    
    if (currentRegion === "kitakyushu") {
        return KITAKYUSHU_AUTHORITIES[key] || [];
    } else {
        return GENERAL_AUTHORITIES[key] || [];
    }
}

/**
 * 手帳種別に応じた交付機関リストを取得
 * @param {string} handbookType - 手帳種別
 * @returns {Array} 対応機関リスト
 */
function getHandbookAuthorities(handbookType) {
    // 北九州市の場合は地域固有のリストを優先
    if (currentRegion === "kitakyushu") {
        return KITAKYUSHU_AUTHORITIES.handbook_authorities;
    }
    
    // 手帳種別に応じた機関リストを返す
    if (HANDBOOK_AUTHORITY_MAPPING[handbookType]) {
        return HANDBOOK_AUTHORITY_MAPPING[handbookType];
    }
    
    // デフォルトは一般的な機関リスト
    return GENERAL_AUTHORITIES.handbook_authorities;
}

/**
 * 都道府県リスト（将来の地域選択機能用）
 */
const PREFECTURES = [
    "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県",
    "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県",
    "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県",
    "静岡県", "愛知県", "三重県", "滋賀県", "京都府", "大阪府", "兵庫県",
    "奈良県", "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県",
    "徳島県", "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県",
    "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県"
];

/**
 * 政令指定都市リスト（将来の地域選択機能用）
 */
const DESIGNATED_CITIES = [
    "札幌市", "仙台市", "さいたま市", "千葉市", "横浜市", "川崎市", 
    "相模原市", "新潟市", "静岡市", "浜松市", "名古屋市", "京都市",
    "大阪市", "堺市", "神戸市", "岡山市", "広島市", "北九州市", 
    "福岡市", "熊本市"
];

/**
 * 地域設定を変更する関数（将来使用予定）
 * @param {string} region - 地域コード
 */
function setRegion(region) {
    currentRegion = region;
    console.log(`地域設定を ${region} に変更しました`);
    
    // 地域変更時にドロップダウンを更新
    updateAllDropdowns();
}

/**
 * すべてのドロップダウンを更新（将来使用予定）
 */
function updateAllDropdowns() {
    // 手帳交付機関のドロップダウンを更新
    updateHandbookAuthorityDropdowns();
    
    // 支援区分判定機関のドロップダウンを更新  
    updateSupportGradeAuthorityDropdowns();
}

/**
 * 手帳交付機関ドロップダウンの更新
 */
function updateHandbookAuthorityDropdowns() {
    const authoritySelects = [
        'physical_handbook_authority',
        'intellectual_handbook_authority', 
        'mental_handbook_authority'
    ];
    
    authoritySelects.forEach(selectId => {
        const select = document.getElementById(selectId);
        if (select) {
            const currentValue = select.value;
            const authorities = getAuthorities('handbook');
            
            // オプションをクリア
            select.innerHTML = '<option value="">選択してください</option>';
            
            // 新しいオプションを追加
            authorities.forEach(authority => {
                const option = document.createElement('option');
                option.value = authority;
                option.textContent = authority;
                if (authority === currentValue) {
                    option.selected = true;
                }
                select.appendChild(option);
            });
            
            // 手動入力オプションを追加
            const otherOption = document.createElement('option');
            otherOption.value = 'other';
            otherOption.textContent = 'その他（手動入力）';
            select.appendChild(otherOption);
        }
    });
}

/**
 * 支援区分判定機関ドロップダウンの更新
 */
function updateSupportGradeAuthorityDropdowns() {
    const select = document.getElementById('support_grade_authority');
    if (select) {
        const currentValue = select.value;
        const authorities = getAuthorities('support_grade');
        
        // オプションをクリア
        select.innerHTML = '<option value="">選択してください</option>';
        
        // 新しいオプションを追加
        authorities.forEach(authority => {
            const option = document.createElement('option');
            option.value = authority;
            option.textContent = authority;
            if (authority === currentValue) {
                option.selected = true;
            }
            select.appendChild(option);
        });
        
        // 手動入力オプションを追加
        const otherOption = document.createElement('option');
        otherOption.value = 'other';
        otherOption.textContent = 'その他（手動入力）';
        select.appendChild(otherOption);
    }
}

// エクスポート（モジュール環境用）
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        getAuthorities,
        getHandbookAuthorities,
        setRegion,
        updateAllDropdowns,
        KITAKYUSHU_AUTHORITIES,
        GENERAL_AUTHORITIES,
        PREFECTURES,
        DESIGNATED_CITIES
    };
}