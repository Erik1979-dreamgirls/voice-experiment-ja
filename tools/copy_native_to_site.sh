#!/bin/bash
# ネイティブ話者（N1）の録音を、サイトの見本音声としてコピーする。
# 例：raw/N1/0N-must-have-bought.wav → media/audio/must-have-bought.wav
# 使い方：bash tools/copy_native_to_site.sh <録音用バケット名> <サイト用バケット名>
# 事前に AWS CLI をインストールし、aws configure でログインしておく。
set -euo pipefail
REC="$1"
SITE="$2"
aws s3 ls "s3://${REC}/raw/N1/" | awk '{print $4}' | grep '^0N-.*\.wav$' | while read -r f; do
  name="${f#0N-}"
  aws s3 cp "s3://${REC}/raw/N1/${f}" "s3://${SITE}/media/audio/${name}"
done
echo "Done. CloudFront で /media/audio/* を無効化（invalidation）すると反映されます。"
