import argparse
import os
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "outputs"
SAYISAL = ["yas", "egitim_yili", "haftalik_saat"]


def veri_oku(arsiv, dosya):
    with arsiv.open(dosya) as kaynak:
        tablo = pd.read_csv(
            kaynak, header=None, skipinitialspace=True, comment="|",
            usecols=[0, 4, 6, 9, 12, 14], na_values=["?"]
        )
    tablo.columns = ["yas", "egitim_yili", "meslek", "cinsiyet", "haftalik_saat", "gelir"]
    tablo["meslek"] = tablo["meslek"].fillna("Bilinmiyor")
    # Test dosyasındaki gelir etiketleri noktayla bitiyor.
    etiket = tablo["gelir"].str.rstrip(".")
    if not etiket.isin(["<=50K", ">50K"]).all():
        raise ValueError("Beklenmeyen gelir etiketi")
    if not tablo["cinsiyet"].isin(["Female", "Male"]).all():
        raise ValueError("Beklenmeyen grup etiketi")
    tablo["gelir"] = (etiket == ">50K").astype(int)
    return tablo


def olasilik_hesapla(egitim, test, cinsiyet_dahil):
    kategorik = ["meslek"]
    if cinsiyet_dahil:
        kategorik.append("cinsiyet")
    donusum = ColumnTransformer([
        ("sayilar", StandardScaler(), SAYISAL),
        ("kategoriler", OneHotEncoder(handle_unknown="ignore"), kategorik)
    ])
    model = make_pipeline(donusum, LogisticRegression(solver="liblinear", random_state=42))
    girdiler = SAYISAL + kategorik
    model.fit(egitim[girdiler], egitim["gelir"])
    return model.predict_proba(test[girdiler])[:, 1]


def oran(pay, payda):
    return pay / payda if payda else float("nan")


def metrikler(gercek, tahmin):
    tn, fp, fn, tp = confusion_matrix(gercek, tahmin, labels=[0, 1]).ravel()
    n = len(gercek)
    return {
        "n": n, "pozitif": tp + fn, "TP": tp, "TN": tn, "FP": fp, "FN": fn,
        "accuracy": oran(tp + tn, n), "hata": oran(fp + fn, n),
        "precision": oran(tp, tp + fp), "recall": oran(tp, tp + fn),
        "F1": oran(2 * tp, 2 * tp + fp + fn),
        "FNR": oran(fn, fn + tp), "FPR": oran(fp, fp + tn)
    }


def modelleri_egit(egitim, test):
    return {
        "Cinsiyet dahil": olasilik_hesapla(egitim, test, True),
        "Cinsiyet hariç": olasilik_hesapla(egitim, test, False)
    }


def grup_indeksleri(test, yas):
    if yas:
        aralik = pd.cut(test["yas"], [16, 29, 44, 59, float("inf")],
                         labels=["17–29", "30–44", "45–59", "60+"])
        if aralik.isna().any():
            raise ValueError("Yaş bilgisi eksik veya 17 yaşın altında.")
        return {ad: test.index[aralik == ad] for ad in aralik.cat.categories}
    return {
        "Kadın": test.index[test["cinsiyet"] == "Female"],
        "Erkek": test.index[test["cinsiyet"] == "Male"]
    }


def degerlendir(test, olasiliklar, esik, yas=False):
    gruplar = {"Genel": test.index, **grup_indeksleri(test, yas)}
    satirlar = []
    for ad, olasilik in olasiliklar.items():
        tahmin = pd.Series(olasilik >= esik, index=test.index)
        for grup, indeks in gruplar.items():
            sonuc = metrikler(test.loc[indeks, "gelir"], tahmin.loc[indeks])
            satirlar.append({"model": ad, "grup": grup, "esik": esik, **sonuc})
    return pd.DataFrame(satirlar)


def analiz(egitim, test, esik):
    return degerlendir(test, modelleri_egit(egitim, test), esik)


def karsilastir(sonuc):
    tablo = sonuc.set_index(["grup", "model"])[["FNR", "FPR"]]
    fark = (tablo.loc["Kadın"] - tablo.loc["Erkek"]) * 100
    return fark.add_suffix("_farki_yuzde_puan").reset_index()


def grafik_olustur(sonuc, panel=False):
    os.environ.setdefault("MPLCONFIGDIR", str(KOK / ".cache"))
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter

    sekil = Figure(figsize=(11, 5), layout="constrained")
    eksenler = sekil.subplots(1, 2, sharey=True)
    gruplar = sonuc[sonuc["grup"] != "Genel"]
    for eksen, alan, baslik in zip(eksenler, ["FNR", "FPR"],
                                   ["Yüksek geliri kaçırma", "Yanlış yüksek gelir tahmini"]):
        for grup, kayma, renk in [("Kadın", -0.18, "#096e73"), ("Erkek", 0.18, "#814517")]:
            veri = gruplar[gruplar["grup"] == grup]
            etiket = f"{grup} (n={veri['n'].iloc[0]})"
            cubuklar = eksen.bar([kayma, 1 + kayma], veri[alan], 0.34, color=renk, label=etiket)
            eksen.bar_label(cubuklar, labels=[f"%{x*100:.1f}" for x in veri[alan]], padding=4)
        eksen.set_xticks([0, 1], sonuc["model"].unique())
        eksen.set_ylim(0, 1.1)
        eksen.yaxis.set_major_formatter(PercentFormatter(1))
        eksen.set_title(baslik, fontweight="bold")
        eksen.spines[["top", "right"]].set_visible(False)
    if panel:
        eksenler[1].legend(loc="lower center", bbox_to_anchor=(0.5, 1.10),
                           ncol=2, frameon=False)
    else:
        eksenler[1].legend(frameon=False)
    sekil.suptitle(f"Gelir tahminindeki hata oranları  |  Eşik {sonuc['esik'].iloc[0]:g}", fontsize=15)
    return sekil


def grafik_ciz(sonuc, klasor):
    grafik_olustur(sonuc).savefig(klasor / "hata_oranlari.png", dpi=150)


def main():
    parser = argparse.ArgumentParser(description="Gelir tahmininde grup bazlı hata analizi")
    parser.add_argument("--esik", type=float, default=0.5)
    args = parser.parse_args()
    if not 0 <= args.esik <= 1:
        parser.error("Eşik 0 ile 1 arasında olmalı.")
    yol = KOK / "data" / "adult.zip"
    if not yol.is_file():
        parser.error("data/adult.zip bulunamadı. README'deki veri adımını uygulayın.")
    with ZipFile(yol) as arsiv:
        egitim = veri_oku(arsiv, "adult.data")
        test = veri_oku(arsiv, "adult.test")
    olasiliklar = modelleri_egit(egitim, test)
    sonuc = degerlendir(test, olasiliklar, args.esik)
    yaslar = degerlendir(test, olasiliklar, args.esik, yas=True)
    klasor = CIKTI if args.esik == 0.5 else KOK / ".cache" / "deneme"
    klasor.mkdir(parents=True, exist_ok=True)
    sonuc.to_csv(klasor / "metrikler.csv", index=False, float_format="%.8f", na_rep="NA")
    yaslar.to_csv(klasor / "yas_metrikleri.csv", index=False, float_format="%.8f", na_rep="NA")
    fark = karsilastir(sonuc)
    fark.to_csv(klasor / "karsilastirma.csv", index=False, float_format="%.4f")
    grafik_ciz(sonuc, klasor)
    print(f"Eğitim {len(egitim)} | Test {len(test)} | Eşik {args.esik}")
    print(sonuc[["model", "grup", "n", "accuracy", "F1", "FNR", "FPR"]].round(4).to_string(index=False))
    print(fark.round(2).to_string(index=False))
    print(yaslar[["model", "grup", "n", "pozitif", "FN", "accuracy", "FNR", "FPR"]].round(4).to_string(index=False))
    print("Çıktılar", klasor.relative_to(KOK))


if __name__ == "__main__":
    main()
