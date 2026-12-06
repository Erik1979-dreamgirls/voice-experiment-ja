#!/bin/bash
# 日本語版サイトの見本音声を Mac の音声（Kyoko）で一度に作るスクリプト
#
# 使い方：
#   1. GitHub Desktop で「Repository」→「Open in Terminal」を選ぶ
#   2. 次の1行を貼り付けて Enter：  bash tools/make_native_mac_ja.sh
#   3. GitHub Desktop で「Commit to main」→「Push origin」
#
# 作られるもの：docs/media/audio（英語版と同じリポジトリなら docs/ja/media/audio）/<ローマ字>.wav（71ファイル）
# アクセントの対（雨・飴、箸・橋、牡蠣・柿）は漢字で読ませるので、高低が区別されます。
# 注意：Mac の合成音声で、実在の日本語話者の録音ではありません。
#       日本語母語話者（?s=JN）の録音ができたら、同じ名前のファイルで置き換えてください。
#       Kyoko がない場合は、システム設定 → アクセシビリティ → 読み上げコンテンツ → システムの声 → 声を管理 で追加します。
set -u

if ! command -v say >/dev/null 2>&1; then
  echo "このスクリプトは Mac で実行してください（say コマンドが必要です）。"; exit 1
fi
BASE="docs"; [ -d docs/ja ] && BASE="docs/ja"
DIR="$BASE/media/audio"
mkdir -p "$DIR"
VOICE="Kyoko"
if ! say -v '?' | awk '{print $1}' | grep -qx "$VOICE"; then
  echo "声 $VOICE がありません。上の注意を見て追加してください。"; exit 1
fi
make() {  # make <ファイル名> <読ませる文字>
  local out="$DIR/$1.wav"
  if [ -f "$out" ]; then echo "skip (exists): $out"; return; fi
  say -v "$VOICE" -r 170 --file-format=WAVE --data-format=LEI16@44100 -o "$out" "$2" && echo "made: $out"
}

make "asa" "朝"
make "isu" "椅子"
make "umi" "海"
make "eki" "駅"
make "oto" "音"
make "obaasan" "おばあさん"
make "ojiisan" "おじいさん"
make "kuuki" "空気"
make "oneesan" "お姉さん"
make "toori" "通り"
make "kasa" "傘"
make "gohan" "ご飯"
make "sakana" "魚"
make "zou" "象"
make "tako" "タコ"
make "daikon" "大根"
make "namae" "名前"
make "hana" "花"
make "hito" "人"
make "fune" "船"
make "basu" "バス"
make "pan" "パン"
make "mado" "窓"
make "yama" "山"
make "ringo" "りんご"
make "watashi" "私"
make "tsuki" "月"
make "shio" "塩"
make "chizu" "地図"
make "jikan" "時間"
make "kitte" "切手"
make "zasshi" "雑誌"
make "hon" "本"
make "sensei" "先生"
make "kyou" "今日"
make "ryokou" "旅行"
make "ame-hl" "雨"
make "ame-lh" "飴"
make "hashi-hl" "箸"
make "hashi-lh" "橋"
make "kaki-hl" "牡蠣"
make "kaki-lh" "柿"
make "sakka" "作家"
make "matte" "待って"
make "motto" "もっと"
make "hontou" "本当"
make "obasan" "おばさん"
make "yuki" "雪"
make "yuuki" "勇気"
make "kite" "来て"
make "saka" "坂"
make "katta-hazu" "買ったはずだ"
make "itta-kamoshirenai" "行ったかもしれない"
make "kaeranakereba-naranai" "帰らなければならない"
make "tabete-shimatta" "食べてしまった"
make "futte-iru-you" "降っているようだ"
make "kuru-rashii" "来るらしい"
make "ojisan" "おじさん"
make "biru" "ビル"
make "biiru" "ビール"
make "tori" "鳥"
make "otto" "夫"
make "mate" "待て"
make "ita" "いた"
make "itta" "行った"
make "j01" "新しい車を買ったはずです。"
make "j02" "明日は雨が降るかもしれません。"
make "j03" "もっと早く帰らなければなりません。"
make "j04" "切符を忘れてしまいました。"
make "j05" "おばあさんは学校に行ったようです。"
make "j06" "先生は今日来ないらしいです。"

echo "完了：$DIR"
