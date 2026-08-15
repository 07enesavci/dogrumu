# 📰 DoğruMu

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
- [ ] Faz 3 — ML sınıflandırıcı (Türkçe haber dataseti).
- [ ] Faz 4 — REST API + Streamlit arayüzü.
- [ ] Faz 5 — LLM iddia analizi (opsiyonel).

## Kullanım

```bash
python -m backend.cli "haber metni buraya"
python -m backend.cli --url https://ornek-haber.com/yazi
```

Çıkış kodu güvenilir için `0`, şüpheli/güvenilmez için `1`.

## Nasıl çalışır

Her dedektör metni inceler ve risk puanıyla bulgular döndürür; scanner bunları
0–100 puana toplar. Bir dedektör başarısız olursa atlanır, tarama çökmez.

Mevcut dedektörler:
- **text_features** — clickbait/sansasyon dili, "hemen paylaş" baskısı, isimsiz
  kaynak ("bir uzmana göre"), aşırı BÜYÜK HARF, aşırı !!! ???
- **source_rep** (URL verilince) — yayıncı itibarı: bilinen güvenilir/güvenilmez
  kaynak listesi, domain yaşı (yeni = riskli), HTTPS, şüpheli TLD.

## Testler

```bash
python -m pytest
```
