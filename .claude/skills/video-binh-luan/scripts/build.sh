#!/usr/bin/env bash
# Dùng: build.sh CONFIG.json WORKDIR OUT.mp4 [stills t1 t2 ...]
#  - có "stills": chỉ tạo giọng đọc + khung hình mẫu vào WORKDIR/stills (để duyệt trước)
#  - không có: xuất video hoàn chỉnh ra OUT.mp4
set -euo pipefail
CFG=$(realpath "$1"); WORK=$(realpath -m "$2"); OUT=$(realpath -m "$3"); shift 3
SD=$(cd "$(dirname "$0")" && pwd); FONTS="$SD/../fonts"
mkdir -p "$WORK" "$FONTS" "$(dirname "$OUT")"
python3 -c "import edge_tts, numpy, PIL" 2>/dev/null || pip install -q edge-tts numpy pillow
G=https://raw.githubusercontent.com/google/fonts/main/ofl
for f in BeVietnamPro-ExtraBold BeVietnamPro-Bold BeVietnamPro-Regular; do
  [ -s "$FONTS/$f.ttf" ] || curl -sSL -o "$FONTS/$f.ttf" "$G/bevietnampro/$f.ttf"; done
[ -s "$FONTS/NotoSerif.ttf" ] || curl -sSL -o "$FONTS/NotoSerif.ttf" "$G/notoserif/NotoSerif%5Bwdth,wght%5D.ttf"
python3 -I "$SD/make_audio.py" "$CFG" "$WORK"
python3 -I "$SD/render.py" "$CFG" "$WORK" info
if [ "${1:-}" = "stills" ]; then shift; python3 -I "$SD/render.py" "$CFG" "$WORK" stills "$WORK/stills" "$@"; exit 0; fi
python3 -I "$SD/render.py" "$CFG" "$WORK" timeline
python3 -I "$SD/audio_mix.py" "$WORK" &
N=$(python3 -c "import json,sys;print(int(json.load(open(sys.argv[1]))['total']*30))" "$WORK/timeline.json")
J=$(nproc); Q=$(( (N + J - 1) / J )); mkdir -p "$WORK/parts"; : > "$WORK/parts.txt"
for i in $(seq 0 $((J-1))); do a=$((i*Q)); b=$(( (i+1)*Q < N ? (i+1)*Q : N )); [ $a -lt $b ] || continue
  python3 -I "$SD/render.py" "$CFG" "$WORK" part $a $b "$WORK/parts/p$i.mp4" &
  echo "file '$WORK/parts/p$i.mp4'" >> "$WORK/parts.txt"; done
wait
ffmpeg -v error -y -f concat -safe 0 -i "$WORK/parts.txt" -i "$WORK/mix.wav" -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
