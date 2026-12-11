"""録音サイト用：アップロード用の署名付きURLを発行する Lambda（Python 3.12）

環境変数
  BUCKET : 録音を保存する非公開バケット名
  TOKENS : 1人1つの合言葉（おすすめ）。例：S1=合言葉1,S2=合言葉2,S3=合言葉3,S4=合言葉4,N1=合言葉5
  TOKEN  : 全員共通の合言葉（TOKENS を使うときは空でよい）
"""
import hmac
import json
import os
import re

import boto3
from botocore.config import Config

s3 = boto3.client(
    "s3",
    region_name=os.environ["AWS_REGION"],
    config=Config(signature_version="s3v4"),
)
BUCKET = os.environ["BUCKET"]
TOKEN = os.environ.get("TOKEN", "")
SPEAKERS = {"S1", "S2", "S3", "S4", "N1"}  # N1 = ネイティブ見本
SPEAKERS |= {f"J{i}" for i in range(1, 9)} | {"JN"}  # 日本語版：学習者 J1〜J8、日本語の見本 JN
# 資料の形式「実験番号 + 録音パターン - 単語」例：1A-stop、1B-must-have-bought
NAME = re.compile(r"^[0-9]{1,3}[ABCDEGHLNRS]-[a-z0-9]+(-[a-z0-9]+){0,7}$")  # 例：1A-stop、2B-must-have-bought、1S-s01
# JSON：知覚実験の結果（例：1P-ar）、アンケート（例：1Q-survey）、録音ごとの記録（例：1M-stop-c）
NAME_JSON = re.compile(r"^[0-9]{1,3}[PQM]-[a-z0-9]+(-[a-z0-9]+){0,8}$")
JSON_FOLDER = {"P": "perception", "Q": "survey", "M": "meta"}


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


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except ValueError:
        return resp(400, {"error": "bad request"})

    token = str(body.get("token", ""))
    speaker = body.get("speaker")
    name = str(body.get("filename", ""))

    if not allowed(speaker, token):
        return resp(403, {"error": "forbidden"})
    if body.get("kind") == "json":
        if not NAME_JSON.match(name):
            return resp(400, {"error": "bad filename"})
        folder = JSON_FOLDER[name.split("-")[0][-1]]
        key, ctype = f"{folder}/{speaker}/{name}.json", "application/json"
    else:
        if not NAME.match(name):
            return resp(400, {"error": "bad filename"})
        key, ctype = f"raw/{speaker}/{name}.wav", "audio/wav"

    url = s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET, "Key": key, "ContentType": ctype},
        ExpiresIn=300,  # 5分間だけ有効
    )
    return resp(200, {"url": url, "key": key})


# Lambda の初期設定（ファイル名 lambda_function.py・ハンドラ lambda_function.lambda_handler）のままでも動くようにする
lambda_handler = handler
