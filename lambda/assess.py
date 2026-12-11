"""録音サイト用：Azure AI Speech の発音評価（Pronunciation Assessment）を呼ぶ Lambda（Python 3.12）

ブラウザから 16kHz・モノラルの WAV（base64）と見本テキストを受け取り、
Azure の「短い音声用 REST API」に送って発音スコアを返す。
結果は S3 の scores/<話者>/<ファイル名>.json にも保存する。

環境変数
  BUCKET               : 録音を保存する非公開バケット名
  TOKENS               : 1人1つの合言葉（録音用の Lambda と同じ値）。例：S1=合言葉1,S2=合言葉2
  TOKEN                : 全員共通の合言葉（TOKENS を使うときは空でよい）
  AZURE_SPEECH_KEY     : Azure Speech リソースのキー
  AZURE_SPEECH_REGION  : Azure Speech リソースのリージョン（例：japaneast）
  LOCALE               : 既定の評価言語（既定 en-GB）。日本語版はブラウザが locale=ja-JP を送る
タイムアウトは 30 秒に設定すること。
"""
import base64
import hmac
import json
import os
import re
import urllib.error
import urllib.request

import boto3

s3 = boto3.client("s3")
BUCKET = os.environ["BUCKET"]
TOKEN = os.environ.get("TOKEN", "")
AZ_KEY = os.environ["AZURE_SPEECH_KEY"]
AZ_REGION = os.environ["AZURE_SPEECH_REGION"]
LOCALE = os.environ.get("LOCALE", "en-GB")

SPEAKERS = {"S1", "S2", "S3", "S4", "N1"}  # N1 = ネイティブ見本
SPEAKERS |= {f"J{i}" for i in range(1, 9)} | {"JN"}  # 日本語版：学習者 J1〜J8、日本語の見本 JN
NAME = re.compile(r"^[0-9]{1,3}[ABCDEGHLNRS]-[a-z0-9]+(-[a-z0-9]+){0,7}$")  # 例：1A-stop、2B-must-have-bought、1S-s01
TEXT = re.compile(r"^[A-Za-z',.?! ]{1,120}$")  # 単語・フレーズ・文（STEP 5）
# 日本語版：ひらがな・カタカナ・漢字・長音・句読点
TEXT_JA = re.compile(r"^[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff5e ]{1,80}$")
LOCALES = {"en-GB", "en-US", "ja-JP"}
MAX_BYTES = 960_000  # 16kHz・16bit・モノラルで約30秒（発音評価の上限）


def load_tokens():
    """TOKENS（1人1つの合言葉）を読む。書き方：S1=合言葉1,S2=合言葉2,…
    TOKENS があれば、ここに書いた番号だけを受け付け、番号と合言葉の組み合わせで確かめる（参加者を増やすときもここに足すだけ）。
    TOKENS が空なら、これまでどおり全員共通の TOKEN と SPEAKERS で確かめる。"""
    pairs = {}
    for part in os.environ.get("TOKENS", "").replace("\n", ",").split(","):
        if "=" in part:
            code, tok = part.split("=", 1)
            if code.strip() and tok.strip():
                pairs[code.strip()] = tok.strip()
    return pairs


TOKENS = load_tokens()


def allowed(speaker, token):
    if TOKENS:
        expected = TOKENS.get(str(speaker))
        return bool(expected) and hmac.compare_digest(token, expected)
    return bool(TOKEN) and speaker in SPEAKERS and hmac.compare_digest(token, TOKEN)


def resp(code, obj):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(obj),
    }


def score(d, key):
    v = d.get(key)
    return round(v) if isinstance(v, (int, float)) else None


def handler(event, context):
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    try:
        body = json.loads(raw)
    except ValueError:
        return resp(400, {"error": "bad request"})

    token = str(body.get("token", ""))
    speaker = body.get("speaker")
    name = str(body.get("filename", ""))
    text = str(body.get("text", ""))
    locale = body.get("locale") or LOCALE
    if locale not in LOCALES:
        return resp(400, {"error": "bad locale"})

    if not allowed(speaker, token):
        return resp(403, {"error": "forbidden"})
    if not NAME.match(name) or not (TEXT_JA if locale == "ja-JP" else TEXT).match(text):
        return resp(400, {"error": "bad filename or text"})
    try:
        audio = base64.b64decode(body.get("audio", ""), validate=True)
    except ValueError:
        return resp(400, {"error": "bad audio"})
    if not audio.startswith(b"RIFF") or len(audio) > MAX_BYTES:
        return resp(400, {"error": "audio must be a WAV file of 30 seconds or less"})

    params = {
        "ReferenceText": text,
        "GradingSystem": "HundredMark",
        "Granularity": "Phoneme",
        "Dimension": "Comprehensive",
        "EnableMiscue": "True",
    }
    url = (
        f"https://{AZ_REGION}.stt.speech.microsoft.com/speech/recognition/"
        f"conversation/cognitiveservices/v1?language={locale}&format=detailed"
    )
    req = urllib.request.Request(
        url,
        data=audio,
        method="POST",
        headers={
            "Ocp-Apim-Subscription-Key": AZ_KEY,
            "Content-Type": "audio/wav; codecs=audio/pcm; samplerate=16000",
            "Pronunciation-Assessment": base64.b64encode(json.dumps(params).encode()).decode(),
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return resp(502, {"error": f"assessment service error {e.code}"})
    except urllib.error.URLError:
        return resp(502, {"error": "assessment service unreachable"})

    if data.get("RecognitionStatus") != "Success" or not data.get("NBest"):
        result = {"status": data.get("RecognitionStatus", "NoMatch"), "locale": locale}
    else:
        best = data["NBest"][0]
        pa = best.get("PronunciationAssessment", best)
        words = []
        for w in best.get("Words", []):
            wp = w.get("PronunciationAssessment", w)
            phonemes = [
                {"p": ph.get("Phoneme"), "score": score(ph.get("PronunciationAssessment", ph), "AccuracyScore")}
                for ph in w.get("Phonemes", [])
            ]
            words.append({
                "word": w.get("Word"),
                "accuracy": score(wp, "AccuracyScore"),
                "error": wp.get("ErrorType", "None"),
                "phonemes": phonemes,
            })
        result = {
            "status": "Success",
            "heard": best.get("Display", ""),
            "pron": score(pa, "PronScore"),
            "accuracy": score(pa, "AccuracyScore"),
            "fluency": score(pa, "FluencyScore"),
            "completeness": score(pa, "CompletenessScore"),
            "words": words,
            "locale": locale,
        }

    s3.put_object(
        Bucket=BUCKET,
        Key=f"scores/{speaker}/{name}.json",
        Body=json.dumps(result, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json",
    )
    return resp(200, result)


# Lambda の初期設定（ファイル名 lambda_function.py・ハンドラ lambda_function.lambda_handler）のままでも動くようにする
lambda_handler = handler
