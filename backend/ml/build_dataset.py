"""Şablon-tabanlı Türkçe eğitim veri seti üretici.

Etiketli, güvenilir bir Türkçe sahte/gerçek haber korpusu serbestçe indirmek
zor olduğu için, tekrarlanabilir bir BAŞLANGIÇ veri seti üretiyoruz:
  - label 0 (güvenilir üslup): nötr, kurumsal haber cümleleri
  - label 1 (dezenformasyon üslubu): sansasyon, aciliyet, isimsiz kaynak

NOT: Bu bir üslup sınıflandırıcısıdır — "gerçek/sahte" değil, güvenilirlik
üslubunu ayırt eder. Gerçek etiketli bir korpus (Kaggle/HuggingFace) takıldığında
data/urls_labeled yerine oraya bağlanarak model belirgin güçlenir.

Çalıştır:  python -m backend.ml.build_dataset --per-class 4000
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_CSV = ROOT / "data" / "haber_labeled.csv"

# --- güvenilir (nötr) üslup parçaları ---
R_KURUM = ["Merkez Bankası", "Sağlık Bakanlığı", "Meteoroloji Genel Müdürlüğü",
           "Belediye meclisi", "Milli Eğitim Bakanlığı", "TÜİK", "Cumhurbaşkanlığı",
           "Dışişleri Bakanlığı", "Adalet Bakanlığı", "Üniversite senatosu",
           "İçişleri Bakanlığı", "Enerji Bakanlığı", "Ulaştırma Bakanlığı"]
R_EYLEM = ["bugün bir açıklama yaptı", "yeni düzenlemeyi duyurdu",
           "raporu kamuoyuyla paylaştı", "kararını resmi gazetede yayımladı",
           "verileri açıkladı", "toplantı sonrası bilgilendirme yaptı",
           "çalışma takvimini ilan etti", "istatistikleri güncelledi",
           "basın toplantısı düzenledi", "yıllık değerlendirmesini sundu"]
R_DETAY = ["Karar, ilgili kurumların görüşleri alınarak hazırlandı.",
           "Açıklamada rakamsal veriler ayrıntılı biçimde yer aldı.",
           "Düzenlemenin önümüzdeki ay yürürlüğe girmesi bekleniyor.",
           "Yetkililer sürecin şeffaf yürütüldüğünü belirtti.",
           "Konuya ilişkin resmi belgeler erişime açıldı.",
           "Uzmanlar açıklamanın beklentilerle uyumlu olduğunu ifade etti.",
           "Süreç önümüzdeki dönemde takip edilecek."]

# --- dezenformasyon (sansasyon) üslup parçaları ---
# Açış: opsiyonel (bazı sahte haberler bağırmadan, sinsi başlar).
F_ACIS = ["ŞOK!!!", "İNANAMAYACAKSINIZ!", "BOMBA GELİŞME!", "SON DAKİKA ŞOK!",
          "HERKESİ ŞAŞIRTAN İDDİA!", "GİZLENEN GERÇEK!", "SKANDAL PATLADI!",
          "", "", "", "Duydunuz mu?", "Kimse söylemiyor ama"]
# İddia: sağlık, komplo, para, magazin — geniş tema, mucize/gizli/kesin dili.
F_IDDIA = [
    "bir uzmana göre bu bitki tüm hastalıkları tedavi ediyor",
    "bilim insanları bu sırrı yıllarca sakladı",
    "iddialara göre gizli bir belge sızdırıldı",
    "söylentilere göre şok gerçek ortaya çıktı",
    "duyumlara göre herkesin bildiği bu düzen çöküyor",
    "doktorlar bu karışım karşısında şaşkına döndü",
    "bu içeceği içen kişi üç günde on kilo verdi",
    "devlet bu parayı herkese dağıtıyor ama kimse söylemiyor",
    "baz istasyonları hastalık yayıyor ve yetkililer susuyor",
    "bu basit yöntemle faturanızı sıfıra indirebilirsiniz",
    "aşıların içinde gizli çip olduğu ortaya çıktı",
    "bu meyve kanser hücrelerini kesin öldürüyor",
    "bankalar bu yöntemi sizden gizliyor, bedava para kazanın",
    "ünlü isim aslında yıllar önce öldü, hepsi sahte",
    "dünya liderleri bu planı halktan sakladı",
    "bu duayı okuyan herkesin dileği kesin gerçek oldu",
    "market ürünlerinde zehir olduğu belgelendi",
    "telefonunuz sizi gizlice dinliyor, hemen kapatın",
    "limon ve karbonat karışımı kanser hücrelerini yok ediyor",
    "yakında tüm banka hesaplarına el konulacak",
    "içme suyuna kimyasal katılıyor ve bu gizleniyor",
    "bu bitki çayı diyabeti tamamen ortadan kaldırıyor",
    "belediye gizlice ağaçları kesiyor ve kimse duymuyor",
    "yeni yasa ile arabanıza el konulabilecek",
    "cep telefonu radyasyonu beyin tümörüne yol açıyor",
    "bu uygulamayı silmezseniz tüm verileriniz çalınacak",
    "market fişlerindeki mürekkep kansere neden oluyor",
    "elektrik faturaları önümüzdeki ay üç katına çıkacak",
    "aslında dünya düz ve bu bilim çevrelerince gizleniyor",
    "bu sabun bir haftada tüm hastalıkları iyileştiriyor",
    "devlet emeklilere gizli bir ödeme yapıyor, hemen sorgula",
    # mucize-sağlık ve saçma-fizik kalıpları (round-2 test cümleleriyle KESİŞMEZ)
    "zeytinyağı içmek böbrek taşlarını bir gecede eritiyor",
    "bu taşı yatağınızın altına koyarsanız uykusuzluk son buluyor",
    "soğan çorabı grip mikrobunu kökten yok ediyor",
    "bu bilekliği takan herkesin şeker hastalığı iyileşiyor",
    "elmayı kabuğuyla yiyen kişilerde göz bozukluğu düzeliyor",
    "bu duayı paylaşan herkes bir hafta içinde zengin oluyor",
    "karbonatlı su içmek migreni tamamen bitiriyor",
    "yastığın altına konan telefon beyin kanserine yol açıyor",
    "papatya buharı akciğerleri tamamen temizliyor",
    "gümüş kaşıkla su içmek bağışıklığı bir haftada güçlendiriyor",
]

# Sakin/sinsi sahte haberde sık geçen kaçamak bağlaçlar (açış/baskı olmadan).
F_KACAMAK = [
    "", "", "Bir uzmana göre", "İddialara göre", "Söylentilere göre",
    "Duyumlara göre", "Kimsenin bilmediği bir gerçek:", "Az bilinen bir bilgi:",
]
F_BASKI = ["HEMEN PAYLAŞIN, herkes bilmeli!!!", "silinmeden önce izleyin!!!",
           "yayın kaldırılmadan paylaş!!!", "sessiz kalmayın, DUYURUN!!!",
           "paylaşmadan geçmeyin!!!", "herkese ulaştırın, ACİL!!!",
           "hemen başvurun, kontenjan doluyor!", "bu mesajı 10 kişiye gönderin!",
           "geç kalmadan tıklayın!", "", "", ""]


# Kurum-dışı, gündelik ama nötr gerçek haber cümleleri (çeşitlilik için).
R_GENEL = [
    "Ege Denizi'nde 4,2 büyüklüğünde deprem meydana geldi, hasar bildirilmedi.",
    "Yeni köprü projesinin ihalesi önümüzdeki hafta sonuçlanacak.",
    "Süper Lig'de haftanın maçları bu akşam oynanacak.",
    "Elektrik tarifelerindeki güncelleme bu ay yürürlüğe girdi.",
    "Şehir hatları vapur seferlerine hava muhalefeti nedeniyle ara verildi.",
    "Üniversite tercih süreci pazartesi günü başlıyor.",
    "Akaryakıt fiyatlarında bu hafta değişiklik yapılmadı.",
    "Kültür merkezinde yeni sergi ziyarete açıldı.",
    "Toplu ulaşım ücretlerine yapılan zam bugün geçerli oldu.",
    "Hava sıcaklıklarının hafta sonu artması bekleniyor.",
    # gündelik nötr haber çeşitliliği (okul, kar, ulaşım, atama, spor, ekonomi)
    "Yoğun kar yağışı nedeniyle bazı ilçelerde eğitime bir gün ara verildi.",
    "Sağanak yağış sonrası ekipler yolları temizlemek için çalışma başlattı.",
    "Yeni tramvay hattının deneme seferleri bu hafta başladı.",
    "Bakanlık yeni sağlık personeli alımı için başvuru tarihlerini duyurdu.",
    "Borsa günü hafif yükselişle tamamladı.",
    "Milli takım hazırlık maçı için kampa girdi.",
    "İl genelinde su bakım çalışması nedeniyle kısa süreli kesinti olacak.",
    "Okullarda ara tatil takvimi resmi olarak açıklandı.",
    "Kent merkezinde yol yenileme çalışmaları sürüyor.",
    "Havalimanında yoğun sis nedeniyle bazı uçuşlar rötar yaptı.",
    "Belediye kış aylarında sıcak yemek dağıtımına başladı.",
    "Üniversite bahar dönemi kayıt yenileme işlemleri devam ediyor.",
    "Emniyet bayram tatili için trafik tedbirlerini artırdı.",
    "Hastane yeni poliklinik binasını hizmete açtı.",
]


def _real() -> str:
    import random as _r
    if _r.random() < 0.50:
        return _r.choice(R_GENEL)
    return f"{_r.choice(R_KURUM)} {_r.choice(R_EYLEM)}. {_r.choice(R_DETAY)}"


def _fake() -> str:
    import random as _r
    # %45 sakin/sinsi sahte: açış+baskı yok, sadece kaçamak bağlaç + çıplak iddia.
    # Model, bağırmadan yazılmış dezenformasyonu da öğrenmeli.
    if _r.random() < 0.45:
        kacamak = _r.choice(F_KACAMAK)
        iddia = _r.choice(F_IDDIA)
        return (f"{kacamak} {iddia}".strip() if kacamak
                else iddia.capitalize()) + "."
    parcalar = [_r.choice(F_ACIS), _r.choice(F_IDDIA).capitalize(), _r.choice(F_BASKI)]
    return " ".join(p for p in parcalar if p).strip()


def build(per_class: int, seed: int = 42) -> Path:
    rng = random.Random(seed)
    random.seed(seed)
    rows = [(_real(), 0) for _ in range(per_class)] + \
           [(_fake(), 1) for _ in range(per_class)]
    rng.shuffle(rows)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["text", "label"])
        w.writerows(rows)
    print(f"{len(rows)} satır ({per_class} sahte / {per_class} gerçek) -> {OUT_CSV}")
    return OUT_CSV


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-class", type=int, default=4000)
    build(ap.parse_args().per_class)


if __name__ == "__main__":
    main()
