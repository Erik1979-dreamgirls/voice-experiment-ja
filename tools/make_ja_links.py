#!/usr/bin/env python3
"""日本語版：応募フォームの回答（CSV）から、参加者ごとの番号・合言葉・リンク・メールの文面をまとめて作る。

使い方（Mac のターミナルで、voice-experiment フォルダから）
  python3 tools/make_ja_links.py ~/Downloads/応募フォーム.csv
  python3 tools/make_ja_links.py ~/Downloads/応募フォーム.csv --start 5      # J5 から番号を付ける（J1〜J4 はもう使っている）
  python3 tools/make_ja_links.py ~/Downloads/応募フォーム.csv --copy         # Lambda に貼る1行をクリップボードにコピー

CSV は「参加が決まった人だけ」の行にしておく（応募全員ではなく）。
名前の列は見出しに「名前」か「name」、メールの列は「メール」「mail」「email」が入っている列を自動で使う。

作られるもの（「書類」フォルダの voice-ja の中。GitHub には上げない）
  roster-日付.csv     番号・名前・メール・リンクの対応表（個人情報。先生だけが持つ）
  tokens-ja-日付.txt  Lambda の環境変数 TOKENS の最後に「,」を付けて足す1行（J1=…,J2=…）
  emails-日付.txt     一人ずつに送るメールの文面（日本語・英語）
画面には合言葉もリンクも出さない。
"""
import argparse
import csv
import datetime
import os
import secrets
import subprocess
import sys
from pathlib import Path

SITE = "https://erik1979-dreamgirls.github.io/voice-experiment-ja/"


def find_col(headers, words):
    for i, h in enumerate(headers):
        low = h.lower()
        if any(w in low for w in words):
            return i
    return None


def main():
    ap = argparse.ArgumentParser(description="応募フォームの CSV から、日本語版の参加者リンクを作る")
    ap.add_argument("csv", help="フォームの回答を保存した CSV（参加が決まった人だけ）")
    ap.add_argument("--start", type=int, default=1, help="最初に付ける番号（例：5 なら J5 から）")
    ap.add_argument("--site", default=SITE, help="日本語版ホームページのアドレス")
    ap.add_argument("--out", default=str(Path.home() / "Documents" / "voice-ja"), help="保存先のフォルダ")
    ap.add_argument("--copy", action="store_true", help="Lambda に貼る1行をクリップボードにコピーする（Mac）")
    a = ap.parse_args()

    out = Path(a.out).expanduser().resolve()
    here = Path(__file__).resolve().parent.parent
    if here == out or here in out.parents:
        sys.exit("保存先がこのフォルダ（GitHub に上がる場所）の中です。--out で別の場所を指定してください。")

    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if len(rows) < 2:
        sys.exit("CSV に回答の行がありません。")
    headers, data = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
    ci_name = find_col(headers, ["名前", "氏名", "name"])
    ci_mail = find_col(headers, ["メール", "mail", "email"])
    if ci_name is None or ci_mail is None:
        sys.exit("名前とメールの列が見つかりません。見出しに「名前」「メール」（または name / email）を入れてください。\n見出し：" + " | ".join(headers))
    if a.start + len(data) - 1 > 99:
        sys.exit("番号が J99 を超えます。人数か --start を見直してください。")

    out.mkdir(parents=True, exist_ok=True)
    os.chmod(out, 0o700)
    day = datetime.date.today().strftime("%Y%m%d")
    roster, pairs, mails = [], [], []
    site = a.site if a.site.endswith("/") else a.site + "/"
    for i, r in enumerate(data):
        code = f"J{a.start + i}"
        name = r[ci_name].strip() if ci_name < len(r) else ""
        mail = r[ci_mail].strip() if ci_mail < len(r) else ""
        tok = secrets.token_hex(12)
        link = f"{site}?t={tok}&s={code}"
        roster.append([code, name, mail, link])
        pairs.append(f"{code}={tok}")
        mails.append(
            f"宛先：{mail}\n件名：日本語の発音の研究　参加のご案内（{code}）\n\n"
            f"{name} さん\n\n"
            "日本語の発音の研究に応募してくださり、ありがとうございます。参加をお願いすることになりました。\n"
            f"あなたの番号は {code} です。下のリンクから録音のページを開いてください。\n\n{link}\n\n"
            "・このリンクはあなた専用です。ほかの人には送らないでください。\n"
            "・一度このリンクから開けば、次からはホームページのアドレスだけで開けます。\n"
            "・Day 1 から順に、1日1回進めてください。1回は60分以内です。\n"
            "・静かな場所で、イヤホンを使ってください。マイクの許可を聞かれたら「許可」を押してください。\n"
            "・いつでも、理由を言わずにやめられます。\n\n"
            "質問があれば、このメールに返信してください。\n\n"
            "----\n"
            f"Dear {name},\n\n"
            "Thank you for applying to the study of Japanese pronunciation. We would like you to take part.\n"
            f"Your participant number is {code}. Please open your recording page from the link below.\n\n{link}\n\n"
            "- This link is only for you. Please do not share it.\n"
            "- After opening it once, you can open the page from the site address alone.\n"
            "- Please do one Day per day, starting from Day 1. Each session takes up to 60 minutes.\n"
            "- Use earphones in a quiet place, and allow the microphone when asked.\n"
            "- You can stop at any time without giving a reason.\n\n"
            "If you have any questions, please reply to this email.\n"
        )

    p_roster, p_tok, p_mail = out / f"roster-{day}.csv", out / f"tokens-ja-{day}.txt", out / f"emails-{day}.txt"
    for p in (p_roster, p_tok, p_mail):
        if p.exists():
            sys.exit(f"{p.name} がもうあります。上書きしないように止めました（古いファイルを別の名前にしてから、もう一度実行してください）。")
    with open(p_roster, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["番号", "名前", "メール", "リンク"])
        w.writerows(roster)
    p_tok.write_text(",".join(pairs) + "\n", encoding="utf-8")
    p_mail.write_text("\n\n========================================\n\n".join(mails), encoding="utf-8")
    for p in (p_roster, p_tok, p_mail):
        os.chmod(p, 0o600)

    if a.copy:
        try:
            subprocess.run(["pbcopy"], input=",".join(pairs).encode(), check=True)
            copied = "（Lambda に貼る1行をクリップボードにコピーしました）"
        except Exception:
            copied = "（コピーできませんでした。tokens-ja のファイルを開いてください）"
    else:
        copied = ""
    print(f"{len(roster)} 人分を作りました：{roster[0][0]}〜{roster[-1][0]} {copied}")
    print(f"保存先：{out}")
    print(f"  {p_roster.name}（対応表）  {p_tok.name}（Lambda に足す1行）  {p_mail.name}（メールの文面）")
    print("Lambda の TOKENS の最後に「,」を付けてから、tokens-ja の1行を足して保存してください。")


if __name__ == "__main__":
    main()
