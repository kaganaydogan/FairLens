from zipfile import BadZipFile, ZipFile

import streamlit as st

from main import KOK, degerlendir, grafik_olustur, karsilastir, modelleri_egit, veri_oku


@st.cache_data(show_spinner="İki model eğitiliyor…", max_entries=1)
def deneyi_hazirla(yol, degisiklik_zamani):
    # Arşiv yenilendiğinde değişiklik zamanı da değişir ve önbellek yenilenir.
    with ZipFile(yol) as arsiv:
        egitim = veri_oku(arsiv, "adult.data")
        test = veri_oku(arsiv, "adult.test")
    return test[["gelir", "cinsiyet"]], modelleri_egit(egitim, test)


def ondalik(sayi):
    return f"{sayi:.2f}".replace(".", ",")


def adet(sayi):
    return f"{sayi:,}".replace(",", ".")


def panel():
    st.set_page_config(page_title="FairLens · Gelir tahmini", layout="wide")
    st.html("""
        <style>
        @media (max-width: 1200px) {
            [data-testid="stHorizontalBlock"] {
                flex-direction: column;
                gap: 1rem;
            }
            [data-testid="stColumn"] {
                width: 100%;
                flex: auto;
            }
        }
        [data-testid="stMetricValue"] {
            font-size: clamp(1.4rem, 2.1vw, 2rem);
        }
        </style>
    """)
    baslik, ayar = st.columns([2, 1], vertical_alignment="center")
    baslik.title("FairLens · Gelir tahmini")
    yol = KOK / "data" / "adult.zip"
    try:
        test, olasiliklar = deneyi_hazirla(yol, yol.stat().st_mtime_ns)
    except (OSError, BadZipFile, KeyError, ValueError):
        st.error("UCI Adult verisi okunamadı. README’deki adımlarla data/adult.zip dosyasını kontrol edin.")
        return

    baslik.caption(f"UCI Adult · {adet(len(test))} test kaydı · Yıllık gelir hedefi 50.000 doların üzeri")
    esik = ayar.slider("Karar eşiği", 0.0, 1.0, 0.50, 0.01)
    sonuc = degerlendir(test, olasiliklar, esik)
    genel = sonuc[sonuc["grup"] == "Genel"].set_index("model")
    fark = karsilastir(sonuc).set_index("model")["FNR_farki_yuzde_puan"]

    grafik, ozet = st.columns([2, 1], gap="large")
    with grafik:
        st.pyplot(grafik_olustur(sonuc, panel=True))
        st.caption("FNR, yüksek gelirliler içinde kaçırılanların oranıdır. FPR, diğer kişilerin ne kadarının yanlışlıkla yüksek gelirli sayıldığını gösterir.")
    with ozet:
        st.subheader("Cinsiyet girdisi çıkarılınca")
        st.caption("Solda cinsiyet dahil, sağda cinsiyet hariç.")
        once = "Cinsiyet dahil"
        sonra = "Cinsiyet hariç"
        st.metric("FNR farkı · Kadın − Erkek (yüzde puan)",
                  f"{ondalik(fark[once])} → {ondalik(fark[sonra])}", border=True)
        st.metric("Kaçırılan yüksek gelirli kişi",
                  f"{adet(genel.at[once, 'FN'])} → {adet(genel.at[sonra, 'FN'])}", border=True)
        st.metric("Genel doğruluk",
                  f"%{ondalik(100 * genel.at[once, 'accuracy'])} → %{ondalik(100 * genel.at[sonra, 'accuracy'])}",
                  border=True)

    with st.expander("Grup bazında sonuçlar"):
        tablo = sonuc[["model", "grup", "n", "pozitif", "FN", "FP", "accuracy", "FNR", "FPR"]].copy()
        for alan in ["accuracy", "FNR", "FPR"]:
            tablo[alan] = (100 * tablo[alan]).map(ondalik)
        tablo.columns = ["Model", "Grup", "Kişi", "Yüksek gelirli", "Kaçırılan", "Yanlış pozitif",
                         "Doğruluk (%)", "FNR (%)", "FPR (%)"]
        st.dataframe(tablo, hide_index=True)


if __name__ == "__main__":
    panel()
