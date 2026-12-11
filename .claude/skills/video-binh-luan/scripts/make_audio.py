"""Tạo giọng đọc (edge-tts) kèm thời điểm từng từ. Dùng: make_audio.py CONFIG WORKDIR"""
import sys, os, json, asyncio
if os.path.exists("/root/.ccr/ca-bundle.crt"):
    import certifi; certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load
cfg, segs = load(sys.argv[1]); OUT = os.path.join(sys.argv[2], "audio"); os.makedirs(OUT, exist_ok=True)

async def one(sid, spk, text):
    mp3, js, txt = f"{OUT}/{sid}.mp3", f"{OUT}/{sid}.json", f"{OUT}/{sid}.txt"
    voice = cfg["speakers"][spk]["voice"]
    key = voice + "|" + text
    if os.path.exists(js) and os.path.exists(txt) and open(txt, encoding="utf-8").read() == key: return
    rate = cfg["speakers"][spk].get("rate", "-5%" if spk == "narrator" else "-8%")
    c = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append([ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]])
    json.dump(words, open(js, "w"), ensure_ascii=False)
    open(txt, "w", encoding="utf-8").write(key)

async def main():
    for sid, spk, text, _ in segs: await one(sid, spk, text)
asyncio.run(main())
