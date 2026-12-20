import io
import random
import wave
import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# ==========================================
# 1. SAYFA AYARLARI & MODERN TASARIM (CSS)
# ==========================================
st.set_page_config(
    page_title="DuyMat — Erişilebilir Matematik Platformu",
    page_icon="🔊",
    layout="wide",
)

st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #0284C7 0%, #0EA5E9 52%, #10B981 100%);
        border-radius: 18px;
        padding: 24px 28px;
        margin-bottom: 16px;
        box-shadow: 0 12px 28px rgba(2, 132, 199, 0.22);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.22);
        color: #FFFFFF;
        border: 1px solid rgba(255, 255, 255, 0.45);
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 32px;
        font-weight: 800;
        color: #FFFFFF !important;
        margin: 0;
        line-height: 1.2;
    }
    .hero-sub {
        color: #F0F9FF;
        font-size: 15px;
        margin-top: 8px;
        margin-bottom: 0;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 14px;
    }
    .kpi-label {
        font-size: 12px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .kpi-value {
        font-size: 19px;
        font-weight: 800;
        color: #0F172A;
        margin-top: 3px;
    }
    .hidden-box {
        height: 330px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        border: 2px dashed #38BDF8;
        border-radius: 16px;
        background: #F0F9FF;
        color: #0369A1;
        text-align: center;
        padding: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 2. SONİFİKASYON MOTORU
# ==========================================
SECENEKLER = ["Kare", "Dikdörtgen", "Üçgen", "Çember"]

SEKIL_BILGI = {
    "Kare": (4, 4, "4 eşit kenar → 4 eşit aralıklı tık"),
    "Dikdörtgen": (4, 4, "2 uzun + 2 kısa kenar → daha uzun süre ve ritim farkı"),
    "Üçgen": (3, 3, "3 kenar → 3 belirgin köşe tıkı"),
    "Eşkenar Üçgen": (3, 3, "3 eşit kenar ve eşit eğim"),
    "İkizkenar Üçgen": (3, 3, "2 dik uzun kenar + 1 kısa taban"),
    "Çeşitkenar Üçgen": (3, 3, "3 farklı uzunluk ve eğim"),
    "Beşgen": (5, 5, "5 kenar → hızlı ritmik geçişler"),
    "Altıgen": (6, 6, "6 kenar → dairesel akışa yaklaşım"),
    "Sekizgen": (8, 8, "8 kenar → yumuşak çokgen tınısı"),
    "Çember": (0, 0, "Köşe tıkı yok → kesintisiz eğri"),
}

SEKIL_SURE_CARPANI = {
    "Kare": 1.0,
    "Dikdörtgen": 1.35,
    "Üçgen": 0.9,
    "Eşkenar Üçgen": 0.95,
    "İkizkenar Üçgen": 1.0,
    "Çeşitkenar Üçgen": 1.05,
    "Beşgen": 1.05,
    "Altıgen": 1.1,
    "Sekizgen": 1.15,
    "Çember": 1.05,
}

CISIM_3B_BILGI = {
    "Küp": (6, 8, 12, False, "6 eş yüz (marimba), 8 köşe (tık), 12 ayrıt (ritmik ton). Yuvarlanmaz."),
    "Kare Prizma": (6, 8, 12, False, "2 kare + 4 dikdörtgen yüz, 8 köşe, 12 ayrıt. Yuvarlanmaz."),
    "Dikdörtgenler Prizması": (6, 8, 12, False, "6 dikdörtgen yüz, 8 köşe, 12 ayrıt. Yuvarlanmaz."),
    "Üçgen Prizma": (5, 6, 9, False, "5 yüz, 6 köşe, 9 ayrıt. Yuvarlanmaz."),
    "Silindir": (3, 0, 2, True, "2 daire + 1 eğri yüz (3 yüz), köşe yok, 2 ayrıt. Yan yüzeyde yuvarlanır."),
    "Küre": (1, 0, 0, True, "1 eğri yüzey, köşe ve ayrıt yok. Her yöne pürüzsüz yuvarlanır."),
}

RENK_SOZLUGU = {
    "mavi": "#0284C7",
    "yeşil": "#10B981",
    "yesil": "#10B981",
    "kırmızı": "#EF4444",
    "kirmizi": "#EF4444",
    "sarı": "#FACC15",
    "sari": "#FACC15",
    "mor": "#8B5CF6",
    "turuncu": "#F97316",
    "pembe": "#EC4899",
    "siyah": "#1E293B",
    "gri": "#64748B",
    "lacivert": "#1D4ED8",
    "turkuaz": "#06B6D4",
    "kahverengi": "#92400E",
}
YEDEK_PALET = ["#0284C7", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899", "#06B6D4"]


def kategori_renkleri_uret(kategoriler):
    renkler = []
    for idx, ad in enumerate(kategoriler):
        anahtar = str(ad).strip().lower()
        eslesen = next((hex_kodu for isim, hex_kodu in RENK_SOZLUGU.items() if isim in anahtar), None)
        renkler.append(eslesen or YEDEK_PALET[idx % len(YEDEK_PALET)])
    return renkler


def geometrik_sekil_uret(sekil_adi, nokta_sayisi=360):
    kose_idx = []
    if sekil_adi == "Kare":
        n = nokta_sayisi // 4
        ust = np.column_stack([np.linspace(-1, 1, n), np.ones(n)])
        sag = np.column_stack([np.ones(n), np.linspace(1, -1, n)])
        alt = np.column_stack([np.linspace(1, -1, n), -np.ones(n)])
        sol = np.column_stack([-np.ones(n), np.linspace(-1, 1, n)])
        pts = np.vstack([ust, sag, alt, sol])
        kose_idx = [0, n, 2 * n, 3 * n]
    elif sekil_adi == "Dikdörtgen":
        nu = int(nokta_sayisi * 0.35)
        nk = int(nokta_sayisi * 0.15)
        ust = np.column_stack([np.linspace(-2, 2, nu), np.ones(nu) * 0.7])
        sag = np.column_stack([np.ones(nk) * 2, np.linspace(0.7, -0.7, nk)])
        alt = np.column_stack([np.linspace(2, -2, nu), -np.ones(nu) * 0.7])
        sol = np.column_stack([-np.ones(nk) * 2, np.linspace(-0.7, 0.7, nk)])
        pts = np.vstack([ust, sag, alt, sol])
        kose_idx = [0, nu, nu + nk, 2 * nu + nk]
    elif sekil_adi in ["Üçgen", "Eşkenar Üçgen"]:
        n = nokta_sayisi // 3
        k1 = np.column_stack([np.linspace(-1, 0, n), np.linspace(-0.8, 1.0, n)])
        k2 = np.column_stack([np.linspace(0, 1, n), np.linspace(1.0, -0.8, n)])
        k3 = np.column_stack([np.linspace(1, -1, n), np.ones(n) * -0.8])
        pts = np.vstack([k1, k2, k3])
        kose_idx = [0, n, 2 * n]
    elif sekil_adi == "İkizkenar Üçgen":
        n = nokta_sayisi // 3
        k1 = np.column_stack([np.linspace(-0.7, 0, n), np.linspace(-1.0, 1.4, n)])
        k2 = np.column_stack([np.linspace(0, 0.7, n), np.linspace(1.4, -1.0, n)])
        k3 = np.column_stack([np.linspace(0.7, -0.7, n), np.ones(n) * -1.0])
        pts = np.vstack([k1, k2, k3])
        kose_idx = [0, n, 2 * n]
    elif sekil_adi == "Çeşitkenar Üçgen":
        n = nokta_sayisi // 3
        k1 = np.column_stack([np.linspace(-1.2, -0.2, n), np.linspace(-0.8, 1.1, n)])
        k2 = np.column_stack([np.linspace(-0.2, 1.4, n), np.linspace(1.1, -0.8, n)])
        k3 = np.column_stack([np.linspace(1.4, -1.2, n), np.ones(n) * -0.8])
        pts = np.vstack([k1, k2, k3])
        kose_idx = [0, n, 2 * n]
    elif sekil_adi in ["Beşgen", "Altıgen", "Sekizgen"]:
        kenar_map = {"Beşgen": 5, "Altıgen": 6, "Sekizgen": 8}
        k = kenar_map[sekil_adi]
        aci = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, k + 1)
        vx, vy = np.cos(aci), np.sin(aci)
        seg = nokta_sayisi // k
        xs, ys = [], []
        for i in range(k):
            xs.append(np.linspace(vx[i], vx[i + 1], seg, endpoint=False))
            ys.append(np.linspace(vy[i], vy[i + 1], seg, endpoint=False))
            kose_idx.append(i * seg)
        pts = np.column_stack([np.concatenate(xs), np.concatenate(ys)])
    else:  # Çember
        aci = np.linspace(np.pi / 2, -3 * np.pi / 2, nokta_sayisi)
        pts = np.column_stack([np.cos(aci), np.sin(aci)])
        kose_idx = []
    return pts[:, 0], pts[:, 1], kose_idx


def cisim_3b_ses_uret(cisim_adi, sr=44100):
    yuz, kose, ayrit, yuvarlanir, _ = CISIM_3B_BILGI[cisim_adi]
    parcalar = []
    kisa_bosluk = np.zeros(int(sr * 0.08))
    grup_bosluk = np.zeros(int(sr * 0.30))

    for _ in range(yuz):
        n = int(sr * 0.14)
        t = np.arange(n) / sr
        ton = 0.55 * np.sin(2 * np.pi * 330.0 * t) * np.exp(-t * 14)
        parcalar.extend([ton, kisa_bosluk])
    parcalar.append(grup_bosluk)

    for _ in range(kose):
        n = int(sr * 0.07)
        t = np.arange(n) / sr
        tik = 0.55 * np.sin(2 * np.pi * 1100.0 * t) * np.exp(-t * 55)
        parcalar.extend([tik, np.zeros(int(sr * 0.06))])
    if kose > 0:
        parcalar.append(grup_bosluk)

    for _ in range(ayrit):
        n = int(sr * 0.08)
        t = np.arange(n) / sr
        ayr = 0.45 * np.sin(2 * np.pi * 660.0 * t) * np.exp(-t * 24)
        parcalar.extend([ayr, np.zeros(int(sr * 0.05))])

    if yuvarlanir:
        parcalar.append(grup_bosluk)
        n = int(sr * 0.9)
        t = np.linspace(0, 1, n)
        freq = 320.0 + 180.0 * np.sin(2 * np.pi * 2.5 * t)
        faz = 2 * np.pi * np.cumsum(freq) / sr
        yuvar = 0.45 * np.sin(faz)
        fade = int(sr * 0.05)
        yuvar[:fade] *= np.linspace(0, 1, fade)
        yuvar[-fade:] *= np.linspace(1, 0, fade)
        parcalar.append(yuvar)

    tam_ses = np.concatenate(parcalar)
    ses_int16 = (np.clip(tam_ses, -1.0, 1.0) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(ses_int16.tobytes())
    buf.seek(0)
    return buf


def cisim_3b_grafik_uret(cisim_adi):
    fig = go.Figure()
    if cisim_adi in ["Küp", "Kare Prizma", "Dikdörtgenler Prizması"]:
        if cisim_adi == "Küp":
            sx, sy, sz = 1.0, 1.0, 1.0
        elif cisim_adi == "Kare Prizma":
            sx, sy, sz = 0.85, 0.85, 1.6
        else:
            sx, sy, sz = 1.5, 0.8, 1.0

        x = [0, sx, sx, 0, 0, sx, sx, 0]
        y = [0, 0, sy, sy, 0, 0, sy, sy]
        z = [0, 0, 0, 0, sz, sz, sz, sz]
        i = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
        j = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3]
        k = [0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6]
        fig.add_trace(
            go.Mesh3d(x=x, y=y, z=z, i=i, j=j, k=k, color="#10B981", opacity=0.75, name=cisim_adi)
        )
        fig.add_trace(
            go.Scatter3d(
                x=x, y=y, z=z, mode="markers", marker=dict(size=6, color="#EF4444"), name="Köşeler (8)"
            )
        )
    elif cisim_adi == "Üçgen Prizma":
        x = [0, 1.4, 0.7, 0, 1.4, 0.7]
        y = [0, 0, 1.2, 0, 0, 1.2]
        z = [0, 0, 0, 1.5, 1.5, 1.5]
        i = [0, 3, 0, 0, 1, 1, 2, 2]
        j = [1, 4, 1, 4, 2, 5, 0, 3]
        k = [2, 5, 4, 3, 5, 4, 3, 5]
        fig.add_trace(
            go.Mesh3d(x=x, y=y, z=z, i=i, j=j, k=k, color="#0EA5E9", opacity=0.78, name=cisim_adi)
        )
        fig.add_trace(
            go.Scatter3d(
                x=x, y=y, z=z, mode="markers", marker=dict(size=6, color="#EF4444"), name="Köşeler (6)"
            )
        )
    elif cisim_adi == "Silindir":
        theta = np.linspace(0, 2 * np.pi, 40)
        z_line = np.linspace(0, 2.0, 20)
        theta_g, z_g = np.meshgrid(theta, z_line)
        x_g = np.cos(theta_g)
        y_g = np.sin(theta_g)
        fig.add_trace(
            go.Surface(x=x_g, y=y_g, z=z_g, colorscale="Teal", showscale=False, opacity=0.88)
        )
    else:  # Küre
        u = np.linspace(0, 2 * np.pi, 40)
        v = np.linspace(0, np.pi, 25)
        x_g = np.outer(np.cos(u), np.sin(v))
        y_g = np.outer(np.sin(u), np.sin(v))
        z_g = np.outer(np.ones(np.size(u)), np.cos(v))
        fig.add_trace(
            go.Surface(x=x_g, y=y_g, z=z_g, colorscale="Blues", showscale=False, opacity=0.92)
        )

    fig.update_layout(
        title=f"3B Etkileşimli Model: {cisim_adi} (Döndürmek için sürükleyin)",
        height=390,
        margin=dict(l=0, r=0, t=40, b=0),
        scene=dict(aspectmode="data"),
        paper_bgcolor="#FFFFFF",
    )
    return fig


def aci_uret(aci_turu, nokta_sayisi=240):
    n = nokta_sayisi // 2
    taban = np.column_stack([np.linspace(0, 1.5, n), np.zeros(n)])
    if aci_turu == "Dar Açı (45°)":
        derece = np.deg2rad(45)
    elif aci_turu == "Dik Açı (90°)":
        derece = np.deg2rad(90)
    elif aci_turu == "Geniş Açı (135°)":
        derece = np.deg2rad(135)
    else:
        derece = np.deg2rad(180)
    kol = np.column_stack(
        [np.linspace(0, 1.5 * np.cos(derece), n), np.linspace(0, 1.5 * np.sin(derece), n)]
    )
    pts = np.vstack([taban[::-1], kol])
    return pts[:, 0], pts[:, 1], [n]


def cizgi_ses_uret(cizgi_turu, sure_sn=3.0, sr=44100):
    n = int(sure_sn * sr)
    t = np.arange(n) / sr
    temel = 0.50 * np.sin(2 * np.pi * 440.0 * t) + 0.12 * np.sin(2 * np.pi * 880.0 * t)

    tik_len = int(sr * 0.045)
    t_tik = np.arange(tik_len) / sr
    tik = 0.60 * np.sin(2 * np.pi * 1050.0 * t_tik) * np.exp(-t_tik * 90)

    env = np.ones(n)
    fade_kisa = int(sr * 0.03)
    fade_uzun = int(sr * 0.90)

    if cizgi_turu == "Doğru Parçası":
        env[:fade_kisa] = np.linspace(0, 1, fade_kisa)
        env[-fade_kisa:] = np.linspace(1, 0, fade_kisa)
        ses = temel * env
        ses[:tik_len] += tik
        ses[-tik_len:] += tik
        aciklama = "Başta ve sonda net **tık (uç nokta)** sesi var; iki ucu da sınırlıdır."
        x_plot, y_plot = [-1.5, 1.5], [0, 0]
    elif cizgi_turu == "Işın":
        env[:fade_kisa] = np.linspace(0, 1, fade_kisa)
        env[-fade_uzun:] = np.linspace(1, 0.02, fade_uzun)
        ses = temel * env
        ses[:tik_len] += tik
        aciklama = "Başlangıçta net **tık** var, sonunda ise ses **uzaklaşarak kaybolur** (sonsuza gider)."
        x_plot, y_plot = [-1.5, 2.0], [0, 0]
    else:
        env[:fade_uzun] = np.linspace(0.02, 1, fade_uzun)
        env[-fade_uzun:] = np.linspace(1, 0.02, fade_uzun)
        ses = temel * env
        aciklama = "Uç noktası (tık) **yoktur**. Ses uzaktan belirir ve diğer yöne doğru uzaklaşarak kaybolur."
        x_plot, y_plot = [-2.0, 2.0], [0, 0]

    ses = np.clip(ses, -1.0, 1.0)
    ses_int16 = (ses * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(ses_int16.tobytes())
    buf.seek(0)
    return buf, x_plot, y_plot, aciklama


def simetri_ses_uret(simetrik_mi=True, sure_sn=2.8, sr=44100):
    n = int(sure_sn * sr)
    t_norm = np.linspace(0, 1, n)
    if simetrik_mi:
        y_sol = np.sin(np.pi * t_norm) * 0.8 + 0.2
        y_sag = y_sol.copy()
        aciklama = (
            "**Simetrik!** Sol kulak ve sağ kulak **birebir aynı sesi** veriyor "
            "(ayna görüntüsü). Kulaklık takarak dinleyin."
        )
    else:
        y_sol = np.sin(np.pi * t_norm) * 0.8 + 0.2
        y_sag = 1.0 - (t_norm * 0.85)
        aciklama = (
            "**Simetrik Değil!** Sol kulak ile sağ kulaktan gelen sesin **yönü ve tizliği farklı**. "
            "Katlandığında üst üste çakışmaz."
        )

    f_sol = 280.0 + y_sol * 460.0
    f_sag = 280.0 + y_sag * 460.0
    faz_sol = 2 * np.pi * np.cumsum(f_sol) / sr
    faz_sag = 2 * np.pi * np.cumsum(f_sag) / sr

    sol = 0.55 * np.sin(faz_sol)
    sag = 0.55 * np.sin(faz_sag)
    fade = int(sr * 0.04)
    env = np.ones(n)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)

    sol_i16 = (np.clip(sol * env, -1.0, 1.0) * 32767).astype(np.int16)
    sag_i16 = (np.clip(sag * env, -1.0, 1.0) * 32767).astype(np.int16)
    interleaved = np.empty(n * 2, dtype=np.int16)
    interleaved[0::2] = sol_i16
    interleaved[1::2] = sag_i16

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(interleaved.tobytes())
    buf.seek(0)
    return buf, y_sol, y_sag, aciklama


def sekil_efektif_sure(sekil_adi, sure_sn):
    return sure_sn * SEKIL_SURE_CARPANI.get(sekil_adi, 1.0)


def gelismis_ses_uret(
    x_degerleri,
    y_degerleri,
    kose_idx=None,
    sure_sn=3.0,
    sr=44100,
    min_hz=260.0,
    max_hz=780.0,
    kose_tiki=True,
    stereo=False,
    sekil_adi=None,
):
    efektif_sure = sekil_efektif_sure(sekil_adi, sure_sn) if sekil_adi else sure_sn
    toplam_ornek = max(1, int(efektif_sure * sr))
    t_idx = np.linspace(0, len(y_degerleri) - 1, toplam_ornek)
    y_interp = np.interp(t_idx, np.arange(len(y_degerleri)), y_degerleri)
    x_interp = np.interp(t_idx, np.arange(len(x_degerleri)), x_degerleri)

    y_min, y_max = np.min(y_interp), np.max(y_interp)
    y_norm = np.full_like(y_interp, 0.5) if np.isclose(y_max, y_min) else (y_interp - y_min) / (y_max - y_min)

    frekans = min_hz + y_norm * (max_hz - min_hz)
    if sekil_adi == "Dikdörtgen":
        dx = np.abs(np.gradient(x_interp))
        dy = np.abs(np.gradient(y_interp))
        yatay_maske = dx >= dy
        frekans = np.where(yatay_maske, frekans * 0.88, frekans * 1.18)

    faz = 2 * np.pi * np.cumsum(frekans) / sr
    ses = 0.55 * np.sin(faz) + 0.12 * np.sin(2 * faz)

    if kose_tiki and kose_idx:
        tik_len = int(sr * 0.032)
        t_tik = np.arange(tik_len) / sr
        for idx in kose_idx:
            pos = int((idx / max(1, len(y_degerleri))) * toplam_ornek)
            if 0 <= pos < toplam_ornek - tik_len:
                tik_hz = 1150.0
                if sekil_adi == "Dikdörtgen":
                    tik_hz = 1350.0 if (pos // max(1, toplam_ornek // 4)) % 2 == 0 else 950.0
                tik_dalgasi = 0.55 * np.sin(2 * np.pi * tik_hz * t_tik) * np.exp(-t_tik * 140)
                ses[pos : pos + tik_len] += tik_dalgasi

    fade = min(int(sr * 0.03), toplam_ornek // 4)
    env = np.ones(toplam_ornek)
    if fade > 0:
        env[:fade] = np.linspace(0, 1, fade)
        env[-fade:] = np.linspace(1, 0, fade)
    ses = np.clip(ses * env, -1.0, 1.0)

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        if stereo:
            x_min, x_max = np.min(x_interp), np.max(x_interp)
            pan = np.full_like(x_interp, 0.5) if np.isclose(x_max, x_min) else (x_interp - x_min) / (x_max - x_min)
            sol = (ses * np.sqrt(1.0 - pan) * 32767).astype(np.int16)
            sag = (ses * np.sqrt(pan) * 32767).astype(np.int16)
            interleaved = np.empty(toplam_ornek * 2, dtype=np.int16)
            interleaved[0::2] = sol
            interleaved[1::2] = sag
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(interleaved.tobytes())
        else:
            ses_int16 = (ses * 32767).astype(np.int16)
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(ses_int16.tobytes())
    buf.seek(0)
    return buf, frekans


def sutun_grafik_ses_uret(degerler, sutun_sn=0.60, bosluk_sn=0.22, sr=44100):
    v_min, v_max = 0.0, max(degerler) if max(degerler) > 0 else 1.0
    parcalar = []
    bosluk = np.zeros(int(bosluk_sn * sr))
    for d in degerler:
        n = int(sutun_sn * sr)
        norm = (d - v_min) / (v_max - v_min)
        frekans = 260.0 + norm * 520.0
        t = np.arange(n) / sr
        ton = 0.60 * np.sin(2 * np.pi * frekans * t)
        fade = int(sr * 0.025)
        ton[:fade] *= np.linspace(0, 1, fade)
        ton[-fade:] *= np.linspace(1, 0, fade)
        parcalar.append(ton)
        parcalar.append(bosluk)
    tam_ses = np.concatenate(parcalar)
    ses_int16 = (np.clip(tam_ses, -1.0, 1.0) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(ses_int16.tobytes())
    buf.seek(0)
    return buf


def geri_bildirim_ses_uret(dogru_mu=True, sr=44100):
    if dogru_mu:
        notalar = [(523.25, 0.11), (659.25, 0.11), (783.99, 0.24)]  # C5 - E5 - G5
    else:
        notalar = [(293.66, 0.16), (220.00, 0.26)]  # D4 - A3

    parcalar = []
    bosluk = np.zeros(int(sr * 0.03))
    for freq, sure in notalar:
        n = int(sure * sr)
        t = np.arange(n) / sr
        ton = 0.45 * np.sin(2 * np.pi * freq * t) + 0.10 * np.sin(4 * np.pi * freq * t)
        fade = int(sr * 0.015)
        if n > fade * 2:
            ton[:fade] *= np.linspace(0, 1, fade)
            ton[-fade:] *= np.linspace(1, 0, fade)
        parcalar.extend([ton, bosluk])

    tam_ses = np.concatenate(parcalar)
    ses_int16 = (np.clip(tam_ses, -1.0, 1.0) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(ses_int16.tobytes())
    buf.seek(0)
    return buf


# ==========================================
# SESSION STATE & OTOMATİK SESLİ CEVAP
# ==========================================
if "quiz_sekil" not in st.session_state:
    st.session_state.quiz_sekil = random.choice(SECENEKLER)
if "quiz_dogru" not in st.session_state:
    st.session_state.quiz_dogru = 0
if "quiz_toplam" not in st.session_state:
    st.session_state.quiz_toplam = 0
if "quiz_geri_bildirim" not in st.session_state:
    st.session_state.quiz_geri_bildirim = None
if "son_ses_id" not in st.session_state:
    st.session_state.son_ses_id = ""


def quiz_cevabi_isle(opt, kaynak="buton"):
    st.session_state.quiz_toplam += 1
    dogru_mu = opt == st.session_state.quiz_sekil
    if dogru_mu:
        st.session_state.quiz_dogru += 1
        mesaj = f"✅ Doğru ({kaynak})! Bu ses **{st.session_state.quiz_sekil}** şekline aitti."
    else:
        mesaj = f"❌ Yanlış ({kaynak})! Doğru cevap **{st.session_state.quiz_sekil}** idi."

    st.session_state.quiz_geri_bildirim = {
        "dogru_mu": dogru_mu,
        "mesaj": mesaj,
        "ses": geri_bildirim_ses_uret(dogru_mu).getvalue(),
    }
    st.session_state.quiz_sekil = random.choice(SECENEKLER)
    st.rerun()


_q_cevap = st.query_params.get("ses_cevap")
_q_id = st.query_params.get("ses_id", "")
if _q_cevap in SECENEKLER and _q_id and _q_id != st.session_state.son_ses_id:
    st.session_state.son_ses_id = _q_id
    st.query_params.clear()
    quiz_cevabi_isle(_q_cevap, kaynak="sesli")

# ==========================================
# 3. SOL PANEL (DUYMAT & SES AYARLARI)
# ==========================================
with st.sidebar:
    st.markdown("### 🔊 DuyMat Modülü")
    st.success("DuyMat Sonifikasyon: Aktif")
    st.divider()
    st.markdown("### 🎛️ Erişilebilirlik & Ses Ayarı")
    ses_modu = st.radio("Ses Çıkışı:", ["Hoparlör (Mono)", "Kulaklık (Stereo Pan)"], index=0)
    stereo_aktif = "Stereo" in ses_modu
    hiz_secim = st.select_slider(
        "Anlatım Hızı:",
        options=["Yavaş (4.5 sn)", "Normal (3.0 sn)", "Hızlı (2.0 sn)"],
        value="Normal (3.0 sn)",
    )
    hiz_map = {"Yavaş (4.5 sn)": 4.5, "Normal (3.0 sn)": 3.0, "Hızlı (2.0 sn)": 2.0}
    aktif_sure = hiz_map[hiz_secim]
    kose_tiki_aktif = st.toggle(
        "Köşe Tık Vurgusu",
        value=True,
        help="Köşeli şekillerde her köşede ayırt edici tık sesi çalar.",
    )
    st.divider()
    st.caption("**Kapsam:** İlkokul 1–4. Sınıf Matematik (2B + 3B)")

# ==========================================
# 4. ANA BAŞLIK & KPI ŞERİDİ
# ==========================================
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-badge">● Kapsayıcı Eğitim & DuyMat Platformu</div>
        <h1 class="hero-title">🔊 DuyMat: İlkokul Matematik Sonifikasyon Platformu</h1>
        <p class="hero-sub">Görme engelli ilkokul öğrencileri için 2B/3B geometri, simetri, açı ve veri okuma sonifikasyon sistemi.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown('<div class="kpi-card"><div class="kpi-label">Müfredat</div><div class="kpi-value">1–4. Sınıf (2B + 3B)</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown('<div class="kpi-card"><div class="kpi-label">Ek Donanım</div><div class="kpi-value">0 TL (Tarayıcı)</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown('<div class="kpi-card"><div class="kpi-label">Ses Motoru</div><div class="kpi-value">Frekans + Tık + Stereo</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Alıştırma Skoru</div><div class="kpi-value">{st.session_state.quiz_dogru} / {st.session_state.quiz_toplam}</div></div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(
    [
        "🔷 1. Müfredat & Canlı Sonifikasyon",
        "👩‍🏫 2. Öğretmen Stüdyosu (Özel İçerik)",
        "🎯 3. İşitsel Alıştırma & Sınav",
    ]
)

# --- SEKME 1: MÜFREDAT & SONİFİKASYON ---
with tab1:
    sinif = st.selectbox(
        "Sınıf ve Öğrenme Alanı Seçin:",
        [
            "1. Sınıf — Nesnelerin Geometrisi (Üçgen, Kare, Dikdörtgen, Çember)",
            "2. Sınıf — 2B Şekiller, 3B Cisimler & Nesne Grafiği",
            "3. Sınıf — Çokgenler, 3B Ses Laboratuvarı, Çizgiler & Simetri",
            "4. Sınıf — Üçgen Çeşitleri, Açılar & Sütun Grafiği",
        ],
    )

    col1, col2 = st.columns([1.0, 1.25], gap="large")
    frekans_egrisi = None
    grafik_tipi = "sekil"

    with col1:
        if "1. Sınıf" in sinif:
            secim = st.selectbox("2B Düzlemsel Şekil:", ["Kare", "Dikdörtgen", "Üçgen", "Çember"])
            gizle = st.toggle("🙈 Odak Modu (Sadece Dinle)", value=False)
            x, y, koseler = geometrik_sekil_uret(secim)
            ses, frekans_egrisi = gelismis_ses_uret(
                x, y, koseler, sure_sn=aktif_sure, kose_tiki=kose_tiki_aktif, stereo=stereo_aktif, sekil_adi=secim
            )
            aciklama = SEKIL_BILGI[secim][2]

        elif "2. Sınıf" in sinif:
            mod = st.radio(
                "Alt Konu:", ["2B Şekiller", "3B Cisimler", "Nesne Grafiği"], horizontal=True
            )
            gizle = st.toggle("🙈 Odak Modu (Sadece Dinle)", value=False)
            if mod == "2B Şekiller":
                secim = st.selectbox("Şekil:", ["Kare", "Dikdörtgen", "Üçgen", "Çember"])
                x, y, koseler = geometrik_sekil_uret(secim)
                ses, frekans_egrisi = gelismis_ses_uret(
                    x, y, koseler, sure_sn=aktif_sure, kose_tiki=kose_tiki_aktif, stereo=stereo_aktif, sekil_adi=secim
                )
                aciklama = SEKIL_BILGI[secim][2]
            elif mod == "3B Cisimler":
                secim = st.selectbox("3B Geometrik Cisim:", list(CISIM_3B_BILGI.keys()))
                ses = cisim_3b_ses_uret(secim)
                aciklama = CISIM_3B_BILGI[secim][4]
                grafik_tipi = "3b"
            else:
                kategoriler = ["Kedi", "Köpek", "Kuş", "Balık"]
                degerler = [4, 7, 2, 5]
                secim = "Nesne Grafiği"
                ses = sutun_grafik_ses_uret(degerler)
                grafik_tipi = "bar"
                aciklama = "Soldan sağa her nota bir grubu temsil eder; tiz ses = daha fazla."

        elif "3. Sınıf" in sinif:
            mod = st.radio(
                "3. Sınıf Alt Konu:",
                ["2B Çokgenler", "3B Ses Laboratuvarı", "Doğru / Işın / Doğru Parçası", "Simetri (Stereo)"],
                horizontal=True,
            )
            gizle = st.toggle("🙈 Odak Modu (Sadece Dinle)", value=False)
            if mod == "2B Çokgenler":
                secim = st.selectbox("2B Çokgenler:", ["Beşgen", "Altıgen", "Sekizgen", "Kare"])
                x, y, koseler = geometrik_sekil_uret(secim)
                ses, frekans_egrisi = gelismis_ses_uret(
                    x, y, koseler, sure_sn=aktif_sure, kose_tiki=kose_tiki_aktif, stereo=stereo_aktif, sekil_adi=secim
                )
                aciklama = SEKIL_BILGI[secim][2]
            elif mod == "3B Ses Laboratuvarı":
                secim = st.selectbox("3B Geometrik Cisim:", list(CISIM_3B_BILGI.keys()))
                ses = cisim_3b_ses_uret(secim)
                aciklama = CISIM_3B_BILGI[secim][4]
                grafik_tipi = "3b"
            elif mod == "Doğru / Işın / Doğru Parçası":
                secim = st.selectbox("Çizgi Türü:", ["Doğru Parçası", "Işın", "Doğru"])
                ses, cx, cy, aciklama = cizgi_ses_uret(secim, sure_sn=aktif_sure)
                grafik_tipi = "cizgi"
            else:
                sim_secim = st.radio(
                    "Simetri Durumu:",
                    ["Simetrik (Sol = Sağ)", "Simetrik Değil (Sol ≠ Sağ)"],
                    horizontal=True,
                )
                simetrik_mi = "Simetrik (" in sim_secim
                secim = sim_secim
                ses, y_sol, y_sag, aciklama = simetri_ses_uret(simetrik_mi, sure_sn=aktif_sure)
                grafik_tipi = "simetri"

        else:
            mod = st.radio(
                "4. Sınıf Alt Konu:",
                ["Üçgen Çeşitleri", "Açılar (45°–180°)", "Sütun Grafiği"],
                horizontal=True,
            )
            gizle = st.toggle("🙈 Odak Modu (Sadece Dinle)", value=False)
            if mod == "Üçgen Çeşitleri":
                secim = st.selectbox("Üçgen:", ["Eşkenar Üçgen", "İkizkenar Üçgen", "Çeşitkenar Üçgen"])
                x, y, koseler = geometrik_sekil_uret(secim)
                ses, frekans_egrisi = gelismis_ses_uret(
                    x, y, koseler, sure_sn=aktif_sure, kose_tiki=kose_tiki_aktif, stereo=stereo_aktif, sekil_adi=secim
                )
                aciklama = SEKIL_BILGI[secim][2]
            elif mod == "Açılar (45°–180°)":
                secim = st.selectbox(
                    "Açı Türü:",
                    ["Dar Açı (45°)", "Dik Açı (90°)", "Geniş Açı (135°)", "Doğru Açı (180°)"],
                )
                x, y, koseler = aci_uret(secim)
                ses, frekans_egrisi = gelismis_ses_uret(
                    x, y, koseler, sure_sn=aktif_sure, kose_tiki=kose_tiki_aktif, stereo=stereo_aktif
                )
                aciklama = "Açı büyüdükçe kolun uç noktasındaki frekans (tizlik) değişir."
            else:
                kategoriler = ["Elma", "Muz", "Çilek", "Portakal"]
                c1, c2, c3, c4 = st.columns(4)
                degerler = [
                    c1.number_input("Elma", 1, 10, 3),
                    c2.number_input("Muz", 1, 10, 8),
                    c3.number_input("Çilek", 1, 10, 5),
                    c4.number_input("Portakal", 1, 10, 10),
                ]
                secim = "4. Sınıf Sütun Grafiği"
                ses = sutun_grafik_ses_uret(degerler)
                grafik_tipi = "bar"
                aciklama = "Her sütun soldan sağa sırayla çalar; en tiz ses en yüksek sütundur."

        ses_etiket = "Stereo (Sol/Sağ Kulak)" if grafik_tipi == "simetri" else ses_modu
        st.markdown(f"#### 🎧 Ses Çıkışı ({ses_etiket})")
        st.audio(ses, format="audio/wav")
        st.download_button(
            label="📥 Bu Sesi Ders Materyali Olarak İndir (.wav)",
            data=ses,
            file_name=f"duymat_{secim.lower().replace(' ', '_').replace('/', '_')}.wav",
            mime="audio/wav",
            use_container_width=True,
        )
        st.info(aciklama)

        if grafik_tipi == "sekil" and secim in SEKIL_BILGI:
            kenar, kose, _ = SEKIL_BILGI[secim]
            gosterilen_sure = sekil_efektif_sure(secim, aktif_sure)
            m1, m2, m3 = st.columns(3)
            m1.metric("Kenar", "Eğri" if kenar == 0 else str(kenar))
            m2.metric("Köşe", "Yok" if kose == 0 else str(kose))
            m3.metric("Süre", f"{gosterilen_sure:.1f} sn")

    with col2:
        if gizle:
            st.markdown(
                """
                <div class="hidden-box">
                    <div style="font-size:44px; margin-bottom:10px;">🎧</div>
                    <div style="font-size:20px; font-weight:700;">Odak Modu Aktif</div>
                    <div style="font-size:14px; margin-top:6px;">Sadece sesi dinleyip şekli veya cismi zihninizde canlandırın.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        elif grafik_tipi == "3b":
            st.plotly_chart(cisim_3b_grafik_uret(secim), use_container_width=True)
            st.caption("🎵 **Ses Kodlaması:** 1. grup yumuşak bas = Yüz  |  2. grup tiz tık = Köşe  |  3. grup ritmik ton = Ayrıt")
        elif grafik_tipi == "cizgi":
            fig_c = go.Figure()
            fig_c.add_trace(go.Scatter(x=cx, y=cy, mode="lines", line=dict(width=8, color="#0284C7"), name=secim))
            if secim == "Doğru Parçası":
                fig_c.add_trace(
                    go.Scatter(
                        x=[-1.5, 1.5], y=[0, 0], mode="markers",
                        marker=dict(size=18, color="#EF4444", line=dict(width=2, color="white")),
                        name="Uç Noktalar (Tık)",
                    )
                )
            elif secim == "Işın":
                fig_c.add_trace(
                    go.Scatter(x=[-1.5], y=[0], mode="markers", marker=dict(size=18, color="#EF4444"), name="Başlangıç (Tık)")
                )
                fig_c.add_trace(
                    go.Scatter(x=[2.0], y=[0], mode="markers", marker=dict(size=20, symbol="triangle-right", color="#10B981"), name="Sonsuz Yön")
                )
            else:
                fig_c.add_trace(
                    go.Scatter(x=[-2.0], y=[0], mode="markers", marker=dict(size=20, symbol="triangle-left", color="#10B981"), name="Sonsuz (Sol)")
                )
                fig_c.add_trace(
                    go.Scatter(x=[2.0], y=[0], mode="markers", marker=dict(size=20, symbol="triangle-right", color="#10B981"), name="Sonsuz (Sağ)")
                )
            fig_c.update_layout(
                title=f"Görsel Karşılık: {secim}",
                xaxis=dict(range=[-2.5, 2.5], gridcolor="#E2E8F0", zeroline=False),
                yaxis=dict(range=[-1, 1], gridcolor="#E2E8F0", zeroline=False),
                height=340,
                plot_bgcolor="#F8FAFC",
                paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig_c, use_container_width=True)
        elif grafik_tipi == "simetri":
            ornekle = np.linspace(0, len(y_sol) - 1, 180).astype(int)
            y_sol_p = y_sol[ornekle]
            y_sag_p = y_sag[ornekle]
            xs_sol = np.linspace(-1.8, -0.05, len(ornekle))
            xs_sag = np.linspace(0.05, 1.8, len(ornekle))
            fig_sim = go.Figure()
            fig_sim.add_trace(go.Scatter(x=xs_sol, y=y_sol_p, mode="lines", line=dict(width=6, color="#0284C7"), name="Sol Kulak (L)"))
            fig_sim.add_trace(go.Scatter(x=xs_sag, y=y_sag_p[::-1] if "Simetrik (" in secim else y_sag_p, mode="lines", line=dict(width=6, color="#10B981"), name="Sağ Kulak (R)"))
            fig_sim.add_vline(x=0, line_width=3, line_dash="dash", line_color="#EF4444", annotation_text="Simetri Doğrusu")
            fig_sim.update_layout(
                title=f"Stereo Simetri Karşılaştırması: {secim}",
                xaxis=dict(range=[-2.1, 2.1], gridcolor="#E2E8F0", title="Sol Kulak  |  Ayna Doğrusu  |  Sağ Kulak"),
                yaxis=dict(range=[0, 1.15], gridcolor="#E2E8F0", title="Ses Yüksekliği / Tizlik"),
                height=360,
                plot_bgcolor="#F8FAFC",
                paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig_sim, use_container_width=True)
        elif grafik_tipi == "sekil":
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(width=7, color="#10B981"), name=secim))
            fig.add_trace(
                go.Scatter(
                    x=[x[0]], y=[y[0]], mode="markers",
                    marker=dict(size=15, color="#EF4444", line=dict(width=2, color="white")),
                    name="Başlangıç",
                )
            )
            fig.update_layout(
                title=f"Görsel Karşılık: {secim}",
                xaxis=dict(scaleanchor="y", scaleratio=1, gridcolor="#E2E8F0", zeroline=False),
                yaxis=dict(gridcolor="#E2E8F0", zeroline=False),
                height=310,
                margin=dict(l=20, r=20, t=42, b=10),
                plot_bgcolor="#F8FAFC",
                paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig, use_container_width=True)
            if frekans_egrisi is not None:
                ornekleme = np.linspace(0, len(frekans_egrisi) - 1, 220).astype(int)
                t_plot = np.linspace(0, sekil_efektif_sure(secim, aktif_sure), len(ornekleme))
                fig_hz = go.Figure(
                    go.Scatter(
                        x=t_plot, y=frekans_egrisi[ornekleme], mode="lines",
                        line=dict(color="#0284C7", width=3), fill="tozeroy",
                        fillcolor="rgba(14,165,233,0.12)", name="Frekans (Hz)",
                    )
                )
                fig_hz.update_layout(
                    title="Anlık Ses Frekans Profili (Hz / Zaman)",
                    xaxis_title="Süre (sn)",
                    yaxis_title="Frekans (Hz)",
                    height=175,
                    margin=dict(l=20, r=20, t=35, b=20),
                    plot_bgcolor="#F8FAFC",
                    paper_bgcolor="#FFFFFF",
                )
                st.plotly_chart(fig_hz, use_container_width=True)
        else:
            bar_renkleri = kategori_renkleri_uret(kategoriler)
            fig_bar = go.Figure(
                go.Bar(
                    x=kategoriler,
                    y=degerler,
                    marker=dict(color=bar_renkleri, line=dict(color="#0F172A", width=1)),
                    text=degerler,
                    textposition="outside",
                )
            )
            fig_bar.update_layout(
                title=secim,
                yaxis=dict(range=[0, max(degerler) * 1.2 + 1], gridcolor="#E2E8F0"),
                height=390,
                margin=dict(l=20, r=20, t=50, b=20),
                plot_bgcolor="#F8FAFC",
                paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig_bar, use_container_width=True)

# --- SEKME 2: ÖĞRETMEN STÜDYOSU ---
with tab2:
    st.subheader("👩‍🏫 Öğretmen Stüdyosu: Özel Sesli Grafik Oluştur & Paylaş")
    st.write(
        "Kendi ders verilerinizi girerek saniyeler içinde görme engelli öğrencileriniz için "
        "sesli sütun grafiği üretin ve **.wav** dosyası olarak indirip sınıfınızla paylaşın."
    )
    st.caption("🔒 KVKK Uyum Notu: Lütfen kategori adlarına öğrenci adı-soyadı veya kişisel veri girmeyin.")
    oc1, oc2 = st.columns([1.0, 1.25], gap="large")
    with oc1:
        grafik_baslik = st.text_input("Grafik Başlığı:", value="Sınıfımızın Sevdiği Renkler")
        sutun_sayisi = st.slider("Kategori (Sütun) Sayısı:", 2, 6, 4)
        varsayilan_adlar = ["Mavi", "Yeşil", "Kırmızı", "Sarı", "Mor", "Turuncu"]
        varsayilan_degerler = [6, 9, 4, 7, 5, 8]
        ozel_kat, ozel_deg = [], []
        for i in range(sutun_sayisi):
            kc, dc = st.columns([1.4, 1.0])
            ad = kc.text_input(f"Kategori {i+1}", value=varsayilan_adlar[i], key=f"ozel_ad_{i}")
            deg = dc.number_input(
                f"Değer {i+1}", min_value=0, max_value=100, value=varsayilan_degerler[i], key=f"ozel_deg_{i}"
            )
            ozel_kat.append(ad if ad.strip() else f"Grup {i+1}")
            ozel_deg.append(deg)
        ozel_ses = sutun_grafik_ses_uret(ozel_deg)
        st.markdown("#### 🎧 Üretilen Ses")
        st.audio(ozel_ses, format="audio/wav")
        dosya_adi = grafik_baslik.lower().replace(" ", "_").strip() or "ozel_grafik"
        st.download_button(
            label="📥 Ses Dosyasını İndir (.wav)",
            data=ozel_ses,
            file_name=f"duymat_{dosya_adi}.wav",
            mime="audio/wav",
            type="primary",
            use_container_width=True,
        )
    with oc2:
        max_val = max(ozel_deg) if max(ozel_deg) > 0 else 10
        sutun_renkleri = kategori_renkleri_uret(ozel_kat)
        fig_ozel = go.Figure(
            go.Bar(
                x=ozel_kat,
                y=ozel_deg,
                marker=dict(color=sutun_renkleri, line=dict(color="#0F172A", width=1)),
                text=ozel_deg,
                textposition="outside",
            )
        )
        fig_ozel.update_layout(
            title=grafik_baslik,
            yaxis=dict(range=[0, max_val * 1.2], gridcolor="#E2E8F0"),
            height=400,
            margin=dict(l=20, r=20, t=50, b=20),
            plot_bgcolor="#F8FAFC",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig_ozel, use_container_width=True)
        en_cok = ozel_kat[int(np.argmax(ozel_deg))]
        en_az = ozel_kat[int(np.argmin(ozel_deg))]
        st.info(
            f"**Ekran Okuyucu Özeti:** *{grafik_baslik}* grafiğinde toplam **{sutun_sayisi}** kategori var. "
            f"En yüksek değer **{en_cok} ({max(ozel_deg)})**, en düşük değer **{en_az} ({min(ozel_deg)})**."
        )

# --- SEKME 3: İŞİTSEL ALIŞTIRMA & SINAV ---
with tab3:
    st.subheader("🎯 İşitsel Alıştırma: Şekli Sadece Sesten Tanıyın")
    st.caption("🔒 KVKK Uyumlu Mod: Anonim Öğrenci ID: **DUYMAT-OGR-2026-842** | Ses verisi sunucuda kaydedilmez, tarayıcıda anlık işlenir.")
    st.write("Aşağıdaki sesi dinleyin; cevabınızı ister **butonlara tıklayarak** ister **mikrofona söyleyerek** verin.")

    qx, qy, qkoseler = geometrik_sekil_uret(st.session_state.quiz_sekil)
    qses, _ = gelismis_ses_uret(
        qx,
        qy,
        qkoseler,
        sure_sn=aktif_sure,
        kose_tiki=kose_tiki_aktif,
        stereo=stereo_aktif,
        sekil_adi=st.session_state.quiz_sekil,
    )
    st.audio(qses, format="audio/wav")

    st.markdown("##### 🎤 Sesli Cevap (Otomatik Değerlendirme)")
    components.html(
        """
        <div style="background:#F0F9FF; border:1px solid #BAE6FD; border-radius:12px; padding:12px 16px; font-family:sans-serif; display:flex; align-items:center; gap:14px;">
            <button id="micBtn" onclick="startListen()" style="background:#0284C7; color:white; border:none; border-radius:8px; padding:10px 18px; font-size:14px; font-weight:600; cursor:pointer;">
                🎤 Cevabını Söyle
            </button>
            <div id="statusText" style="font-size:14px; color:#0F172A;">
                Hazır — "Kare", "Dikdörtgen", "Üçgen" veya "Çember" diyebilirsiniz.
            </div>
        </div>
        <script>
            function startListen() {
                const status = document.getElementById("statusText");
                const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
                if (!SpeechRecognition) {
                    status.innerHTML = "⚠️ Tarayıcınız yerel ses tanımayı desteklemiyor (Chrome/Edge önerilir).";
                    return;
                }
                const recognition = new SpeechRecognition();
                recognition.lang = "tr-TR";
                recognition.interimResults = false;
                recognition.maxAlternatives = 1;
                status.innerHTML = "🔴 Dinleniyor... (Ses cihazınızda anlık işleniyor, kaydedilmiyor)";
                recognition.onresult = function(event) {
                    const text = event.results[0][0].transcript.toLowerCase();
                    let eslesen = null;
                    if (text.includes("dikdörtgen") || text.includes("dikdortgen")) eslesen = "Dikdörtgen";
                    else if (text.includes("kare")) eslesen = "Kare";
                    else if (text.includes("üçgen") || text.includes("ucgen")) eslesen = "Üçgen";
                    else if (text.includes("çember") || text.includes("cember") || text.includes("daire")) eslesen = "Çember";

                    if (eslesen) {
                        const uid = Date.now() + "_" + Math.random().toString(36).slice(2, 7);
                        status.innerHTML = "✅ Algılanan şekil: <b>" + eslesen + "</b> — Değerlendiriliyor...";
                        try {
                            const url = new URL(window.parent.location.href);
                            url.searchParams.set("ses_cevap", eslesen);
                            url.searchParams.set("ses_id", uid);
                            window.parent.location.assign(url.toString());
                        } catch (e) {
                            status.innerHTML = "⚠️ Otomatik yönlendirme engellendi; <b>" + eslesen + "</b> butonuna basın.";
                        }
                    } else {
                        status.innerHTML = "⚠️ Algılanan: <b>" + text + "</b> — Şekil eşleşmedi, butondan seçebilirsiniz.";
                    }
                };
                recognition.onerror = function() {
                    status.innerHTML = "⚠️ Mikrofon algılanamadı. Lütfen izinleri kontrol edin veya butonları kullanın.";
                };
                recognition.start();
            }
        </script>
        """,
        height=76,
    )

    bc1, bc2, bc3, bc4 = st.columns(4)
    for col, opt in zip([bc1, bc2, bc3, bc4], SECENEKLER):
        if col.button(opt, use_container_width=True, key=f"btn_{opt}"):
            quiz_cevabi_isle(opt, kaynak="buton")

    if st.session_state.quiz_geri_bildirim is not None:
        gb = st.session_state.quiz_geri_bildirim
        if gb["dogru_mu"]:
            st.success(gb["mesaj"])
            notalar_js = "[[523.25, 0.0, 0.12], [659.25, 0.13, 0.12], [783.99, 0.26, 0.26]]"
        else:
            st.error(gb["mesaj"])
            notalar_js = "[[293.66, 0.0, 0.18], [220.00, 0.20, 0.28]]"

        st.audio(io.BytesIO(gb["ses"]), format="audio/wav", autoplay=True)
        components.html(
            f"""
            <script>
            (function() {{
                const AudioCtx = window.AudioContext || window.webkitAudioContext;
                if (!AudioCtx) return;
                const ctx = new AudioCtx();
                const notes = {notalar_js};
                const now = ctx.currentTime;
                notes.forEach(([freq, delay, dur]) => {{
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = "triangle";
                    osc.frequency.setValueAtTime(freq, now + delay);
                    gain.gain.setValueAtTime(0.001, now + delay);
                    gain.gain.exponentialRampToValueAtTime(0.25, now + delay + 0.02);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + delay + dur);
                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start(now + delay);
                    osc.stop(now + delay + dur + 0.02);
                }});
            }})();
            </script>
            """,
            height=0,
        )

    if st.button("🔀 Yeni Alıştırma Üret"):
        st.session_state.quiz_sekil = random.choice(SECENEKLER)
        st.session_state.quiz_geri_bildirim = None
        st.rerun()