# 📰 DoğruMu

![tests](https://github.com/07enesavci/dogrumu/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/github/license/07enesavci/dogrumu)
![Release](https://img.shields.io/github/v/release/07enesavci/dogrumu?sort=semver)

**Bir haber metni (veya URL) yapıştır, güvenilirlik sinyallerini gör** — 0–100
risk puanı ve arkasındaki somut gerekçelerle (GÜVENİLİR / ŞÜPHELİ / GÜVENİLMEZ).

DoğruMu, dezenformasyon ve tıklama-tuzağı içeriğinin sık sergilediği işaretleri
katmanlı dedektörlerle inceler. Arayüz Türkçedir.

> ⚠️ **Bu araç "gerçek/sahte" hükmü vermez.** Bir haberin doğruluğunu kesin
> bilmek imkânsızdır. DoğruMu yalnızca **güvenilirlik sinyalleri** ölçer —
> sansasyon, aciliyet, isimsiz kaynak gibi. Kendi mantığını da kullan.

## Durum (fazlar)

- [x] **Faz 1 — Çekirdek:** metin üslup analizi (clickbait, aciliyet, isimsiz
      kaynak, aşırı büyük harf/noktalama), skor motoru, CLI.
- [x] **Faz 2 — Kaynak itibarı:** domain yaşı, HTTPS, güvenilir/güvenilmez
      kaynak listesi, şüpheli TLD (URL verildiğinde).
- [x] **Faz 3 — ML sınıflandırıcı:** kelime TF-IDF + üslup özellikleri,
      şablon-tabanlı Türkçe dataset ile eğitilmiş (görülmemiş cümlelerde 7/7).
- [x] **Faz 4 — REST API + Streamlit:** `POST /analyze` ve web arayüzü.
- [x] **Faz 5 — LLM iddia analizi (opsiyonel):** Claude ile iddia
      değerlendirmesi; `ANTHROPIC_API_KEY` yoksa nazikçe atlanır.

## Kullanım

```bash
python -m backend.cli "haber metni buraya"
python -m backend.cli --url https://ornek-haber.com/yazi
```

Çıkış kodu güvenilir için `0`, şüpheli/güvenilmez için `1`.

### REST API

```bash
uvicorn backend.api:app        # http://127.0.0.1:8000  (dokümanlar /docs)
curl -X POST http://127.0.0.1:8000/analyze \
     -H "Content-Type: application/json" \
     -d '{"text": "haber metni", "url": "https://..."}'
```

### Web arayüzü (Streamlit)

```bash
streamlit run app.py
```

Metin/URL yapıştır → renkli skor + gerekçeler.

## Nasıl çalışır

Her dedektör metni inceler ve risk puanıyla bulgular döndürür; scanner bunları
0–100 puana toplar. Bir dedektör başarısız olursa atlanır, tarama çökmez.

Mevcut dedektörler:
- **text_features** — clickbait/sansasyon dili, "hemen paylaş" baskısı, isimsiz
  kaynak ("bir uzmana göre"), aşırı BÜYÜK HARF, aşırı !!! ???
- **source_rep** (URL verilince) — yayıncı itibarı: bilinen güvenilir/güvenilmez
  kaynak listesi, domain yaşı (yeni = riskli), HTTPS, şüpheli TLD.
- **ml** — kelime TF-IDF + üslup özellikleri üzerinde sınıflandırıcı. Şablon-
  tabanlı Türkçe dataset ile eğitilir; destekleyici sinyaldir (tek başına
  karar vermez).
- **llm_claims** (opsiyonel) — Claude ile metindeki iddiaların şüpheliliğini
  değerlendirir. `ANTHROPIC_API_KEY` ayarlıysa devreye girer; yoksa atlanır.

### ML modelini eğit

```bash
python -m backend.ml.build_dataset --per-class 5000
python -m backend.ml.train
```

`build_dataset` tekrarlanabilir bir **başlangıç** veri seti üretir (sansasyon
vs nötr üslup şablonları). Not: gerçek etiketli bir Türkçe sahte/gerçek haber
korpusu (Kaggle/HuggingFace) takıldığında model belirgin güçlenir. Veri ve
model dosyaları repoya dahil edilmez.

## Web arayüzü (Streamlit)

```bash
streamlit run app.py
```

### Streamlit Community Cloud'a yayınlama (ücretsiz, herkese açık)

1. Bu repoyu GitHub'a (public) push et.
2. [share.streamlit.app](https://share.streamlit.app) → **New app** → repoyu seç →
   ana dosya `app.py` → Deploy.
3. `https://<uygulama-adı>.streamlit.app` adresinde herkese açık olarak yayına
   girer. Model repoda (`data/model.pkl`) hazır gelir; yoksa uygulama ilk
   açılışta şablon veriyle kendini eğitir.

## Testler

```bash
python -m pytest
```
