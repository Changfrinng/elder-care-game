// 複製成 config.js，並貼上 Firebase 主控台「專案設定 → 一般 → 您的應用程式 → SDK 設定」中的 firebaseConfig。
// 這些值不是密碼，可以公開；資料安全由 firestore.rules 保護。
window.APP_CONFIG = {
  firebase: {
    apiKey: "AIzaSyB39jTE1auH6XwDm84BNt0C7tqBFivABpU",
    authDomain: "elder-care-game.firebaseapp.com",
    projectId: "elder-care-game",
    storageBucket: "elder-care-game.firebasestorage.app",
    messagingSenderId: "320640777589",
    appId: "1:320640777589:web:e07f9b859982dce6e0673c"
  },
  require_login: true,          // true：學生必須以 Google 帳號登入才能玩
  allowed_email_domains: [],    // 例如 ["gmail.com", "tmu.edu.tw"]；空陣列＝任何 Google 帳號都可以
  google_hd: "",                // 若只允許學校 Google Workspace 網域，可填網域名稱（選填）
  survey_post_open: false       // SEL後測問卷：false＝學生完成第16週後才開放；true＝全班立即開放（例如學期末還沒玩完的同學）
};
