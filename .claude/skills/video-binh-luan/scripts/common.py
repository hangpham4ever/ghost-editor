"""Đọc config.json của một video và dựng danh sách đoạn đọc."""
import json, os

DEFAULT_VOICES = {"male": "vi-VN-NamMinhNeural", "female": "vi-VN-HoaiMyNeural"}
PALETTE = [[120, 180, 255], [236, 196, 110], [150, 220, 170], [240, 150, 150]]

def load(config_path):
    base = os.path.dirname(os.path.abspath(config_path))
    cfg = json.load(open(config_path, encoding="utf-8"))
    def p(x): return x if os.path.isabs(x) else os.path.join(base, x)
    cfg["photo"] = p(cfg["photo"])
    for c in cfg["cards"].values():
        if "image" in c: c["image"] = p(c["image"])
        if "avatar" in c: c["avatar"]["image"] = p(c["avatar"]["image"])
    spk = cfg.setdefault("speakers", {})
    spk.setdefault("narrator", {"name": "Lời dẫn", "gender": "female", "color": [170, 200, 230]})
    for i, (k, v) in enumerate(spk.items()):
        v.setdefault("voice", DEFAULT_VOICES[v.get("gender", "female")])
        v.setdefault("color", PALETTE[i % len(PALETTE)])
    segs = [("title", "narrator", cfg["title_read"], "intro")]
    if cfg.get("intro_read"): segs.append(("intro", "narrator", cfg["intro_read"], "intro"))
    for s in cfg["segments"]: segs.append((s["id"], s["speaker"], s["text"], s["card"]))
    if cfg.get("outro_read"): segs.append(("outro", "narrator", cfg["outro_read"], "outro"))
    return cfg, segs
