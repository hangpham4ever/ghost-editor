"""Trộn giọng đọc + tiếng bàn phím + nhạc nền tự tổng hợp. Dùng: audio_mix.py WORKDIR"""
import json, subprocess, os, sys
import numpy as np
SR = 44100; WORK = sys.argv[1]
tl = json.load(open(f"{WORK}/timeline.json")); N = int((tl["total"] + 0.5) * SR)
rng = np.random.default_rng(7)
def load(p):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).copy()
def lp(x, a):  # one-pole lowpass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y

# ---- giọng đọc ----
voice = np.zeros(N, np.float32)
for sid, st in tl["segs"]:
    a = load(f"{WORK}/audio/{sid}.mp3"); i = int(st * SR); voice[i:i + len(a)] += a[:N - i]
voice *= 0.95 / max(1e-6, np.abs(voice).max())

# ---- tiếng bàn phím ----
def click(space=False):
    n = int(SR * (0.09 if space else 0.06)); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = np.diff(noise, prepend=0)                       # tiếng "tách" sáng
    body = lp(noise, 0.25 if space else 0.35)
    env1 = np.exp(-t * (260 if not space else 160)); env2 = np.exp(-t * 70)
    thump = np.sin(2 * np.pi * (140 if space else 220 + rng.uniform(-30, 30)) * t) * np.exp(-t * 90)
    s = 0.5 * hp * env1 + 0.8 * body * env2 * 0.5 + 0.35 * thump
    # tiếng nhả phím
    r = int(SR * rng.uniform(0.035, 0.05)); m = min(n - r, int(0.015 * SR))
    s[r:r + m] += 0.25 * np.diff(rng.standard_normal(m), prepend=0) * np.exp(-np.arange(m) / SR * 400)
    return s * rng.uniform(0.7, 1.0)
keys = np.zeros(N, np.float32)
for t0 in tl["keys"]:
    c = click(); i = int((t0 + rng.uniform(-0.008, 0.008)) * SR); keys[i:i + len(c)] += c[:N - i]
for t0 in tl["spaces"]:
    c = click(True); i = int(t0 * SR); keys[i:i + len(c)] += c[:N - i]
keys *= 0.55 / max(1e-6, np.abs(keys).max())

# ---- nhạc nền: pad trầm + chuông thưa (tự tổng hợp) ----
def hz(m): return 440 * 2 ** ((m - 69) / 12)
chords = [[45, 52, 57, 60, 64], [41, 48, 53, 57, 64], [48, 55, 60, 64, 67], [43, 50, 55, 59, 62]]  # Am F C G
CH = 9.0; t = np.arange(N) / SR
music = np.zeros(N, np.float64)
for k in range(int(N / SR / CH) + 2):
    notes = chords[k % 4]; s0 = int((k * CH - 1.5) * SR); s1 = int(((k + 1) * CH + 2.5) * SR)
    a, b = max(0, s0), min(N, s1)
    if a >= b: continue
    tt = t[a:b] - (k * CH - 1.5); L = (s1 - s0) / SR
    env = np.clip(tt / 3.0, 0, 1) * np.clip((L - tt) / 3.5, 0, 1)
    for j, m in enumerate(notes):
        f = hz(m); det = 1 + 0.0025 * np.sin(2 * np.pi * 0.13 * tt + j)
        tone = np.sin(2 * np.pi * f * det * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt + j) + 0.08 * np.sin(2 * np.pi * 3 * f * tt)
        music[a:b] += tone * env * (0.16 if j == 0 else 0.1) * (1 + 0.15 * np.sin(2 * np.pi * 0.07 * tt + j))
penta = [69, 72, 74, 76, 79, 81, 84]
bell = np.zeros(N)
tb = 2.0
while tb < N / SR - 3:
    m = int(rng.choice(penta)); n = int(4 * SR); i = int(tb * SR); tt = np.arange(min(n, N - i)) / SR
    f = hz(m); e = np.exp(-tt * 1.3) * np.clip(tt / 0.01, 0, 1)
    bell[i:i + len(tt)] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.01 * f * tt) * np.exp(-tt * 3)) * e * 0.09
    tb += rng.choice([2.25, 3.0, 4.5])
music += bell
# vang (reverb) bằng nhân chập FFT với đáp ứng xung tắt dần
ir_n = int(2.8 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 2.2); ir[0] = 1.0 / 0.15
ir *= 0.15 / np.sqrt(np.sum(ir ** 2))
L = 1 << int(np.ceil(np.log2(N + ir_n)))
wet = np.fft.irfft(np.fft.rfft(music, L) * np.fft.rfft(ir, L), L)[:N]
music = 0.55 * music + 0.45 * wet * 6
music /= np.abs(music).max()
# nhỏ lại khi có giọng đọc (ducking mượt)
act = (np.abs(voice) > 0.02).astype(np.float64)
win = int(0.4 * SR); act = np.convolve(act, np.ones(win) / win, "same"); act = np.clip(act * 4, 0, 1)
duck = 1 - 0.55 * lp(act[::100].astype(np.float32), 0.02).repeat(100)[:N]
fade = np.clip(t / 3, 0, 1) * np.clip((N / SR - t) / 4, 0, 1)
music = music * duck * fade * 0.22

mix = voice + keys + music
mix /= max(1.0, np.abs(mix).max() / 0.98)
out = f"{WORK}/mix.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", out], input=mix.astype(np.float32).tobytes(), check=True)
print("ok", N / SR)
