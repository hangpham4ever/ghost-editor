import sys, json, asyncio, certifi, os
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts
sys.path.insert(0, os.path.dirname(__file__))
from script import SEGMENTS, VOICES
OUT = os.path.join(os.path.dirname(__file__), "audio"); os.makedirs(OUT, exist_ok=True)
async def one(sid, spk, text):
    mp3 = f"{OUT}/{sid}.mp3"; js = f"{OUT}/{sid}.json"
    if os.path.exists(js): return
    rate = "-8%" if spk != "narrator" else "-5%"
    c = edge_tts.Communicate(text, VOICES[spk], rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append([ch["offset"]/1e7, (ch["offset"]+ch["duration"])/1e7, ch["text"]])
    json.dump(words, open(js, "w"), ensure_ascii=False)
async def main():
    for sid, spk, text, _ in SEGMENTS: await one(sid, spk, text)
asyncio.run(main())
