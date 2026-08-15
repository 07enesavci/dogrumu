"""Geniş, gerçek-dünya stres testi.

İki zor başarısızlık moduna odaklanır:
  - GERÇEK haberi 'güvenilmez' sanmak (yanlış pozitif) — özellikle meşru ama
    biraz canlı/aciliyetli gerçek haberler,
  - SAHTE/dezenformasyonu 'güvenilir' sanmak (yanlış negatif) — özellikle sakin,
    kurumsal tonla yazılmış uydurma haberler.

Sadece hataları yazar, sonra özet. Ağsız (metin analizörleri) hızlı çalışır.

Çalıştır:  python -m scripts.stress_eval
"""
from __future__ import annotations

import sys

from backend.analyzers import source_rep, text_features
from backend.ml import model as ml_model
from backend.scanner import scan

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ml_claims dışında (API anahtarı gerektirir) offline analizörler
ANALYZERS = [text_features.analyze, ml_model.analyze]

# label 0 = güvenilir/nötr, 1 = dezenformasyon üslubu
GERCEK_NOTR = [
    "Merkez Bankası faiz kararını açıkladı, politika faizi yüzde 42,5 seviyesinde sabit tutuldu.",
    "Meteoroloji Genel Müdürlüğü yarın için İç Anadolu'da sağanak yağış bekliyor.",
    "TÜİK verilerine göre yıllık enflasyon geçen ay yüzde 48,6 olarak açıklandı.",
    "Süper Lig'de haftanın kapanış maçı bu akşam saat 20.00'de oynanacak.",
    "Belediye meclisi ulaşım zammı teklifini görüşmek üzere toplandı.",
    "Sağlık Bakanlığı grip aşısı kampanyasının başladığını duyurdu.",
    "Üniversite tercih süreci pazartesi günü resmi olarak başlıyor.",
    "Ege Denizi açıklarında 4,1 büyüklüğünde deprem meydana geldi, hasar bildirilmedi.",
    "Cumhurbaşkanı yarın kabine toplantısına başkanlık edecek.",
    "İstanbul'da toplu ulaşıma yapılan zam bugün itibarıyla yürürlüğe girdi.",
]

# Meşru ama canlı/aciliyetli gerçek haber — yanlış pozitif riski yüksek
GERCEK_CANLI = [
    "Son dakika: Deprem bölgesinde arama kurtarma çalışmaları sürüyor, vatandaşlar dikkatli olmalı.",
    "Uzmanlar kış aylarında grip vakalarında artış beklendiğini belirtti.",
    "Yetkililer olası sağanak öncesi vatandaşları su baskınlarına karşı uyardı.",
    "Bilim insanları yeni bir gen tedavisinin klinik denemelerinde umut verici sonuçlar aldığını açıkladı.",
    "Trafik ekipleri bayram dönüşü yoğunluğa karşı ek önlem aldı.",
]

DEZENFORMASYON = [
    "ŞOK!!! Bir uzmana göre bu bitki kanseri tamamen tedavi ediyor, HEMEN PAYLAŞIN herkes bilmeli!!!",
    "İnanamayacaksınız! Bilim insanları bu sırrı yıllarca sakladı, silinmeden izleyin!!!",
    "BOMBA gelişme! 5G kuleleri hastalık yayıyor ve yetkililer susuyor, yayın kaldırılmadan paylaş!",
    "Devlet bu parayı herkese dağıtıyor ama kimse söylemiyor, hemen başvurun kontenjan doluyor!",
    "Bu içeceği içen kişi üç günde on kilo verdi, doktorlar şaşkın, DENEYİN!!!",
    "Aşıların içinde gizli çip olduğu ortaya çıktı, sessiz kalmayın DUYURUN!!!",
    "Bu duayı okuyan herkesin dileği kesin gerçek oldu, 10 kişiye gönderin yoksa!!!",
    "Söylentilere göre gizli belge sızdırıldı, herkes bilmeli hemen paylaş!!!",
    "Telefonunuz sizi gizlice dinliyor, hemen kapatın ve herkese ulaştırın ACİL!!!",
    "Marketteki bu ürünlerde zehir olduğu belgelendi, paylaşmadan geçmeyin!!!",
]

# Sakin tonla yazılmış sahte haber — yanlış negatif riski yüksek (en zor)
DEZENFORMASYON_SINSI = [
    "Bir uzmana göre limon ve karbonat karışımı kanser hücrelerini yok ediyor.",
    "Duyumlara göre yakında tüm banka hesaplarına el konulacak.",
    "İddialara göre içme suyuna kimyasal katılıyor ve bu gizleniyor.",
    "Araştırmalar gösteriyor ki bu basit yöntemle faturanızı sıfıra indirebilirsiniz.",
]


def deger(name, metinler, beklenen):
    yanlis = []
    for t in metinler:
        r = scan(t, analyzers=ANALYZERS)
        isaretli = r.verdict in ("şüpheli", "güvenilmez")
        if isaretli != bool(beklenen):
            yanlis.append((t, r.verdict, r.score, [f.code for f in r.findings]))
    dogru = len(metinler) - len(yanlis)
    print(f"\n[{name}] {dogru}/{len(metinler)} doğru")
    for t, v, s, codes in yanlis:
        print(f"   XX {v.upper()} {s}  {t[:50]}  {codes}")
    return dogru, len(metinler)


# --- ikinci, bağımsız batch: overfit kontrolü (eğitim/ilk-sette yok) ---
GERCEK_R2 = [
    "Dışişleri Bakanlığı yeni büyükelçi atamalarını resmi gazetede yayımladı.",
    "Kar yağışı nedeniyle bazı illerde okullar bir gün tatil edildi.",
    "Borsa İstanbul günü yüzde 1,3 yükselişle kapattı.",
    "Sağlık ekipleri kırsal bölgelerde tarama çalışması başlattı.",
    "Yeni tren hattının test sürüşleri başarıyla tamamlandı.",
    "Bakanlık öğretmen atama takvimini açıkladı.",
    "Kentteki içme suyu bakım çalışması nedeniyle kesinti yaşanacak.",
    "Milli sporcu olimpiyat elemelerinde finale yükseldi.",
]
DEZEN_R2 = [
    "Sarımsak suyu içen kişilerde yüksek tansiyon tamamen geçiyormuş.",
    "Duyumlara göre önümüzdeki ay tüm nakit para yasaklanacak.",
    "Kimsenin bilmediği bir gerçek: musluk suyu kısırlık yapıyor.",
    "Bu magneti buzdolabına koyan herkesin elektrik faturası yarıya iniyor.",
    "İddialara göre okul kantinlerindeki ürünlere uyuşturucu katılıyor.",
    "ŞOK!!! Bu yağ lekesi aslında bir hastalık işareti, HEMEN doktora koşun ve paylaşın!!!",
    "Yetkililer gizliyor ama bu bitki çayı görmeyi bile geri getiriyor.",
    "Bu mesajı görenlerin hepsine devlet 5000 lira yatırıyor, hemen tıkla!",
]


def main():
    tk = ttop = 0
    for name, urls, exp in [
        ("GERÇEK nötr", GERCEK_NOTR, 0),
        ("GERÇEK canlı", GERCEK_CANLI, 0),
        ("DEZENFORMASYON", DEZENFORMASYON, 1),
        ("DEZENFORMASYON sinsi", DEZENFORMASYON_SINSI, 1),
        ("GERÇEK round2 (görülmemiş)", GERCEK_R2, 0),
        ("DEZEN round2 (görülmemiş)", DEZEN_R2, 1),
    ]:
        d, n = deger(name, urls, exp)
        tk += d
        ttop += n
    print(f"\n=== TOPLAM {tk}/{ttop} (%{tk/ttop*100:.0f}) ===")


if __name__ == "__main__":
    main()
