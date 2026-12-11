# 音声実験 録音サイト（AWS版）

「How to record」資料の手順（Praatでの録音、パターンA〜D、ファイル名「1A-stop」）を、スマートフォンのブラウザでできるようにしたサイトです。4名（S1〜S4）それぞれの録音画面があります。

## ファイル構成

```
docs/index.html            録音サイト本体（これ1ファイルで動く）
docs/media/audio/          パターンBの見本音声  例：stop.mp3
docs/media/articulation/   パターンDの調音動画  例：st.mp4, str.mp4, pl.mp4, sp.mp4, spl.mp4, spr.mp4
lambda/upload_url.py       アップロード用URLを発行する Lambda
lambda/assess.py           発音評価（Azure AI Speech）を呼ぶ Lambda
tools/make_native_tts.py   見本音声を Azure の音声合成で作るスクリプト
tools/copy_native_to_site.sh  ネイティブ話者の録音を見本音声としてサイトにコピーするスクリプト
tools/make_native_mac.sh   Mac の音声で全項目の見本音声を作るスクリプト
aws/s3-cors.json           録音保存バケットの CORS 設定
aws/lambda-policy.json     Lambda に付ける権限
```

## GitHub Pages で画面を試す

1. このフォルダの中身を GitHub のリポジトリにアップロードする。
2. リポジトリの Settings → Pages で、Source を「Deploy from a branch」、Branch を `main`、フォルダを `/docs` にして保存する。
3. 数分後に `https://<ユーザー名>.github.io/<リポジトリ名>/` で録音サイトが開く。
4. API_URL が空なのでデモモードで動く。マイクでの録音、品質スコア、見本の読み上げ、スコア画面、STEP 1・STEP 2 は試せる。録音は端末内に残り、ダウンロードできる。AWS への保存と発音の採点は、AWS と Azure を設定してから。
5. 合言葉（TOKENS / TOKEN）や Azure のキーは、このリポジトリに書かないこと。`tools/make_tokens.sh` が作る `tokens-日付.txt` も上げないこと（.gitignore 済み）。

## 画面の流れ

1. トップで話者（S1〜S4）を選ぶ。各カードに進み具合が出る。
2. 1画面に1項目。パターンと単語を表示する。
   - A 文字を見て録音：単語を大きく表示
   - B 音声を聞いて録音：見本音声を再生（`media/audio/<単語>.mp3`）
   - C 発音動画を見て録音：Oxford Phonics World を新しいタブで開き、該当の音を再生してから戻る
   - D 調音動画を見て録音：調音動画を再生（`media/articulation/<音>.mp4`）
3. 「♪ Listen」で見本を聞く（パターンB・C・D。Aは文字だけの条件なので出さない）→ Record → 発音 → Stop →「▶ Play my recording」で自分の録音を聞き直す → Save & next。
   見本は `media/audio/<単語>.mp3` があればそれを再生し、なければブラウザの読み上げ（イギリス英語）で再生する。研究で条件をそろえるなら、全員同じ mp3 を置くのがおすすめ。ボタンを出すパターンは `CONFIG.LISTEN_IN` で変えられる。
   WAV（16bit、モノラル、ノイズ除去なし）で保存。
4. ファイル名は資料の形式どおり「実験番号＋パターン－単語」。例：`1A-stop.wav`。S3では `raw/S1/1A-stop.wav` に入る。
5. 途中でやめても、同じ端末なら続きから再開できる。

API_URL が空のときはデモモードになり、録音は端末内に残ってダウンロードできる。

## 5つのSTEPとアンケート

各話者のカードに STEP 1〜5 とアンケートのボタンがある。ボタンの（ ）は済んだ数／全体の数。

| STEP | 内容 | 項目数 | ファイル名の例 |
| --- | --- | --- | --- |
| STEP 1 | 単語を文字（A）・音声（B）で提示して録音。英語の全音素44語（子音24・母音12・二重母音8）＋子音連結11語＋音節10語＋ヒンディー語3語＋知らない日本語3語 | 142 | `1A-put.wav`、`1B-kal.wav` |
| STEP 2 | 子音連結の11語を、C 唇のアニメーション（正面）・D 舌のアニメーション（横からの断面図）・E 静止画（統制条件）で提示して録音。C・D・E は話者ごとにシャッフル | 33 | `1C-stop.wav`、`1D-spray.wav`、`1E-slide.wav` |
| STEP 3 | 知覚実験（ar）：聞いて選ぶ。録音なし。STEP 4 より先に行う | 32問 | `perception/S1/1P-ar.json` |
| STEP 4 | 文字を出さず、音声のみを聞いて録音。STEP 1 の27語（子音連結・音節・ヒンディー語・日本語）＋「ar」の10語（録音のあと「どの語に聞こえたか」を選ぶ）＋「rのまね」4項目（car・star をイギリス英語とアメリカ英語の見本でまねる）。STEP 3 を終えるまで押せない | 41 | `1L-tsukue.wav`、`1L-cart.wav`、`1L-car-us.wav` |
| STEP 5 | フレーズ（法助動詞＋完了形、A・B）と文（6文）を録音 | 18 | `1A-must-have-bought.wav`、`1S-s01.wav` |
| アンケート | STEP 5 のあとに別枠で回答（言語の背景、英語の使用、自己評価、各STEPの難しさ など16問） | 1 | `survey/S1/1Q-survey.json` |

- ヒンディー語（कल kal、खाना khānā、टमाटर ṭamāṭar）は母語の基準、日本語（つくえ、きって、きゅうり）は初めて聞く語として録る。英語ではないので発音スコアは出さない。見本はヒンディー語・日本語の音声（合成音声なら `tools/make_native_tts.py` で作れる）。
- STEP 3（知覚実験）の内容：Part 1 聞き分け（/ɑː/ と /æ/：cart–cat、heart–hat、park–pack、march–match、barn–ban、harm–ham／/ɑː/ と /ʌ/：cart–cut、heart–hut、bark–buck、barn–bun、march–much）、Part 2 rの有無（car、star、park、farm、arm をイギリス英語とアメリカ英語で）。1問2回まで再生、順番と選択肢の左右は話者ごとにシャッフル、途中で正誤は出さない。
- STEP 5 の文：s01 She must have bought a new car. ／ s02 You should have gone to the station. ／ s03 It could have been a big decision. ／ s04 He might have seen the picture on television. ／ s05 We would have done the test faster. ／ s06 Stop the cart near the park.
- STEP 3（聞き分け）を STEP 4（音声のみで発音）より先にするのは、同じ「ar」の語を先に何度も聞くと練習になり、聞き分けの成績が上がってしまうため。
- STEP 4 の「ar」の語は、どの語に聞こえたか（例：cart／cat／cut）も記録するので、同じ人・同じ語で知覚と発音を比べられる。
- 謝礼の「参加費」は STEP 1〜5 を1段階1,000ルピーとして数える案（アンケートは STEP 5 に含めて扱う）。
- ネイティブ見本（N1）は、英語の単語（44音素の語を含む）・フレーズ・知覚実験の語・STEP 5 の文の97項目を録る（ヒンディー語と日本語は録らない）。

## STEP 2 とプライミング効果の測定

ビデオ（動き）を見ると母音が長くなる効果を測るため、STEP 2 を次のように作っている。

- **条件**：C（唇の動き）・D（舌の動き）・E（動かない図＝統制）。3条件とも同じ単語・同じ見本音声。C・D と E の差が「動きを見たこと」の効果。STEP 1 の A（文字のみ）・B（音声のみ）が、見る前の基準になる。
- **アニメーション**：サイトに組み込んだ模式図（実際のMRIではない）。見本音声の長さに合わせて動かす。ゆっくり再生はしない（遅い見本そのものが母音を長くするため）。
- **順番**：C・D・E を話者ごとにシャッフルして混ぜる（同じ話者なら毎回同じ順番）。`CONFIG.STEP2_SHUFFLE` で切り替え。
- **記録**：録音ごとに `meta/S1/1M-stop-c.json` を保存する。中身は条件、単語、STEP 2 内の順番、見本を再生した回数、最後に見てから録音を始めるまでの時間（ms）、録音の長さ、有声区間の長さ、**母音の長さの推定値**、品質スコア、発音スコア。
- **母音の長さの推定値**：10ms ごとに「十分大きく、ゼロ交差率が低い」区間の最長の連続を母音とみなした目安。スコア画面の「Vowel (ms, est.)」にも出る。論文用の値は Praat で区切って測る。
- **分析の例**：母音の長さ ～ 条件（A・B・C・D・E）＋（1|話者）＋（1|単語）。見てから録音までの時間や再生回数も共変量に入れられる。

## 採点のフィードバックと取り直し

- 録音を止めると、その場で「録音品質スコア」（100点満点）と直し方が出る。80点以上は Good、60〜79点は Check、60点未満は Record again（取り直し推奨）。
- 判定するのは録音の品質：声が入っているか、小さすぎないか、音割れ、周りの雑音、長すぎないか。発音が正しいかどうかは判定しない。
- 「Scores」画面で、話者ごとに全項目の点数・状態・平均点・取り直し件数を一覧できる。「Record again」で、その項目だけ取り直してスコア画面に戻る。
- スコアは録音した端末に保存される。取り直した録音は S3 の同じ名前に上書きされる（バージョニングで前の版も残る）。

## 発音の採点（外部サービス：Azure AI Speech の発音評価）

- 録音を止めると、品質スコアに続いて「Pronunciation」の点数（100点満点）が出る。内訳は Accuracy（正確さ）、Fluency（流暢さ）、Completeness（全部言えたか）。単語ごとの点数と誤りの種類（Mispronunciation＝発音の誤り、Omission＝抜け など）、点数の低い音素も表示する。
- 総合の判定（Good／Check／Record again）は、品質スコアと発音スコアの低いほうで決まる。スコア画面に「Pron.」列と平均点を表示する。
- 仕組み：ブラウザで 16kHz・モノラルの WAV を作り、`lambda/assess.py` に送る。Lambda が Azure の「短い音声用 REST API」に、見本テキスト（単語・フレーズ）と一緒に送り、結果を返す。結果は S3 の `scores/S1/1A-stop.json` にも保存される。Azure のキーはブラウザに出さない。
- 評価の英語は既定でイギリス英語（`LOCALE=en-GB`）。アメリカ英語なら `en-US`。
- 1回の録音は30秒以内（Azure の発音評価の上限）。

### 設定手順

1. Azure ポータルで Speech リソースを作り、キーとリージョンを控える。
2. Lambda をもう1つ作る（Python 3.12、ハンドラ `assess.handler`、タイムアウト30秒）。
   - 環境変数：`BUCKET`、`TOKENS`（録音用と同じ値）、`AZURE_SPEECH_KEY`、`AZURE_SPEECH_REGION`、`LOCALE`
   - 実行ロールに `aws/lambda-policy.json` の権限（`scores/*` への書き込みを含む）を付ける
3. API Gateway に `POST /assess` を追加し、この Lambda につなぐ。
4. `index.html` の `CONFIG.ASSESS_URL` にそのURLを入れる。空のままなら発音の採点は出ない。

### 注意

- 録音が Microsoft（Azure）にも送られるため、同意書に「発音評価のために外部サービス（Microsoft Azure）で音声を処理すること」を書き、4名（未成年は親）の同意を得てから使う。
- 自動採点はネイティブ話者の発音を基準にした目安で、インド英語の特徴も「誤り」として低く出ることがある。研究での判定は研究者が録音を聞いて確認する。
- 料金は録音1回ごとにかかる（取り直しも含む）。Azure の料金ページで確認すること。

## 準備するもの

- **録音順**：`index.html` の `TRIALS` を Excel の順番に並べ替える。Japanese、/s/、/t/ のセットの単語も追加する。
- **実験番号**：`SPEAKERS` の `exp` を Excel の番号にする（初期値 1〜4）。
- **パターンBの見本音声**：Quizlet の音声は使えないので、自分で録音した見本音声を mp3 で用意する。
- **パターンDの調音動画**：USB の「Hayami Lab Experiment → Video」の動画を、音ごとに名前を付けて mp4 で置く。研究室に公開・配信の権利があるか確認すること。
- **パターンC**：Oxford Phonics World の動画はリンクで開くだけにする。ダウンロード、埋め込み、再配布はしない。

## AWS の設定手順（サイトは GitHub Pages のまま）

サイトは GitHub Pages で配信し、AWS には録音の保存先だけを置く。リージョンはすべて東京（ap-northeast-1）。

1. **録音保存用の S3 バケット**（例：`voice-exp-recordings-kondo`）を作る。
   - パブリックアクセスをすべてブロック：オン。バージョニング：有効。デフォルト暗号化：SSE-S3
   - 「アクセス許可」→「CORS」に `aws/s3-cors.json` を貼り、（サイトのドメイン `https://erik1979-dreamgirls.github.io` は記入済み）
2. **Lambda 関数 `voice-upload-url`** を作る（Python 3.12、「基本的な Lambda アクセス権限で新しいロールを作成」）。
   - コードエディタでファイル名を `upload_url.py` にして `lambda/upload_url.py` の中身を貼り、Deploy
   - 「ランタイム設定」→ ハンドラを `upload_url.handler` にする
   - 「設定」→「環境変数」：`BUCKET`＝手順1のバケット名、`TOKENS`＝1人1つの合言葉（`bash tools/make_tokens.sh S1 S2 S3 S4 N1` を実行して出た `S1=…,S2=…` の1行をそのまま貼る）。参加者を増やすときは、この1行に `S5=…` などを足すだけでよい（コードの変更は不要）
   - 「設定」→「アクセス権限」→ 実行ロールを開き、インラインポリシーとして `aws/lambda-policy.json` を追加（`YOUR-RECORDINGS-BUCKET` をバケット名に）
3. **API Gateway（HTTP API）** を作る。統合＝手順2の Lambda、ルート＝`POST /upload-url`、ステージ＝`$default`（自動デプロイ）。
   - CORS：Allow origin `https://erik1979-dreamgirls.github.io`、Allow methods `POST`、Allow headers `content-type`
   - 表示される「呼び出し URL」を控える
4. **（任意）発音評価**：Lambda `voice-assess` を同じ手順で作る（`lambda/assess.py`、ハンドラ `assess.handler`、タイムアウト30秒）。環境変数は `BUCKET`、`TOKENS`（手順2と同じ値）、`AZURE_SPEECH_KEY`、`AZURE_SPEECH_REGION`。同じ API に `POST /assess` を追加する。
5. **サイトの設定**：`docs/index.html` の `CONFIG.API_URL` に `<呼び出し URL>/upload-url`、使う場合は `CONFIG.ASSESS_URL` に `<呼び出し URL>/assess` を入れ、commit・push する。TOKEN と Azure のキーはコードに書かない。
6. **参加者に送るリンク**：`make_tokens.sh` が出した一人ひとりのリンク（`…/voice-experiment/?t=<その人の合言葉>&s=S1`）を本人だけに送る。一度そのリンクから開けば、端末が合言葉と番号を覚えるので、次からはアドレスだけで開ける
7. **動作確認**：そのリンクで1語録音し、S3 の `raw/S1/`（録音）と `meta/S1/`（記録）にファイルができるか確かめる。インドの家族のスマホ（Android の Chrome、iPhone の Safari）でも試す。
8. **費用の見張り**：Billing →「Budgets」で月 $5 の予算アラートを設定する。録音は4人で数GB程度。
9. **終わったら**：Lambda の `TOKENS` を消すか別の値に変えて、リンクを無効にする。1人だけ止めたいときは、その人の `S?=…` だけを書き換える。

## 録音のしかた（現地の取りまとめ役への説明用）

- 2人1組（話者と補助）で行う。補助が見本を再生し、話者が単語を言う。
- 静かな部屋で、スマホを口から20〜30cm離す。
- 見本の再生が終わってから Record を押す（見本の音が録音に入らないように）。

## 見本音声をすぐ入れる（Mac の音声で作る）

Mac なら、ターミナルで `bash tools/make_native_mac.sh` を実行するだけで、全項目の見本音声（イギリス英語 Daniel、アメリカ英語 Samantha、ヒンディー語 Lekha、日本語 Kyoko）が `media/audio/` と `media/audio-us/` に WAV で作られる。GitHub Desktop なら「Repository」→「Open in Terminal」で開き、実行後に Commit → Push する。合成音声なので、ネイティブ話者（N1）の録音ができたら同じ名前のファイルで置き換える。

## ネイティブの見本音声

「♪ Listen」で流れる見本は、`media/audio/<語彙>.wav` → `.mp3` → ブラウザの読み上げ、の順で探して再生する。ネイティブの見本は次のどちらかで用意する。

### 方法1：ネイティブ話者に録音サイトで録ってもらう（研究におすすめ）

1. トップ画面の下の「Model voice · native speaker」にある N1 のカードから録音する。ネイティブ話者に渡すときは、リンク `https://<サイトのドメイン>/?t=<TOKEN>&s=N1` を使うと、N1 のカードだけが出る。
2. 27の語彙を1回ずつ録音する。品質スコアと発音スコアも出るので、取り直しもできる。録音は `raw/N1/0N-stop.wav` のように保存される。
3. 録り終えたら、`bash tools/copy_native_to_site.sh <録音用バケット> <サイト用バケット>` で、サイトの `media/audio/stop.wav` などにコピーする。CloudFront で `/media/audio/*` を無効化する。
4. ネイティブ話者にも同意書（録音、公開、外部サービスでの処理）と謝礼が必要。

### 方法2：Azure の音声合成で作る（すぐ用意できる代わりの方法）

1. `AZURE_SPEECH_KEY` と `AZURE_SPEECH_REGION` を設定し、`python3 tools/make_native_tts.py` を実行する。
2. `docs/media/audio/` に `stop.mp3` などができるので、サイト用バケットの `media/audio/` にアップロードする。
3. 合成音声なので、公開ページでは「合成音声（Azure Neural TTS, en-GB）」と明記する。

両方ある場合は、ネイティブ話者の録音（.wav）が優先される。

## 日本語版（日本語学習者用）

日本語版は別のリポジトリ `voice-experiment-ja` にあります（https://erik1979-dreamgirls.github.io/voice-experiment-ja/）。録音の保存先（AWS の Lambda）は英語版と共通で、話者 J1〜J8・JN と locale=ja-JP の発音評価に対応しています。

## ベーシック28回（Day 1〜28）とアドバンス7回（2027年度、Day 29〜35）の構成（1回60分以内・1,000円）

- **ベーシック**（2026年12月〜2027年1月、28回）：セット1（音と語、Day 1〜14）とセット2（子音と強勢、Day 15〜28）。各セットは実験13回＋アンケート1回。参考にした教材の水準は English Pronunciation in Use Intermediate。
- **アドバンス**（2027年度、7回、2027-05-10 から1日1回。日数と開始日は `FY_PLAN`・`FY_START` で変えられる）：つながった話し方の規則を学習 → 推論。比較課題は Day 29・31・33・35、作り語は Day 29・34
- **学習 → 推論**：規則ごとに、見本を聞いてまねる実在の語（学習、`1B-family-fy1`）のすぐあとに、見本なしで読む新しい語（推論、`1A-camera-fy1i`）を置く。推論の語と作り語の音声は作らない。
- **負担**：1項目あたりの時間（語14〜22秒、絵の描写95秒、聞き分け8秒、聞き比べ13秒、講座8分、動画3分、アンケート15分、休憩と準備5分）で見積もり、どの回も約60分以内（40〜62分）に収めた。テストは「中心（語・まねる・文）」と「後半（句・会話・絵）」に分け、事後テストの後半は翌日の転移テストと同じ回に置く。
- 1人あたり：ベーシック 録音2720、アドバンス 録音606。1回の録音は約120以下（語を減らして調整）。謝礼は1回1,000円

| 回 | 内容 | 録音 | 聞き分け・聞き比べ |
| --- | --- | --- | --- |
| 1 | Basic · Set 1 · Pre-test · Words | 183 | ― |
| 2 | Basic · Set 1 · Pre-test · Listening and imitation | 113 | 94 |
| 3 | Basic · Set 1 · Animations, passage and pictures | 155 | ― |
| 4 | Basic · Set 1 · Lesson 1 and practice | 106 | 46 |
| 5 | Basic · Set 1 · Lesson 2 and practice | 68 | 74 |
| 6 | Basic · Set 1 · Lesson 3 and practice | 77 | 74 |
| 7 | Basic · Set 1 · Lesson 4 and practice | 106 | 46 |
| 8 | Basic · Set 1 · Lesson 5 and practice | 86 | 74 |
| 9 | Basic · Set 1 · Lesson 6 and practice | 70 | 74 |
| 10 | Basic · Set 1 · Lesson 7 and practice | 115 | 46 |
| 11 | Basic · Set 1 · Post-test | 136 | 66 |
| 12 | Basic · Set 1 · Post-test part 2 and transfer test | 137 | 82 |
| 13 | Basic · Set 1 · Retention test (3+ days after Day 11) | 115 | 94 |
| 14 | Basic · Set 1 · Survey and picture talk | 54 | 56 |
| 15 | Basic · Set 2 · Pre-test · Words, passage and pictures | 147 | ― |
| 16 | Basic · Set 2 · Pre-test · Listening and imitation | 114 | 106 |
| 17 | Basic · Set 2 · Lesson 8 · v and w | 53 | 42 |
| 18 | Basic · Set 2 · Lesson 9 · th | 124 | 44 |
| 19 | Basic · Set 2 · Lesson 10 · s, sh, z, j and the sound in 'measure' | 63 | 54 |
| 20 | Basic · Set 2 · Lesson 11 · p, t, k: a puff of air | 62 | 48 |
| 21 | Basic · Set 2 · Lesson 12 · Vowels: heard, full, bed, day, go | 133 | 48 |
| 22 | Basic · Set 2 · Lesson 13 · Stress, weak forms and intonation | 76 | 48 |
| 23 | Basic · Set 2 · Review of Lessons 8–13 | 53 | 106 |
| 24 | Basic · Set 2 · Post-test | 145 | 70 |
| 25 | Basic · Set 2 · Post-test part 2 and transfer test | 85 | 90 |
| 26 | Basic · Set 2 · Retention test (3+ days after Day 24) | 133 | 88 |
| 27 | Basic · Set 2 · Final test (Set 1 and Set 2) | 143 | 66 |
| 28 | Basic · Set 2 · Survey and picture talk | 94 | 12 |
| 29 | Advanced · Session 1 · lost syllables and weak vowels (from 2027-05-10) | 159 | 54 |
| 30 | Advanced · Session 2 · syllables without a vowel and sounds left out (from 2027-08-09) | 127 | 80 |
| 31 | Advanced · Session 3 · joining words and stress that moves (from 2027-11-08) | 128 | 80 |
| 32 | Advanced · Session 4 · Review and final test (from 2028-01-17) | 114 | 24 |

- **1人ずつ専用の画面**：参加者にはそれぞれ自分のリンクを送る（例：`…/voice-experiment/?s=S2&t=<トークン>`）。画面にはその人の28回だけが出る。`s` がないときは S1。
- **f・v・b・p・r・l・n・m の聞き分け**（27ペア＝54問、答えは見せない）：Day 12 と Day 25 で全問（2時点の比較）、Day 22 と Day 28 で12問ずつ。比較課題の共通5語に出る音。
- **4条件の比較**（Day 1・4・7・10・11・13・15・18・21・24・26・27 と2027年度の5回、計17時点の最初）：同じ19語（airplane・banana・refrigerator・headphones・suitcase・sweater・train・turtle・mouse・lake・house・castle・fan・van・pen・ring・lamp・moon・nose）を、G 絵のみ → A 文字のみ → L 音声のみ → B 文字＋音声 の順に録音する。ファイル名は `1G-police-pr4`、2027年度は `1G-police-pry1` など。　順番は回ごとに交互：Day 1・7・11・15・21・26 と2027年度の第1・5回は「文字→音声→文字＋音声→絵」、Day 4・10・13・18・24・27 と2027年度の第3・7回は「絵→文字→音声→文字＋音声」（各録音のメタ情報 probe_order に記録）。
- **句動詞・コロケーション**：16（pick up、turn off、make a decision、take a photo など）を Day 3（事前）・11（事後）・13（保持）・27（最終）で読み、Day 5・6・8・9 で8つずつ聞いてまねる。練習しない8つ（take off、look after、do homework など）は Day 12 の転移テストだけ。
- **イントネーションが出やすい会話の一言**：12文（Can you pick me up at six? / Where did you find out? / You're coming back tomorrow, aren't you? など）。画面には型を出さず「友だちに話すように」とだけ出す。テストの日は文字を見て読み（`1S-i01-post`）、練習日は聞いてまねる（6文ずつ）。聞き比べに句動詞の強勢（pick it UP と PICK it up）の4問を追加。
- **聞く速さ**：見本の音声と読み上げは「🐢 Slow」で0.8倍（音の高さは変えない）にできる（はじめは on）。文章は短く区切り直した（The North Wind and the Sun は15、文章Bは12）。英語の説明は10語前後に短くした。聞き分けは答えてから次の問題まで1秒、聞き比べの A と B の間は1.3秒あける。見本音声は1分135語で作る（`RATE=120 ./tools/make_native_mac.sh` で変えられる）。区切りを変えた文章と説明の音声は `FORCE=1 ./tools/make_native_mac.sh` で作り直す。
- **上に戻る**：どの画面もいちばん下に「↑ Back to top · 上に戻る」ボタンがある。
- **付属の動画**：「聞こえのしくみ」（6場面）、「調音のまとめ」（8場面、ヒンディー語との違いを含む）、「強勢・リズム・イントネーション」（5場面）。アニメーション・字幕・読み上げで再生し、動画ファイルは使わない。回の中に組み込み（最後の場面まで見ると「続きへ」が押せる）、テストより前には入れない：Day 4（講座1の前・聞こえ）、Day 8（講座5の前・強勢とイントネーション）、Day 14 の最後（調音）、Day 17（講座8の前・調音）、Day 23 の最初（強勢とイントネーション）、Day 28 の最後（聞こえ）、2027年度第1回・第3回の最後。ホームの下と休憩画面からはいつでも見られる。見たことは `video_<話者>_<回>_<動画>` に記録する。
- **アンケート**：Day 14 は約55項目（背景・英語の使用・態度・音ごとの自己評価・サイトの使いやすさ）、Day 28 は約60項目（講座1〜13の評価・課題ごとの役立ち度・気づき）、2027年度第5回は約50項目（使用・態度・自己評価・役立ち度）。
- **つづりから発音を推し量る**：音の対立とつづりの規則の組み立ては市販の発音教材（Pronunciation in Use など）の考え方を参考にし、語と説明はこの研究のために選び直した（教材の語のリスト・例文・図は使っていない）。規則は19（接頭辞 un-・dis-・re-、語尾で変わる母音、-tion・-sion の読み分け、語と語の間で変わる音、文字A、文字U、子音の連続、-ed と -s、S・C・X、黙字のL、wr-・rh-、英国式のR、音のつながり、強勢を動かす語尾 -ion・-ic・-ity・-ian、強勢を動かさない語尾 -able・-ful・-ness・-ment・-er、自分に強勢がくる語尾 -ee・-eer・-ese、複合語の強勢、語尾の子音、対比の強勢）。強勢の規則は Day 8・9、語尾の子音は Day 10、対比の強勢・接頭辞・母音の変化はユニット6（Day 22）、-tion・-sion はユニット3（Day 19）、語と語の間の音はユニット4（Day 20）。練習では実在の語を聞いて規則を学ぶ（Day 5・6・8・9 は母音の対20語をこの練習に置き換え、Day 19〜22 のユニットに追加）。規則は各ブロックの最初の項目で「Spelling rule · つづりの規則」として表示。
- **作り語の読みテスト**：plade / plad、brude / brud、flise / flice、dalk、wrop、darp、tamporic、velidation、plontee、glipstand 、glavision、flostion、unblave など34語（強勢・接頭辞・-tion/-sion の規則を含む）。音声は作らず、一度も聞かせない。Day 2・12・16・25・28 と2027年度第1・5回に同じ24語を読む（`1A-plade-g2`）。規則を新しい語に当てはめられるか（推論）を、期待される発音（ipa）と比べて採点する。
- **例**：新しい種類の課題（絵の命名・絵の描写・英語の説明・ヒンディー語）の最初の項目に、答え方の例を開いた状態で出す（例の語は apple・cow・dog・water・bus stop で、課題には出てこない）。2問目以降は「Example · 例」を押すと開く。
- **休憩**：その日の課題が半分終わったところで、呼吸とストレッチのアニメーションの休憩画面（2分、1分たつと続けられる）を1回出す。休憩の長さは端末に記録する（`break_<話者>_<回>`）。
- **その日のふり返り**：各回の最後に、録音の数・録音の質の平均・聞き分けの正答率（Day 2 との比較）を出す。テストの日も項目ごとの答えは見せない。
- **意味から言う課題**（Day 2・16・28・33 の最初）：同じ19語を、R 英語の定義を聞いて（`1R-airplane-mn2`、音声 `media/audio/def-airplane.wav`）、H ヒンディー語を見て（`1H-police-mn2`）英語で言う。ヒンディー語訳は実施前に取りまとめ役に確認してもらう。
- **カタカナの外来語**（STEP 1・4）：カラオケ・ブロッコリー・バナナ・レストラン・トイレ・スニーカー・オーストラリア・ナース。日本語の声（Kyoko）で見本を作る。
- Lambda のファイル名チェックは `[ABCDEGHLNRS]`（G = 絵、R = 定義、H = ヒンディー語）。
- **絵の命名・描写**：絵はこのサイトのために描いたもので、文字は入れない。描写は30秒の準備のあと最大45秒（45秒で自動的に止まる）。ファイル名は `1G-pic-hat-post`、`1G-scene-kitchen-post` など。Azure の評価はしない。
- **転移テスト**（Day 12・25）：練習していない新しい語・文・絵・場面で、学んだことが広がるかを見る。
- **アンケート**：Day 14 は `survey/S1/1Q-survey.json`、Day 28 は `1Q-survey2.json`。講座ごとの役立ち度、絵の課題の難しさ、1回にかかった時間などを聞く。
- `lambda/upload_url.py` と `lambda/assess.py` を更新してから AWS に上げ直す。


## 研究者用ページ（docs/researcher.html）

録音・聞き取りの答え・アンケートを、AWS にログインせずにホームページから見るためのページ。参加者用ページからはリンクしない。アドレスは `https://erik1979-dreamgirls.github.io/voice-experiment/researcher.html`。

1. 研究者用の合言葉を作る：ターミナルで `openssl rand -hex 16 | pbcopy`（画面に出さずにコピー）。参加者の合言葉とは別にする
2. Lambda `voice-researcher` を作る（Python 3.12）：`lambda/researcher.py` を `lambda_function.py` に貼って Deploy。環境変数 `BUCKET`、`ADMIN_TOKEN`（1の合言葉）
3. 実行ロールにインラインポリシー `aws/researcher-policy.json`（一覧と読み出しだけ。消す・書き換えるは不可）
4. API Gateway `voice-api` のルートに `POST /researcher` を追加し、統合先を `voice-researcher` にする（CORS は設定済みのものがそのまま効く）
5. S3 の CORS の AllowedMethods を `["PUT", "GET"]` にする（`aws/s3-cors.json`）。GET はアンケートや答えの中身を表示するため
6. `researcher.html` を開き、研究者用の合言葉を入れる。合言葉はタブを閉じると消える

## 日本語版の参加申し込みページ（2026-12）

- ページ：`voice-experiment-ja/docs/apply.html`（`https://erik1979-dreamgirls.github.io/voice-experiment-ja/apply.html`）。録音の体験（保存・送信しない）と、申し込みフォーム（大学名・所属・氏名・年齢・性別・メール・同意）。
- 送信先：API Gateway `POST /apply` → Lambda `voice-apply`（`lambda/apply.py`）→ S3 `applications/日時-乱数.json`。
  - 環境変数：`BUCKET`（必須）、`ALLOWED_ORIGIN`（省略可、既定 `https://erik1979-dreamgirls.github.io`）。
  - 権限：`aws/apply-policy.json`（`applications/` への書き込みだけ）。
  - だれでも送れる窓口なので、入力の確認・送信元（Origin）の確認・見えない欄による機械送信よけ・4KB の上限を入れている。API Gateway のステージでルートごとの流量制限（例：レート 1、バースト 5）をかけるとさらに安全。
- 見る：研究者ページの「日本語版の参加申し込み」→「申し込みを読み込む」→「CSV をダウンロード」。`voice-researcher` を新しい `lambda/researcher.py` に貼り替えること（`applications` の読み出しを追加）。
- CSV から参加者リンク：参加が決まった人の行だけ残して `python3 tools/make_ja_links.py applications-日付.csv --start 1`。
- 個人情報：CSV と roster は GitHub のフォルダに入れない。研究の終了後、S3 の `applications/` を削除する。

## 30回の構成（2026-12-11）

謝金の予算（115,000円、海外送金の手数料 約10,000円）に合わせ、謝金は Day 1–26（1人 26,000円 × 4人 = 104,000円）、Day 27–30 は任意（謝金なし）。

| レベル | 回 | 内容 |
|---|---|---|
| Basic | Day 1–10 | 事前（1–3）、Lesson 1–7（2つずつ）、**Syllables 1（Lesson 14：音節の数え方）**、事後（8–9）、保持＋アンケート1（10） |
| Intermediate | Day 11–20 | 事前（11–12）、Lesson 8–13（2つずつ）、**Syllables 2（Lesson 15：子音の重なり）**＋復習（16）、事後（17–18）、保持（19）、総合テスト＋アンケート2（20） |
| Advanced | Day 21–30 | 事前（21）、**Syllables 3（Lesson 16：消える音節・弱い母音）**（22）、23–24、事後（25）、最終テスト＋アンケート3（26）、任意 27–30（ルールの復習・追加練習1〜3） |

- 中身は旧 Day 1–35 を `PLAN30`（docs/index.html）で組み合わせている。ファイル名は旧番号のまま（例：新 Day 11 の比較課題は `pr15`）。
- 2つの回をまとめた日は、比較課題（pr）と意味の課題（mn）をその日の最初に置く。
- 音節の練習の録音：`syl1`・`syl2`・`syl3`、任意の練習：`xp1`・`xp2`・`xp3`。
