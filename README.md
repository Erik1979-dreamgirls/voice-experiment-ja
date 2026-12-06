# Japanese Voice Experiment（日本語学習者の音声録音サイト）

研究者：近藤恵理。日本語学習者が、ブラウザで日本語の単語・句・文を録音するサイトです。

## 公開（GitHub Pages）
1. このフォルダの中身を、新しいリポジトリ（例：`voice-experiment-ja`）に入れてコミット・プッシュする。
2. GitHub のリポジトリで Settings → Pages → Branch を **main**、フォルダを **/docs** にして Save。
3. 1〜2分後に https://erik1979-dreamgirls.github.io/voice-experiment-ja/ で開ける（リポジトリ名がURLになる）。

## 見本音声
Mac で `bash tools/make_native_mac_ja.sh` を実行すると、Kyoko の声で `docs/media/audio/` に71ファイルができる。日本語母語話者の録音（`?s=JN`）ができたら、同じ名前で置き換える。

## 項目（1人あたり）
STEP 1 単語84（母音10・子音20・特殊拍6・アクセント6 × 文字/音声）、STEP 2 アニメーション30（促音・長母音・撥音10語 × C/D/E）、STEP 3 知覚26問（長短・促音・アクセント）、STEP 4 音声のみ27、STEP 5 句と文18、アンケート17問。

## 録音の保存（AWS）
英語版と同じ AWS の Lambda（`lambda/`）を使える。`docs/index.html` の `CONFIG.API_URL`（と発音評価を使うなら `ASSESS_URL`）に URL を入れる。Lambda は話者 J1〜J8・JN と、`locale=ja-JP` の発音評価に対応している。S3 の CORS（`aws/s3-cors.json`）に新しいサイトのドメインを足すこと。
合言葉（TOKEN）や Azure のキーはこのリポジトリに入れない。
