"""仮の見本音声を音声合成（Open JTalk）で作る。母語話者の録音（?s=JN）ができるまでのつなぎ。
使い方：pip install pyopenjtalk numpy → python3 tools/make_tts_placeholder.py items.json
items.json は {"site": {"<id>": ["<読み上げる文字>", "<画面の文字>"]}, "recruit": {...}}。
アクセントが目的の語は作らない（音声合成は2拍の語の「高・低」を正しく出せないため）。ACCENT_SKIP を見ること。"""
import sys
import json, numpy as np, pyopenjtalk, wave, os
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "items.json"))
ACCENT_SKIP = set(['ame-hl', 'ame-lh', 'asagohan', 'asagohan-kj', 'banana', 'hashi-hl', 'hashi-lh', 'ima-hl', 'ima-lh', 'j02', 'kaki-hl', 'kaki-lh', 'kami-hl', 'kami-lh', 'natsuyasumi', 'natsuyasumi-kj', 'yukidaruma', 'yukidaruma-kj', 'ex-ishi-hl', 'ex-ishi-lh', 'ex-shiro-lh'])
FIX = {"mate": "待て。"}           # 「待て」はマテテと読まれるので
out = "docs/media/audio"
os.makedirs(out, exist_ok=True)
SR_OUT = 22050
def save(path, x, sr):
    x = x.astype(np.float64)
    a = np.abs(x); thr = a.max() * 0.02
    idx = np.where(a > thr)[0]; x = x[max(0, idx[0] - int(sr*0.03)): idx[-1] + int(sr*0.08)]   # 前後の無音を切る
    n = int(len(x) * SR_OUT / sr); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    x = x / np.abs(x).max() * 0.85
    pad = np.zeros(int(SR_OUT * 0.15))
    x = np.concatenate([pad, x, pad])
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_OUT); w.writeframes((x * 32767).astype("<i2").tobytes())
n = 0
for grp in d.values():
    for k, (say, word) in grp.items():
        if k in ACCENT_SKIP: continue
        x, sr = pyopenjtalk.tts(FIX.get(k, say)); save(f"{out}/{k}.wav", x, sr); n += 1
print(n, "files")
