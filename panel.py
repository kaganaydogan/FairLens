from zipfile import BadZipFile, ZipFile

import altair as alt
import streamlit as st

from main import KOK, degerlendir, karsilastir, modelleri_egit, veri_oku

MODELLER = ["Cinsiyet dahil", "Cinsiyet hariç"]
RENKLER = ["#08776F", "#6455C6"]


@st.cache_data(show_spinner="İki model eğitiliyor…", max_entries=1)
def deneyi_hazirla(yol, degisiklik_zamani):
    # Arşiv yenilendiğinde değişiklik zamanı da değişir ve önbellek yenilenir.
    with ZipFile(yol) as arsiv:
        egitim = veri_oku(arsiv, "adult.data")
        test = veri_oku(arsiv, "adult.test")
    return test[["gelir", "cinsiyet", "yas"]], modelleri_egit(egitim, test)


def ondalik(sayi):
    return f"{sayi:.2f}".replace(".", ",")


def yuzde(oran):
    return "%" + ondalik(oran * 100)


def adet(sayi):
    return f"{sayi:,}".replace(",", ".")


def ozet_goster(sonuc, yas):
    genel = sonuc[sonuc["grup"] == "Genel"].set_index("model")
    if yas:
        gruplar = sonuc[sonuc["grup"] != "Genel"].groupby("model")["FNR"]
        fark = (gruplar.max() - gruplar.min()) * 100
    else:
        fark = karsilastir(sonuc).set_index("model")["FNR_farki_yuzde_puan"]
    baslik = "Yaş grupları arası FNR farkı" if yas else "Kadın − erkek FNR farkı"
    aciklama = "En yüksek ve en düşük oran" if yas else "Yanlış negatif oranları"
    kartlar = [
        (baslik, [ondalik(fark[m]) for m in MODELLER], aciklama + " · yüzde puan"),
        ("Kaçırılan kişi", [adet(genel.at[m, "FN"]) for m in MODELLER],
         f"{adet(genel['pozitif'].iloc[0])} yüksek gelirli kişi içinde"),
        ("Genel doğruluk", [yuzde(genel.at[m, "accuracy"]) for m in MODELLER],
         "Tüm test kayıtlarında doğru tahmin oranı")
    ]
    html = ""
    for ad, (ilk, ikinci), bilgi in kartlar:
        html += f"""<div class="measure"><h2>{ad}</h2>
        <strong>{ilk} <i>→</i> {ikinci}</strong><span>{bilgi}</span></div>"""
    st.html(f'<div class="summary">{html}</div>')


def degisim_goster(veri, alan, olcu):
    payda = {"FNR": "yüksek gelirli kişi", "FPR": "geliri sınırı aşmayan kişi", "accuracy": "test kaydı"}
    html = f"""<div class="insight"><h3>Model farkı</h3>
    <p>Cinsiyet girdisi çıkarıldığında {alan.lower()} nasıl değişti?</p>"""
    for ad, grup in veri.groupby("grup", sort=False):
        satir = grup.iloc[0]
        sayilar = {"FNR": satir.pozitif, "FPR": satir.n - satir.pozitif, "accuracy": satir.n}
        degisim = (grup.iloc[1]["oran"] - satir["oran"]) * 100
        isaret = "+" if degisim > 0 else ""
        html += f"""<div class="change"><div>{ad}
        <small>{adet(sayilar[olcu])} {payda[olcu]}</small></div>
        <b>{isaret}{ondalik(degisim)} puan</b></div>"""
    st.html(html + "</div>")


def grafik_goster(sonuc):
    alanlar = {"Kaçırma oranı": "FNR", "Yanlış pozitif oranı": "FPR", "Doğruluk": "accuracy"}
    alan = st.radio("Ölçü", list(alanlar), horizontal=True, label_visibility="collapsed")
    veri = sonuc[sonuc["grup"] != "Genel"].copy()
    veri["oran"] = veri[alanlar[alan]]
    veri["etiket"] = veri["oran"].map(yuzde)
    taban = alt.Chart(veri).encode(
        y=alt.Y("grup:N", sort=None, title=None, axis=alt.Axis(labelPadding=10, labelFontSize=13)),
        yOffset=alt.YOffset("model:N", sort=MODELLER),
        x=alt.X("oran:Q", title=None, scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format=".0%", values=[0, .25, .5, .75, 1], labelPadding=8)),
        tooltip=[alt.Tooltip("model:N", title="Model"), alt.Tooltip("grup:N", title="Grup"),
                 alt.Tooltip("etiket:N", title=alan), alt.Tooltip("n:Q", title="Kişi"),
                 alt.Tooltip("pozitif:Q", title="Yüksek gelirli"),
                 alt.Tooltip("FN:Q", title="Kaçırılan"), alt.Tooltip("FP:Q", title="Yanlış pozitif")]
    )
    cubuk = taban.mark_bar(cornerRadiusEnd=5, height={"band": 0.78}).encode(
        color=alt.Color("model:N", scale=alt.Scale(domain=MODELLER, range=RENKLER), legend=None))
    etiket = taban.mark_text(dx=7, align="left", fontSize=12, fontWeight="bold",
                            color="#22354C").encode(text="etiket:N")
    grafik = (cubuk + etiket).properties(height=244, padding={"right": 54, "left": 0, "top": 0, "bottom": 0})
    grafik = grafik.configure_view(stroke=None).configure_axis(
        domain=False, ticks=False, labelColor="#40566A", gridColor="#E3E9EF", labelFont="Segoe UI")
    sol, sag = st.columns([2.15, 1], gap="medium")
    with sol:
        st.altair_chart(grafik.properties(background="white"), theme=None, width="stretch")
    with sag:
        degisim_goster(veri, alan, alanlar[alan])
    st.caption("FNR, yüksek gelirli kişilerin kaçırılan payıdır. FPR, geliri sınırı aşmayanların yanlışlıkla yüksek gelirli sayılan payıdır.")


def matris_goster(sonuc):
    grup = st.selectbox("Test grubu", sonuc["grup"].unique())
    secim = sonuc[sonuc["grup"] == grup].set_index("model")
    for kolon, model, renk in zip(st.columns(2), MODELLER, RENKLER):
        satir = secim.loc[model]
        kolon.html(f"""
        <table class="matrix">
        <caption style="color:{renk}; font-weight:700; padding:10px">{model} · {adet(satir['n'])} kişi</caption>
        <thead><tr><th>Gerçek ↓ / Tahmin →</th><th>≤ 50.000 $</th><th>&gt; 50.000 $</th></tr></thead>
        <tbody>
        <tr><th>≤ 50.000 $</th>
        <td style="background:#DEF3EC;padding:20px 4px">TN<br><b>{adet(satir['TN'])}</b></td>
        <td style="background:#FFE9DD">FP<br><b>{adet(satir['FP'])}</b></td></tr>
        <tr><th>&gt; 50.000 $</th>
        <td style="background:#FFE9DD;padding:20px 4px">FN<br><b>{adet(satir['FN'])}</b></td>
        <td style="background:#DEF3EC">TP<br><b>{adet(satir['TP'])}</b></td></tr>
        </tbody></table>""")
    st.caption("TN ve TP doğru tahminlerdir. FP yanlış yüksek gelir tahminini, FN ise kaçırılan yüksek gelirli kişiyi gösterir.")


def tablo_goster(sonuc):
    tablo = sonuc[["model", "grup", "n", "pozitif", "FN", "FP", "accuracy", "FNR", "FPR"]].copy()
    for alan in ["accuracy", "FNR", "FPR"]:
        tablo[alan] = (100 * tablo[alan]).map(ondalik)
    tablo.columns = ["Model", "Grup", "Kişi", "Yüksek gelirli", "Kaçırılan", "Yanlış pozitif",
                     "Doğruluk (%)", "FNR (%)", "FPR (%)"]
    st.dataframe(tablo, hide_index=True, height=38 + 35 * len(tablo))
    st.caption("CSV dosyasında oranlar 0 ile 1 arasındadır. İndirme seçili grup türünü ve eşiği kullanır.")


def panel():
    st.set_page_config(page_title="FairLens · Gelir tahmini", layout="wide")
    st.html(KOK / "panel.css")
    yol = KOK / "data" / "adult.zip"
    try:
        test, olasiliklar = deneyi_hazirla(yol, yol.stat().st_mtime_ns)
    except (OSError, BadZipFile, KeyError, ValueError):
        st.error("UCI Adult verisi okunamadı. README’deki adımlarla data/adult.zip dosyasını kontrol edin.")
        return

    logo, indir = st.columns([4.5, 1], vertical_alignment="center")
    logo.html(f"""<div class="brand"><span class="lenses"></span>FairLens
        <small>UCI Adult · {adet(len(test))} test kaydı</small></div>""")
    with st.container(key="filters"):
        baslik, grup, ayar = st.columns([2.25, 1, 1.35], vertical_alignment="center")
        baslik.html("""<div class="intro"><h1>Gelir tahmininde grup farkları</h1>
            <p>Hedef, yıllık geliri 50.000 doları aşan kişileri belirlemek.</p></div>""")
        secilen = grup.radio("Gruplama", ["Cinsiyet", "Yaş"], horizontal=True, key="group")
        esik = ayar.slider("Karar eşiği", 0.0, 1.0, 0.50, 0.01)
    yas = secilen == "Yaş"
    sonuc = degerlendir(test, olasiliklar, esik, yas=yas)
    tur = "yas" if yas else "cinsiyet"
    indir.download_button("CSV indir", sonuc.to_csv(index=False, float_format="%.8f", na_rep="NA").encode("utf-8-sig"),
                          f"fairlens_{tur}_{esik:.2f}.csv", "text/csv", icon=":material/download:",
                          on_click="ignore", width="stretch")
    st.html(f"""<div class="legend">
        <span><i class="dot" style="background:{RENKLER[0]}"></i>Cinsiyet dahil</span>→
        <span><i class="dot" style="background:{RENKLER[1]}"></i>Cinsiyet hariç</span></div>""")
    ozet_goster(sonuc, yas)
    with st.container(key="results"):
        grafik, matris, tablo = st.tabs(["Karşılaştırma", "Hata matrisleri", "Sonuç tablosu"])
        with grafik:
            grafik_goster(sonuc)
        with matris:
            matris_goster(sonuc)
        with tablo:
            tablo_goster(sonuc)


if __name__ == "__main__":
    panel()
