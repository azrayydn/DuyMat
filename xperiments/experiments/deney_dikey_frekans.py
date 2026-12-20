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
DOT_COLOR = (230, 230, 230)
BALL_COLOR = (255, 140, 0)

# Ekran 48 cm = video yüksekliği (720 px)  ->  15 px / cm
PX_PER_CM = H / 48
BALL_R = int(3.5 * PX_PER_CM)            # çap 7 cm
TRAJ = int(32 * PX_PER_CM)               # yol 32 cm

PHASE = 2.5                              # yukarı ya da aşağı faz süresi (sn)
PAUSE = 0.05                             # uçlarda duraklama (50 ms)
CYCLE = 2 * (PHASE + PAUSE)              # bir tam tur
N_CYCLES = 3                             # kaç tur

F_LOW, F_HIGH = 300, 1700                # Hz
ENV_MIN = 10 ** ((54 - 80) / 20)         # uçlarda göreli ses seviyesi (~0.05)
AMP = 0.5

LEAD = 0.5                               # başta ve sonda boşluk (sn)
GRID = 20                                # 20 x 20 nokta


# ============ SES ============
def chirp(f0, f1, dur):
    """f0'dan f1'e sabit hızla kayan ton; ortada en yüksek ses."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    phase = 2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * dur))
    env = ENV_MIN + (1 - ENV_MIN) * np.sin(np.pi * t / dur)
    x = AMP * env * np.sin(phase)
    f = int(SR * 0.005)                  # 5 ms yumuşatma (tıklama olmasın)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    return x


def build_audio(total):
    y = np.zeros(int(SR * total) + SR, dtype=np.float32)
    for k in range(N_CYCLES):
        t0 = LEAD + k * CYCLE
        # yukarı faz: perde 300 -> 1700 (tizleşir)
        up = chirp(F_LOW, F_HIGH, PHASE)
        i = int(SR * t0)
        y[i:i + len(up)] += up
        # aşağı faz: perde 1700 -> 300 (kalınlaşır)
        down = chirp(F_HIGH, F_LOW, PHASE)
        j = int(SR * (t0 + PHASE + PAUSE))
        y[j:j + len(down)] += down
    return y


def write_wav(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ============ GÖRÜNTÜ ============
def make_base_frame():
    """Siyah zemin + 20x20 nokta ızgarası (kare alanın içinde, ortalı)."""
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = BG
    left = (W - H) // 2
    step = H // GRID
    for i in range(GRID):
        for j in range(GRID):
            x = left + step // 2 + i * step
            y = step // 2 + j * step
            img[y - 3:y + 4, x - 3:x + 4] = DOT_COLOR
    return img


BASE = make_base_frame()
CX = W // 2
Y_BOTTOM = H // 2 + TRAJ // 2
Y_TOP = H // 2 - TRAJ // 2


def ball_y(t):
    """Topun merkezinin dikey konumu; sabit hız, uçlarda 50 ms duraklama."""
    if t < LEAD:
        return Y_BOTTOM
    tc = (t - LEAD) % CYCLE
    if tc < PHASE:                                   # yukarı
        return Y_BOTTOM - TRAJ * (tc / PHASE)
    if tc < PHASE + PAUSE:                           # üstte bekle
        return Y_TOP
    if tc < 2 * PHASE + PAUSE:                       # aşağı
        return Y_TOP + TRAJ * ((tc - PHASE - PAUSE) / PHASE)
    return Y_BOTTOM                                  # altta bekle


def frame_at(t):
    img = BASE.copy()
    cy = int(ball_y(t))
    y0, y1 = cy - BALL_R, cy + BALL_R + 1
    x0, x1 = CX - BALL_R, CX + BALL_R + 1
    yy, xx = np.ogrid[y0:y1, x0:x1]
    mask = (xx - CX) ** 2 + (yy - cy) ** 2 <= BALL_R ** 2
    region = img[y0:y1, x0:x1]
    region[mask] = BALL_COLOR                        # top noktaları örter
    return img


# ============ VİDEO ============
def render(name, outdir="output"):
    os.makedirs(outdir, exist_ok=True)
    total = LEAD + N_CYCLES * CYCLE + LEAD

    wav_path = os.path.join(outdir, name + ".wav")
    mp4_path = os.path.join(outdir, name + ".mp4")
    write_wav(wav_path, build_audio(total))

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
            p.stdin.write(frame_at(i / FPS).tobytes())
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
    render("dikey_uyumlu")
