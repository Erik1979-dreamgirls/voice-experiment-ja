# Japanese Voice Experiment（日本語学習者の音声録音サイト）

研究者：近藤恵理。日本語学習者が、ブラウザで日本語の単語・句・文を録音するサイトです。

## 公開（GitHub Pages）
1. このフォルダの中身を、新しいリポジトリ（例：`voice-experiment-ja`）に入れてコミット・プッシュする。
2. GitHub のリポジトリで Settings → Pages → Branch を **main**、フォルダを **/docs** にして Save。
3. 1〜2分後に https://erik1979-dreamgirls.github.io/voice-experiment-ja/ で開ける（リポジトリ名がURLになる）。

## 見本音声
Mac で `bash tools/make_native_mac_ja.sh` を実行すると、Kyoko の声で `docs/media/audio/` に71ファイルができる。日本語母語話者の録音（`?s=JN`）ができたら、同じ名前で置き換える。

## 項目（1人あたり）
STEP 1 単語84（母音10・子音20・特殊拍6・アクセント6 × 文字/音声）、STEP 2 アニメーション30（促音・長母音・撥音10語 × C/D/E）、STEP 3 知覚26問（長短・促音・アクセント）、STEP 3+ 発音練習16語（アドバイスつき）、STEP 4 音声のみ27、STEP 5 句と文18、アンケート17問。

## STEP 3+ 発音練習（アドバイスつき）
STEP 3 のあとに開けるようになる（`?test=1` ではいつでも開ける）。全員同じ16語（長短4・促音6・アクセント6）を「見本を聞く → 録音 → アドバイス → やり直し」で練習する。1語3回まで、毎回の録音を `11F-yuki-a1.wav`、`-a2`、`-a3` として保存し、測った値は `11M-yuki-f-1.json` に保存する。
- 判定は端末の中で行う。長短＝いちばん長い母音がほかの母音の何倍か、促音＝語の中の無音が1拍の何倍か、アクセント＝1拍目から2拍目への声の高さの変化（半音）。
- `media/audio/<id>.wav` に見本があれば見本の値と比べ、なければ `PRAC` の目安と比べる。見本の16語はネイティブ見本（`?s=JN`）の項目に入っている。
- `PRAC` の目安は仮の値。母語話者の録音が集まったら調整すること。
- `ASSESS_URL` を入れると、Azure の発音スコアも同じ画面に出る（試行ごとに `scores/<話者>/11F-yuki-a1.json`）。
- Lambda（`upload_url.py`・`assess.py`）のファイル名の規則に F（と、STEP 6・上級3で使っている R・G・H）を足したので、Lambda を更新すること。

## 録音の保存（AWS）
今は AWS につないでいない（`CONFIG.API_URL` が空）。録音は端末に残り、画面下の一覧からダウンロードする。ページを閉じたり再読み込みしたりすると一覧が消えるので、その前にダウンロードすること。

つなぐときは：
英語版と同じ AWS の Lambda（`lambda/`）を使える。`docs/index.html` の `CONFIG.API_URL`（と発音評価を使うなら `ASSESS_URL`）に URL を入れる。Lambda は話者 J1〜J8・JN と、`locale=ja-JP` の発音評価に対応している。S3 の CORS（`aws/s3-cors.json`）に新しいサイトのドメインを足すこと。
合言葉（TOKEN）や Azure のキーはこのリポジトリに入れない。
