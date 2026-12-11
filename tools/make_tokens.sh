#!/bin/bash
# 1人1つの合言葉と、参加者に送るリンクを作る（Mac のターミナルで実行）
#   使い方：bash tools/make_tokens.sh S1 S2 S3 S4 N1
#   20人なら：bash tools/make_tokens.sh $(seq -f "S%g" 1 20) N1
# 出てきた「TOKENS=…」の行を Lambda の環境変数 TOKENS に貼り、リンクを本人だけに送る。
# 結果は tokens-YYYYMMDD.txt にも保存される。このファイルは GitHub に上げないこと。
SITE="${SITE:-https://erik1979-dreamgirls.github.io/voice-experiment/}"
[ $# -eq 0 ] && set -- S1 S2 S3 S4 N1
OUT="tokens-$(date +%Y%m%d).txt"
pairs=""; links=""
for code in "$@"; do
  tok=$(openssl rand -hex 12)
  pairs="${pairs:+$pairs,}$code=$tok"
  links="$links$code  ${SITE}?t=$tok&s=$code"$'\n'
done
{ echo "Lambda の環境変数 TOKENS に貼る値："; echo "$pairs"; echo; echo "参加者に送るリンク（本人だけに）："; printf "%s" "$links"; } | tee "$OUT"
echo; echo "→ $OUT に保存しました（GitHub には上げないこと）"
