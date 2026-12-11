/**
 * 日本語音声実験：応募フォームの受付（Google Apps Script）
 *
 * 募集ページ（docs/recruit/index.html）のフォームから届いた応募を、このスプレッドシートに記録し、
 * 応募者に「あなた専用の録音ページのリンク」をメールで送る。
 *   ・話者の番号は J1、J2、… と自動で付ける（録音サイトは J1〜J99 に対応）
 *   ・同じメールアドレスで2回応募されたときは、新しい番号を作らず、同じリンクを送り直す
 *   ・メールは、このスクリプトを公開した Google アカウントから送られる（返信もそのアカウントに届く）
 *
 * 使い方は README.md の「募集ページと応募フォーム」を見ること。
 */

const SETTINGS = {
  SITE: "https://erik1979-dreamgirls.github.io/voice-experiment-ja/", // 録音サイトのアドレス
  FIRST_NO: 1,          // 最初の番号（J1）。試しに録音した番号を避けたいときは、たとえば 11 にする
  MAX_NO: 99,           // 録音サイトが使える最後の番号
  TOKEN: "",            // AWS につないだら、録音リンクに付ける合言葉（?t=...）を入れる。今は空
  FROM_NAME: "近藤恵理（日本語音声実験）",
  DEADLINE_JA: "2027年1月31日（遅くとも3月31日）",
  DEADLINE_EN: "January 31, 2027 (March 31 at the latest)"
};

const HEADERS = ["応募日時", "番号", "氏名", "学年", "年齢", "性別", "学習年数", "母語", "メール", "録音リンク", "メール送信"];

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return out_("ok");                       // ロボット対策（人には見えない欄）
  const v = k => String(p[k] || "").trim().slice(0, 120);
  const rec = { name: v("name"), grade: v("grade"), age: v("age"), gender: v("gender"), years: v("years"), l1: v("l1"), email: v("email").toLowerCase() };
  if (!rec.name || !rec.grade || !rec.age || !rec.gender || !rec.years || !rec.l1 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(rec.email)) return out_("bad request");

  const lock = LockService.getScriptLock();
  lock.waitLock(20000);                                   // 同時に応募が来ても、番号が重ならないようにする
  try {
    const sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    if (sh.getLastRow() === 0) { sh.appendRow(HEADERS); sh.setFrozenRows(1); }
    const rows = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, HEADERS.length).getValues() : [];

    let code = "", link = "";
    const same = rows.find(r => String(r[8]).toLowerCase() === rec.email);
    if (same) {                                           // 2回目の応募：同じリンクを送り直す
      code = same[1]; link = same[9];
    } else {
      const used = rows.map(r => parseInt(String(r[1]).replace(/^J/, ""), 10)).filter(n => n > 0);
      const no = Math.max(SETTINGS.FIRST_NO - 1, ...used) + 1;
      if (no > SETTINGS.MAX_NO) { notifyFull_(rec); return out_("full"); }
      code = "J" + no;
      link = SETTINGS.SITE + "?s=" + code + (SETTINGS.TOKEN ? "&t=" + encodeURIComponent(SETTINGS.TOKEN) : "");
    }

    let sent = "送信済み";
    try { sendLink_(rec, code, link); } catch (err) { sent = "失敗：" + err.message; }
    /* 名前などが「=」で始まっても数式にならないよう、先頭に ' を付けて文字として記録する */
    const safe = x => (/^[=+\-@]/.test(String(x)) ? "'" : "") + x;
    sh.appendRow([new Date(), code, safe(rec.name), safe(rec.grade), rec.age, rec.gender, rec.years, safe(rec.l1), rec.email, link, (same ? "再送 " : "") + sent]);
    return out_("ok");
  } finally {
    lock.releaseLock();
  }
}

function sendLink_(rec, code, link) {
  const ja = [
    `${rec.name} さん`,
    "",
    "日本語音声実験にご応募いただき、ありがとうございます。",
    "あなた専用の録音ページは、こちらです（ほかの人には教えないでください）。",
    "",
    link,
    "",
    "・画面の手順にしたがって、順番に録音してください。録音にはいくつかの段階があります。Basic（基礎）だけで提出していただいてもかまいませんし、時間がある場合は Advanced（上級）まで進んでいただいてもかまいません。",
    "・2人一組（話す人とアシスタント）で録音します。",
    "・静かな場所で、スマートフォンかパソコンを使ってください。ブラウザがマイクの使用をたずねたら「許可」を押してください。",
    "・録音した音声は、ページの下の一覧に出ます。STEP が終わるごとにダウンロードして、このメールに返信して送ってください。",
    "　ページを閉じたり再読み込みしたりすると、一覧が消えます。",
    `・締め切り：${SETTINGS.DEADLINE_JA}`,
    "",
    "わからないことがあれば、このメールに返信してください。",
    "",
    "近藤恵理"
  ].join("\n");
  const en = [
    `Dear ${rec.name},`,
    "",
    "Thank you for applying to the Japanese Voice Experiment.",
    "Here is your own recording page. Please do not share this link.",
    "",
    link,
    "",
    "- Record following the steps on the screen, in order. There are several stages. You may submit after the Basic stages only, or, if you have time, continue to the Advanced stages.",
    "- You record in pairs: one speaker and one assistant.",
    "- Use a phone or computer in a quiet place. When the browser asks to use the microphone, press Allow.",
    "- Your recordings appear in a list at the bottom of the page. After each STEP, download them and send them by replying to this email.",
    "  The list disappears if you close or reload the page.",
    `- Deadline: ${SETTINGS.DEADLINE_EN}`,
    "",
    "If you have any questions, just reply to this email.",
    "",
    "Eri Kondo"
  ].join("\n");
  MailApp.sendEmail({
    to: rec.email,
    subject: `【日本語音声実験】録音ページのご案内 · Your recording link (${code})`,
    body: ja + "\n\n――――――――――――――――\n\n" + en,
    name: SETTINGS.FROM_NAME
  });
}

function notifyFull_(rec) {   // 番号が足りなくなったら、研究者に知らせる
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), "【日本語音声実験】番号が足りません",
    `J${SETTINGS.MAX_NO} まで使い切りました。応募：${rec.name} <${rec.email}>`);
}

function out_(status) {
  return ContentService.createTextOutput(JSON.stringify({ status })).setMimeType(ContentService.MimeType.JSON);
}

/* 公開する前に、エディタでこの関数を選んで「実行」すると、メール送信などの許可を出せる。
   自分あてに試しのメールが届き、シートに1行記録される（確認したら、その行は消してよい） */
function testApply() {
  const me = Session.getEffectiveUser().getEmail();
  const res = doPost({ parameter: { name: "テスト", grade: "大学2年", age: "20", gender: "no answer", years: "2", l1: "英語", email: me } });
  Logger.log(res.getContent());
}
