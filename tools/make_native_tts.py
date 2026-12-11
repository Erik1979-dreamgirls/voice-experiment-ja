"""見本音声を Azure の音声合成（イギリス英語の声）で作るスクリプト

使い方（パソコンで1回だけ実行）:
  1. Python 3 を用意する（追加のライブラリは不要）
  2. 環境変数を設定する
       AZURE_SPEECH_KEY     : Azure Speech リソースのキー（発音評価と同じもの）
       AZURE_SPEECH_REGION  : リージョン（例：japaneast）
  3. voice-site フォルダで実行する
       python3 tools/make_native_tts.py
  4. docs/media/audio/ に stop.mp3、must-have-bought.mp3 など、
     docs/media/audio-us/ に car.mp3 など（アメリカ英語、STEP 3 用）ができる。
     これらを S3 のサイト用バケットの media/ にアップロードする。

注意：合成音声であり、実在のネイティブ話者の録音ではない。
公開ページでは「合成音声（Azure Neural TTS）」と明記すること。
"""
import os
import re
import sys
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

VOICE = "en-GB-SoniaNeural"  # イギリス英語の女性の声。男性なら en-GB-RyanNeural など
RATE = "-10%"                # 少しゆっくり

ITEMS = [
    # 英語の全音素（44音素の代表単語）
    "put", "bad", "tea", "dog", "key", "get", "chin", "jam", "fan", "van", "thin", "this",
    "sun", "zoo", "ship", "vision", "hat", "man", "net", "sing", "leg", "red", "yes", "wet",
    "bee", "sit", "ten", "cat", "father", "hot", "saw", "book", "too", "cup", "bird", "about",
    "day", "my", "boy", "go", "now", "near", "hair", "pure",
    # 子音連結
    "stamp", "stop", "test", "fast", "string", "strong",
    "spoon", "slide", "plate", "splash", "spray",
    # 音節
    "competition", "information", "education", "station",
    "decision", "television", "picture", "future", "possible", "comfortable", "curious", "glamorous", "colorful",
    # モダリティ
    "must have bought", "must have been", "should have gone",
    "could have been", "might have seen", "would have done",
    "will go", "won't go", "may come", "may not come", "can't come", "mustn't run",
    "last night", "next day", "ten boys", "an apple",
    "photograph", "photography", "photographic", "economy", "economic",
    # STEP 4 知覚実験（ar）
    "cart", "heart", "park", "pack", "march", "match", "barn", "ban",
    "harm", "ham", "cut", "hut", "bark", "buck", "bun", "much",  # cat・hat は上の音素の語と共通
    "car", "star", "farm", "arm",
    # STEP 3 の /iː/–/ɪ/ と /ɔː/–/ɒ/（sit は上の音素の語と共通）
    "sheep", "ship", "seat", "feel", "fill", "heel", "hill", "beat", "bit",
    "caught", "cot", "stalk", "stock", "caller", "collar", "dawn", "don", "taught", "tot",
]
# STEP 4 の「rの有無」用：アメリカ英語（rを発音する）の声で作る語
US_VOICE = "en-US-JennyNeural"
US_ITEMS = ["car", "star", "park", "farm", "arm"]
# STEP 1・3 のヒンディー語と日本語：[ファイル名, 読ませる文字, 声, 言語]
OTHER_ITEMS = [
    ("kal", "कल", "hi-IN-SwaraNeural", "hi-IN"),
    ("khana", "खाना", "hi-IN-SwaraNeural", "hi-IN"),
    ("tamatar", "टमाटर", "hi-IN-SwaraNeural", "hi-IN"),
    ("tsukue", "つくえ", "ja-JP-NanamiNeural", "ja-JP"),
    ("kitte", "きって", "ja-JP-NanamiNeural", "ja-JP"),
    ("kyuuri", "きゅうり", "ja-JP-NanamiNeural", "ja-JP"),
]


def slug(w):
    return re.sub(r"[^a-z]+", "-", w.lower()).strip("-")


def main():
    key = os.environ.get("AZURE_SPEECH_KEY")
    region = os.environ.get("AZURE_SPEECH_REGION")
    if not key or not region:
        sys.exit("AZURE_SPEECH_KEY と AZURE_SPEECH_REGION を設定してください。")
    out_dir = os.path.join("docs", "media", "audio")
    os.makedirs(out_dir, exist_ok=True)
    url = f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"

    jobs = [(slug(item), item, VOICE, "en-GB", out_dir) for item in ITEMS]
    us_dir = os.path.join("docs", "media", "audio-us")
    os.makedirs(us_dir, exist_ok=True)
    jobs += [(slug(item), item, US_VOICE, "en-US", us_dir) for item in US_ITEMS]
    jobs += [(name, text, voice, lang, out_dir) for name, text, voice, lang in OTHER_ITEMS]

    for name, item, voice, lang, folder in jobs:
        path = os.path.join(folder, name + ".mp3")
        if os.path.exists(path):
            print("skip (already exists):", path)
            continue
        ssml = (
            f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{lang}">'
            f'<voice name="{voice}"><prosody rate="{RATE}">{escape(item)}</prosody></voice></speak>'
        )
        req = urllib.request.Request(
            url,
            data=ssml.encode("utf-8"),
            method="POST",
            headers={
                "Ocp-Apim-Subscription-Key": key,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": "audio-24khz-96kbitrate-mono-mp3",
                "User-Agent": "voice-experiment-site",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
                f.write(r.read())
            print("made:", path)
        except urllib.error.HTTPError as e:
            print("failed:", item, e.code, e.read()[:200])


if __name__ == "__main__":
    main()
