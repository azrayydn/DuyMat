import os
import wave
import subprocess
import numpy as np
import imageio_ffmpeg

# ============ AYARLAR ============
W, H = 1280, 720
FPS = 30
SR = 44100

BG = (0, 0, 0)
BAR_COLOR = (255, 140, 0)
BAR_H = 20                  # çizgi kalınlığı (piksel)

LONG_W = int(W * 0.5)       # uzun çizgi
SHORT_W = LONG_W // 3       # kısa çizgi (oran 1:3)

SHORT_SOUND = 1.4           # kısa ses (sn)
LONG_SOUND = 4.2            # uzun ses (sn)
SYL = 0.2
TONE_HZ = 440
SYL_HZ = 660
MARKERS = True
AMP = 0.3

GAP = 2.5
LEAD = 0.5


# ============ SES ============
def tone(freq, dur, fade_ms=8):
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = AMP * np.sin(2 * np.pi * freq * t)
    f = int(SR * fade_ms / 1000)
    env = np.ones(n)
    env[:f] = np.linspace(0, 1, f)
    env[-f:] = np.linspace(1, 0, f)
    return x * env


def sound_event(dur):
    if MARKERS:
        return np.concatenate([
            tone(SYL_HZ, SYL),
            tone(TONE_HZ, dur - 2 * SYL),
            tone(SYL_HZ, SYL),
        ])
    return tone(TONE_HZ, dur)


def build_audio(events, total):
    y = np.zeros(int(SR * total) + SR, dtype=np.float32)
    for t0, dur, _ in events:
        sig = sound_event(dur)
        i = int(SR * t0)
        y[i:i + len(sig)] += sig
    return y


def write_wav(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ============ ZAMAN ÇİZELGESİ ============
def S(sound, bar, n=1):
    return {"sound": sound, "bar": bar, "n": n}


def build_timeline(segments):
    events = []
    t = LEAD
    for seg in segments:
        for _ in range(seg["n"]):
            events.append((t, seg["sound"], seg["bar"]))
            t += seg["sound"] + GAP
    total = t - GAP + LEAD
    return events, total


# ============ GÖRÜNTÜ ============
def frame_at(t, events):
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = BG
    for t0, dur, bar in events:
        if t0 <= t < t0 + dur:
            w = int(bar * (t - t0) / dur)     # sabit hızla soldan sağa uzar
            x0 = (W - LONG_W) // 2            # sol kenar hep aynı yerde
            if w > 0:
                y0 = (H - BAR_H) // 2
                img[y0:y0 + BAR_H, x0:x0 + w] = BAR_COLOR
            break
    return img


# ============ VİDEO ============
def render(name, segments, outdir="output"):
    os.makedirs(outdir, exist_ok=True)
    events, total = build_timeline(segments)

    wav_path = os.path.join(outdir, name + ".wav")
    mp4_path = os.path.join(outdir, name + ".mp4")
    write_wav(wav_path, build_audio(events, total))

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", mp4_path,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(int(total * FPS)):
            p.stdin.write(frame_at(i / FPS, events).tobytes())
        p.stdin.close()
    except BrokenPipeError:
        print("HATA: ffmpeg beklenmedik sekilde kapandi.")
    code = p.wait()
    if code != 0 or not os.path.exists(mp4_path):
        print("HATA: video olusturulamadi, kod:", code)
        return
    print("Hazır:", mp4_path)


# ============ ÇALIŞTIR ============
if __name__ == "__main__":
    render(
        "grow_uyumlu",
        [
            S(SHORT_SOUND, SHORT_W, 2),   # kısa ses -> kısa çizgi (2 kez)
            S(LONG_SOUND,  LONG_W,  2),   # uzun ses -> uzun çizgi (2 kez)
        ],
    )
