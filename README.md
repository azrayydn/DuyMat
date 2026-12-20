# 🔊 DuyMat — Erişilebilir Matematik Sonifikasyon Platformu

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://duymat-bvuyrnkpbdtgpfbks6j3wk.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)
![Scope](https://img.shields.io/badge/M%C3%BCfredat-1--4.%20S%C4%B1n%C4%B1f%20Matematik-10B981)
![KVKK](https://img.shields.io/badge/Gizlilik-KVKK%20Uyumlu%20%2F%20Yerel%20Ses-0284C7)

> **Görme engelli ilkokul öğrencileri için ek donanıma (0 TL) ihtiyaç duymadan çalışan, ses ve stereo pan ile 2B/3B geometri, simetri, açı ve veri okuma öğreten etkileşimli eğitim platformu.**

🌐 **Canlı Uygulama:** [duymat-bvuyrnkpbdtgpfbks6j3wk.streamlit.app](https://duymat-bvuyrnkpbdtgpfbks6j3wk.streamlit.app/)

---

## ✨ Neden DuyMat?

Standart ekran okuyucular; bir şeklin köşe sayısını veya bir grafiğin eğimini düz metin gibi okur ama **uzamsal sezgiyi** vermez. **DuyMat**, matematiksel yapıları doğrudan işitsel kodlara dönüştürür:

* **Frekans Eğrisi (Pitch Mapping):** Yükseklik ve eğim değiştikçe sesin tizliği/kalınlığı değişir.
* **Köşe Tık Vurgusu:** Çokgenlerde her köşede ayırt edici kısa tık sinyali çalar.
* **Stereo Pan (Sol / Sağ Kulak):** Kulaklık modunda yatay konum ve simetri (ayna görüntüsü) farkı hissedilir.
* **3B Cisim Kodlaması:** Yüz (yumuşak bas), köşe (tiz tık), ayrıt (ritmik ton) ve yuvarlanma sesi ayrıştırılır.

---

## 🧩 Modüller & Kapsam

| Sekme | Özellikler | Öne Çıkan Detay |
| :--- | :--- | :--- |
| **1. Müfredat & Canlı Sonifikasyon** | 1–4. sınıf 2B şekiller, 3B cisimler, çizgiler, simetri, açılar, nesne/sütun grafikleri | **Odak Modu**, hız ayarı (2.0 / 3.0 / 4.5 sn), `.wav` indirme |
| **2. Öğretmen Stüdyosu** | Özel veri girişiyle sesli sütun grafiği üretimi | Ekran okuyucu özeti, KVKK uyarı notu, EBA paylaşıma hazır `.wav` |
| **3. İşitsel Alıştırma & Sınav** | Sesten şekil tanıma, skor takibi, Web Speech API (`tr-TR`) | Tarayıcı içi ses işleme, buton + sesli yanıt, akorlu geri bildirim |

---

## 🔒 Erişilebilirlik ve Gizlilik

* **Sunucuda ses kaydı yok:** Mikrofon girişi tarayıcı tarafında (`SpeechRecognition` / `webkitSpeechRecognition`) anlık işlenir.
* **Anonim çalışma mantığı:** Öğrenci oturumlarında kişisel kimlik bilgisi zorunlu değildir.
* **Tarayıcı notu:** Sesli tanıma en kararlı şekilde **Chrome / Edge** üzerinde çalışır; mikrofon izni verilmelidir.

---

## 🛠️ Teknolojiler

* **Arayüz:** Streamlit, özel CSS, Plotly (2B & 3B etkileşimli grafikler)
* **Ses Sentezi:** NumPy, Python `wave` modülü (Mono / Stereo WAV üretimi)
* **Sesli Etkileşim:** Web Speech API (`tr-TR`) & Web Audio API geri bildirim tonları

---

## 🚀 Yerelde Çalıştırma

```bash
git clone [https://github.com/azrayydn/DuyMat.git](https://github.com/azrayydn/DuyMat.git)
cd DuyMat
pip install -r requirements.txt
streamlit run app.py

DuyMat/
├── app.py              # Sonifikasyon motoru, müfredat sekmeleri, öğretmen stüdyosu ve sınav
├── requirements.txt    # Python bağımlılıkları
└── README.md           # Proje dokümantasyonu

Ekip — 3 Lady1 Rota
Azra Nur Aydın — Takım Lideri 

Beyza Oğuz — Ekip Üyesi

Elif Güçlü — Ekip Üyesi

## 🧪 Bilimsel Doğrulama Simülasyonları (Video Üretim Kodları)
Projemizin sonifikasyon ilkelerini doğrulamak ve görselleştirmek için kod tabanlı deney videoları üretilmiştir:

* **`experiments/deney_yatay_sure.py`:** Yatay uzunluk ile ses süresi arasındaki 1:3 oranlı eşleşmeyi (`1.4 sn` kısa çizgi, `4.2 sn` uzun çizgi) simüle eder *(de Hevia ve ark., 2014 temelli)*.
* **`experiments/deney_dikey_frekans.py`:** Dikey eksendeki hareketin frekans değişimiyle (`300 Hz – 1700 Hz`) algılanmasını simüle eder *(Walker & Mauney, 2010 temelli)*.

*(Üretilen `.mp4` çıktı videoları `output/` klasörüne kaydedilir.)*
