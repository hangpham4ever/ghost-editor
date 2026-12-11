#!/usr/bin/env python3
"""tts.py — tạo giọng đọc tiếng Việt cho từng cảnh của storyboard.json.

    python3 tts.py storyboard.json [--engine edge|vbee] [--voice VOICE] [--rate +8%]

Ghi ra <thư mục storyboard>/voice/scene-01.mp3, scene-02.mp3 ... (đọc trường "say",
bỏ dấu ** và __). render.mjs tự nhận các file này nếu storyboard có "voice_dir": "voice",
và kéo dài mỗi cảnh cho vừa giọng đọc.

Engine:
  edge  (mặc định) — Microsoft Edge TTS, miễn phí: `pip install edge-tts`.
        Giọng: vi-VN-HoaiMyNeural (nữ), vi-VN-NamMinhNeural (nam).
  vbee  — Vbee AIVoice (giọng Việt tự nhiên nhất). Cần VBEE_APP_ID và token
        (VBEE_TOKEN, hoặc do proxy của môi trường tự gắn). API Vbee đổi theo
        phiên bản: nếu lỗi, đọc tài liệu Vbee rồi chỉnh hàm vbee() bên dưới.
        CHƯA được kiểm thử đầu-cuối trong bản này.

Không engine nào chạy được → không sao: render.mjs vẫn dựng video có phụ đề
lớn + nhạc nền (người xem Facebook phần lớn xem tắt tiếng).
"""
import argparse, asyncio, json, os, re, sys, time, urllib.request
from pathlib import Path


def clean(t):
    return re.sub(r"\*\*|__", "", t or "").strip()


def _trust_proxy_ca():
    # Máy sau proxy TLS (vd môi trường cloud): edge-tts dùng certifi riêng, trỏ nó về CA của proxy.
    ca = os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else None)
    if ca:
        import certifi
        certifi.where = lambda: ca


async def edge(text, out, voice, rate):
    _trust_proxy_ca()
    import edge_tts  # pip install edge-tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))


def vbee(text, out, voice, rate):
    base = os.environ.get("VBEE_BASE", "https://api.vbee.vn/api/v1")
    hdr = {"Content-Type": "application/json"}
    if os.environ.get("VBEE_TOKEN"):
        hdr["Authorization"] = "Bearer " + os.environ["VBEE_TOKEN"]
    body = {
        "app_id": os.environ.get("VBEE_APP_ID", ""),
        "response_type": "indirect",
        "callback_url": "https://example.com/noop",
        "input_text": text,
        "voice_code": voice,
        "audio_type": "mp3",
        "bitrate": 128,
        "speed_rate": str(1 + int(rate.strip("%+")) / 100) if rate else "1.0",
    }
    req = urllib.request.Request(base + "/tts", json.dumps(body).encode(), hdr)
    rid = json.load(urllib.request.urlopen(req, timeout=60))["result"]["request_id"]
    for _ in range(60):
        time.sleep(2)
        r = json.load(urllib.request.urlopen(urllib.request.Request(f"{base}/requests/{rid}", headers=hdr), timeout=30))["result"]
        if r.get("status") == "SUCCESS" and r.get("audio_link"):
            out.write_bytes(urllib.request.urlopen(r["audio_link"], timeout=60).read())
            return
        if r.get("status") == "FAILURE":
            raise RuntimeError(r)
    raise TimeoutError("Vbee không trả kết quả")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("--engine", default="edge", choices=["edge", "vbee"])
    ap.add_argument("--voice", default=None)
    ap.add_argument("--force", action="store_true", help="tạo lại cả file đã có")
    ap.add_argument("--rate", default="+8%", help="tốc độ, vd +8%% (hơi nhanh hợp mạng xã hội)")
    a = ap.parse_args()
    sb_path = Path(a.storyboard).resolve()
    sb = json.loads(sb_path.read_text("utf-8"))
    vdir = sb_path.parent / sb.get("voice_dir", "voice")
    vdir.mkdir(exist_ok=True)
    voice = a.voice or ("vi-VN-NamMinhNeural" if a.engine == "edge" else "hn_male_manhdung_news_48k-fhg")
    for i, s in enumerate(sb["scenes"], 1):
        text = clean(s.get("say"))
        if not text:
            continue
        out = vdir / f"scene-{i:02d}.mp3"
        if out.exists() and out.stat().st_size > 2000 and not a.force:
            print("có sẵn", out.name); continue
        for attempt in range(5):  # dịch vụ hay ngắt kết nối tạm thời: thử lại có nghỉ
            try:
                if a.engine == "edge":
                    asyncio.run(edge(text, out, voice, a.rate))
                else:
                    vbee(text, out, voice, a.rate)
                if out.stat().st_size > 2000:
                    break
            except Exception as e:
                print(f"  lỗi lần {attempt + 1}: {type(e).__name__}", file=sys.stderr)
            time.sleep(3 * (attempt + 1))
        else:
            sys.exit(f"Không tạo được giọng cho cảnh {i}")
        print("ok", out.name, text[:50])
        time.sleep(1)
    if not sb.get("voice_dir"):
        sb["voice_dir"] = vdir.name
        sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    try:
        main()
    except ImportError:
        sys.exit("Thiếu edge-tts: pip install edge-tts  (hoặc bỏ qua giọng đọc: video vẫn dựng được với phụ đề)")
