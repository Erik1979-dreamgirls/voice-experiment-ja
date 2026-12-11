"""日本語版の「参加申し込みページ」（voice-experiment-ja/docs/apply.html）のための Lambda（Python 3.12）

だれでも送れる窓口なので、録音用（voice-upload-url）とは別の Lambda にしている。
入力を確かめてから、非公開バケットの applications/ に 1 人 1 ファイル（JSON）で保存するだけ。
読み出し・削除はできない（研究者ページの voice-researcher が読む）。

環境変数
  BUCKET         : 録音と同じ非公開バケット名
  ALLOWED_ORIGIN : 申し込みページのある場所（既定 https://erik1979-dreamgirls.github.io）
"""
import json
import os
import re
import secrets
from datetime import datetime, timezone

import boto3

s3 = boto3.client("s3", region_name=os.environ["AWS_REGION"])
BUCKET = os.environ["BUCKET"]
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "https://erik1979-dreamgirls.github.io")

GENDERS = {"female", "male", "other", "no_answer"}
EMAIL = re.compile(r"^[^@\s<>]{1,64}@[A-Za-z0-9.-]{1,180}\.[A-Za-z]{2,24}$")
MAX_BODY = 4000


def resp(code, obj):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json", "Cache-Control": "no-store"},
        "body": json.dumps(obj),
    }


def clean(v, lo, hi):
    """前後の空白を取り、改行や制御文字を消して、長さを確かめる"""
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(v or "")).strip()
    s = re.sub(r"\s{2,}", " ", s)
    return s if lo <= len(s) <= hi else None


def handler(event, context):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    if headers.get("origin") != ALLOWED_ORIGIN:
        return resp(403, {"error": "forbidden"})

    raw = event.get("body") or ""
    if len(raw) > MAX_BODY:
        return resp(413, {"error": "too large"})
    try:
        body = json.loads(raw or "{}")
    except ValueError:
        return resp(400, {"error": "bad request"})
    if not isinstance(body, dict):
        return resp(400, {"error": "bad request"})

    # 人には見えない欄（website）に何か入っていたら機械の送信とみなし、保存せずに「受け付けた」とだけ返す
    if str(body.get("website", "")).strip():
        return resp(200, {"ok": True})

    rec = {
        "university": clean(body.get("university"), 2, 120),
        "affiliation": clean(body.get("affiliation"), 1, 120),
        "name": clean(body.get("name"), 1, 80),
        "email": clean(body.get("email"), 5, 254),
        "gender": str(body.get("gender", "")),
    }
    errors = [k for k, v in rec.items() if v is None]
    if rec["email"] and not EMAIL.match(rec["email"]):
        errors.append("email")
    if rec["gender"] not in GENDERS:
        errors.append("gender")
    try:
        age = int(str(body.get("age", "")).strip())
        if not 15 <= age <= 99:
            raise ValueError
        rec["age"] = age
    except ValueError:
        errors.append("age")
    if body.get("consent") is not True:
        errors.append("consent")
    if errors:
        return resp(400, {"error": "invalid", "fields": sorted(set(errors))})

    now = datetime.now(timezone.utc)
    rec["lang"] = "ja" if body.get("lang") == "ja" else "en"
    rec["consent"] = True
    rec["received_at"] = now.isoformat(timespec="seconds")
    key = f"applications/{now:%Y%m%d-%H%M%S}-{secrets.token_hex(3)}.json"
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(rec, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json; charset=utf-8",
    )
    return resp(200, {"ok": True})


# Lambda の初期設定（lambda_function.lambda_handler）のままで動くようにする
lambda_handler = handler
