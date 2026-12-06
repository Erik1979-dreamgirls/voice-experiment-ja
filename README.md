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
5. 合言葉（TOKEN）や Azure のキーは、このリポジトリに書かないこと。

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
   - 環境変数：`BUCKET`、`TOKEN`（録音用と同じ）、`AZURE_SPEECH_KEY`、`AZURE_SPEECH_REGION`、`LOCALE`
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

## AWS の設定手順

1. **録音保存用バケット**（例：`voice-exp-recordings`）を作る。
   - パブリックアクセスのブロック：すべてオン
   - デフォルト暗号化：オン、バージョニング：オン（撮り直しても前の録音が残る）
   - CORS：`aws/s3-cors.json`（`YOUR-SITE-DOMAIN` を差し替え）
2. **Lambda** を作る（Python 3.12、ハンドラ `upload_url.handler`）。
   - 環境変数：`BUCKET`＝録音保存用バケット名、`TOKEN`＝長いランダムな文字列
   - 実行ロールに `aws/lambda-policy.json` の権限を付ける
3. **API Gateway（HTTP API）**：`POST /upload-url` を Lambda につなぐ。CORS でサイトのドメインだけ許可（メソッド POST、ヘッダー content-type）。
4. **サイト配信**：サイト用バケットに `docs/` の中身を置き、CloudFront（OAC）で HTTPS 配信する。
5. `index.html` の `CONFIG.API_URL` に手順3のURLを入れて、もう一度アップロードする。
6. 現地の取りまとめ役に渡すリンク：`https://<サイトのドメイン>/?t=<TOKEN>`
7. 本番前に、協力者の家族のスマホ（iPhone の Safari、Android の Chrome）で、マイク許可・録音・保存ができるか試す。
8. 録音が終わったら、TOKEN を変えてリンクを無効にする。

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

- 公開先：`docs/ja/index.html` → https://erik1979-dreamgirls.github.io/voice-experiment/ja/
- 話者：学習者 J1〜J4（実験番号 11〜14）。人数を増やすときは `docs/ja/index.html` の `SPEAKERS` に行を足す（Lambda は J1〜J8 まで受け付ける）。日本語の見本の録音は `?s=JN`。
- 項目（1人あたり）：STEP 1 単語84（母音10・子音20・特殊拍6・アクセント6 × 文字/音声）、STEP 2 アニメーション30（促音・長母音・撥音10語 × C/D/E）、STEP 3 知覚26問（長短・促音・アクセント）、STEP 4 音声のみ27、STEP 5 句と文18、アンケート17問。
- 見本音声：Mac で `bash tools/make_native_mac_ja.sh`（Kyoko、71ファイル、`docs/ja/media/audio/`）。
- 発音評価：同じ assess Lambda が `locale=ja-JP` を受けて Azure の日本語評価を使う。日本語では音素ごとの点が返らないことがある。
- 英語版と日本語版は同じ URL のドメインなので、端末に残る記録は話者コード（S1〜／J1〜）で分けている。
