from backend.ml.pipeline import build_pipeline


def test_pipeline_fits_and_ranks_fake_over_real():
    from sklearn.linear_model import LogisticRegression
    real = [
        "Merkez Bankası faiz kararını açıkladı, politika faizi sabit tutuldu.",
        "Meteoroloji yarın için sağanak yağış uyarısı yaptı.",
        "Belediye meclisi bütçe görüşmelerine bugün başladı.",
        "Milli takım hazırlık maçında sahaya çıkacak.",
        "Üniversite sınav sonuçları açıklandı, adaylar tercih yapacak.",
        "Sağlık Bakanlığı yeni aşılama takvimini duyurdu.",
    ]
    fake = [
        "ŞOK!!! Bir uzmana göre bu bitki kanseri tamamen tedavi ediyor, HEMEN PAYLAŞIN!",
        "İnanamayacaksınız! Bilim insanları bu sırrı sakladı, silinmeden izleyin!!!",
        "BOMBA gelişme! Herkes bunu konuşuyor, yayın kaldırılmadan paylaş!",
        "Söylentilere göre gizli belge sızdı, DUYURUN herkes bilmeli!!!",
        "Doktorlar şaşkın! Bu karışım her hastalığı iyileştiriyor, HEMEN DENEYİN!",
        "İddialara göre şok gerçek ortaya çıktı, sessiz kalmayın PAYLAŞIN!!!",
    ]
    X = real + fake
    y = [0] * len(real) + [1] * len(fake)

    pipe = build_pipeline(estimator=LogisticRegression(max_iter=1000))
    pipe.fit(X, y)

    p_fake = pipe.predict_proba(["ŞOK!!! uzmanlar sakladı HEMEN PAYLAŞIN inanamayacaksınız!!!"])[0][1]
    p_real = pipe.predict_proba(["Bakanlık yeni düzenlemeyi resmi gazetede yayımladı."])[0][1]
    assert 0.0 <= p_fake <= 1.0 and 0.0 <= p_real <= 1.0
    assert p_fake > p_real
