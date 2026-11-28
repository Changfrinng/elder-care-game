// 複製成 config.js，並貼上 Firebase 主控台「專案設定 → 一般 → 您的應用程式 → SDK 設定」中的 firebaseConfig。
// 這些值不是密碼，可以公開；資料安全由 firestore.rules 保護。
window.APP_CONFIG = {
  firebase: {
    apiKey: "貼上",
    authDomain: "你的專案.firebaseapp.com",
    projectId: "你的專案",
    storageBucket: "你的專案.appspot.com",
    messagingSenderId: "貼上",
    appId: "貼上"
  },
  require_login: true,          // true：學生必須以 Google 帳號登入才能玩
  allowed_email_domains: [],    // 例如 ["gmail.com", "tmu.edu.tw"]；空陣列＝任何 Google 帳號都可以
  google_hd: "",                // 若只允許學校 Google Workspace 網域，可填網域名稱（選填）
  survey_post_open: false       // SEL後測問卷：false＝學生完成第16週後才開放；true＝全班立即開放（例如學期末還沒玩完的同學）
};
