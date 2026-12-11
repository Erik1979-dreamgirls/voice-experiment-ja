"""研究者用ページ（docs/researcher.html）のための Lambda（Python 3.12）

研究者だけが知っている合言葉（ADMIN_TOKEN）を確かめてから、
  - list : 参加者ごとのファイル一覧（録音・聞き取り・アンケート・記録・点数）を返す
  - get  : 1つのファイルを数分だけ開ける一時的な URL を返す（再生・ダウンロード用）
  - applications : 日本語版の参加申し込み（applications/ の JSON）をまとめて返す
をする。読むことだけができ、消す・書き換えるはできない。

環境変数
  BUCKET      : 録音を保存している非公開バケット名
  ADMIN_TOKEN : 研究者用の合言葉（参加者の合言葉とは別の、長いランダムな文字列）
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
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")

FOLDERS = {"raw", "meta", "perception", "survey", "scores"}
SPEAKER = re.compile(r"^(S[0-9]{1,3}|N[0-9]|J[0-9]{1,2}|JN)$")
KEY = re.compile(r"^(raw|meta|perception|survey|scores)/[A-Z0-9]{1,4}/[A-Za-z0-9._-]{1,120}$")
MAX_ITEMS = 5000
MAX_APPS = 1000


def resp(code, obj):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json", "Cache-Control": "no-store"},
        "body": json.dumps(obj),
    }


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except ValueError:
        return resp(400, {"error": "bad request"})

    token = str(body.get("token", ""))
    if not ADMIN_TOKEN or not hmac.compare_digest(token, ADMIN_TOKEN):
        return resp(403, {"error": "forbidden"})

    action = body.get("action")

    if action == "list":
        folder = body.get("folder", "raw")
        speaker = str(body.get("speaker", ""))
        if folder not in FOLDERS or not SPEAKER.match(speaker):
            return resp(400, {"error": "bad folder or speaker"})
        prefix = f"{folder}/{speaker}/"
        items, token_next = [], None
        while len(items) < MAX_ITEMS:
            kw = {"Bucket": BUCKET, "Prefix": prefix, "MaxKeys": 1000}
            if token_next:
                kw["ContinuationToken"] = token_next
            page = s3.list_objects_v2(**kw)
            for o in page.get("Contents", []):
                items.append({
                    "key": o["Key"],
                    "name": o["Key"][len(prefix):],
                    "size": o["Size"],
                    "date": o["LastModified"].isoformat(),
                })
            if not page.get("IsTruncated"):
                break
            token_next = page.get("NextContinuationToken")
        return resp(200, {"items": items, "truncated": len(items) >= MAX_ITEMS})

    if action == "get":
        key = str(body.get("key", ""))
        if not KEY.match(key) or ".." in key:
            return resp(400, {"error": "bad key"})
        params = {"Bucket": BUCKET, "Key": key}
        if body.get("download"):
            params["ResponseContentDisposition"] = f'attachment; filename="{key.split("/")[-1]}"'
        url = s3.generate_presigned_url("get_object", Params=params, ExpiresIn=300)  # 5分間だけ有効
        return resp(200, {"url": url})

    if action == "applications":
        apps, token_next = [], None
        while len(apps) < MAX_APPS:
            kw = {"Bucket": BUCKET, "Prefix": "applications/", "MaxKeys": 1000}
            if token_next:
                kw["ContinuationToken"] = token_next
            page = s3.list_objects_v2(**kw)
            for o in page.get("Contents", []):
                if len(apps) >= MAX_APPS or not o["Key"].endswith(".json"):
                    continue
                try:
                    rec = json.loads(s3.get_object(Bucket=BUCKET, Key=o["Key"])["Body"].read())
                except (ValueError, KeyError):
                    continue
                rec["file"] = o["Key"].split("/")[-1]
                apps.append(rec)
            if not page.get("IsTruncated"):
                break
            token_next = page.get("NextContinuationToken")
        apps.sort(key=lambda r: r.get("received_at", ""))
        return resp(200, {"items": apps, "truncated": len(apps) >= MAX_APPS})

    return resp(400, {"error": "bad action"})


# Lambda の初期設定（lambda_function.lambda_handler）のままで動くようにする
lambda_handler = handler
