"""DoğruMu — Streamlit web arayüzü.

Metin veya URL yapıştır, güvenilirlik skorunu ve gerekçeleri gör.

    streamlit run app.py
"""
from __future__ import annotations

import streamlit as st

from backend.scanner import scan

st.set_page_config(page_title="DoğruMu", page_icon="📰", layout="centered")

_RENK = {"güvenilir": "#16a34a", "şüpheli": "#d97706", "güvenilmez": "#dc2626"}
_ETIKET = {"güvenilir": "GÜVENİLİR", "şüpheli": "ŞÜPHELİ", "güvenilmez": "GÜVENİLMEZ"}

st.title("📰 DoğruMu")
st.caption("Haber metni veya URL yapıştır — güvenilirlik sinyallerini gör. "
           "Bu araç 'gerçek/sahte' hükmü vermez, güvenilirlik işaretlerini ölçer.")

metin = st.text_area("Haber metni", height=200, placeholder="Haber metnini buraya yapıştır…")
url = st.text_input("Haber URL'si (opsiyonel)", placeholder="https://…")

if st.button("Analiz Et", type="primary"):
    if not metin.strip() and not url.strip():
        st.warning("Bir metin veya URL gir.")
    else:
        with st.spinner("Analiz ediliyor…"):
            rapor = scan(metin, url=url or None)

        renk = _RENK.get(rapor.verdict, "#666")
        etiket = _ETIKET.get(rapor.verdict, rapor.verdict.upper())
        st.markdown(
            f"<h2 style='color:{renk}'>{etiket} "
            f"<span style='color:#888;font-size:0.6em'>· risk {rapor.score}/100</span></h2>",
            unsafe_allow_html=True,
        )
        st.progress(rapor.score / 100)

        if rapor.flags:
            st.subheader("Uyarılar")
            for f in rapor.flags:
                st.markdown(f"- {f}")
        else:
            st.success("Belirgin bir uyarı bulunamadı.")

        if rapor.unavailable:
            st.caption("Kontrol edilemedi (veri yok): " + ", ".join(rapor.unavailable))
