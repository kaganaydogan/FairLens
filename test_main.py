import math
import unittest
from zipfile import ZipFile

from main import KOK, analiz, metrikler, veri_oku


class AnalizTesti(unittest.TestCase):
    def test_bilinen_oranlar(self):
        gercek = [1] * 20 + [0] * 20
        tahmin = [1] * 15 + [0] * 5 + [1] * 2 + [0] * 18
        sonuc = metrikler(gercek, tahmin)
        self.assertAlmostEqual(sonuc["accuracy"], 0.825)
        self.assertAlmostEqual(sonuc["FNR"], 0.25)
        self.assertAlmostEqual(sonuc["FPR"], 0.10)

    def test_pozitif_yokken(self):
        sonuc = metrikler([0, 0], [0, 0])
        self.assertTrue(math.isnan(sonuc["FNR"]))
        self.assertTrue(math.isnan(sonuc["precision"]))

    def test_grup_toplamlari(self):
        with ZipFile(KOK / "data" / "adult.zip") as arsiv:
            egitim = veri_oku(arsiv, "adult.data")
            test = veri_oku(arsiv, "adult.test")
        self.assertEqual((len(egitim), len(test)), (32561, 16281))
        sonuc = analiz(egitim, test, 0.5)
        self.assertEqual(len(sonuc), 6)
        for _, model in sonuc.groupby("model"):
            tablo = model.set_index("grup")
            for alan in ["n", "TP", "TN", "FP", "FN"]:
                self.assertEqual(tablo.loc["Genel", alan],
                                 tablo.loc["Kadın", alan] + tablo.loc["Erkek", alan])
            self.assertEqual(tablo.loc["Genel", "pozitif"], 3846)
            self.assertEqual(tablo.loc["Kadın", "pozitif"], 590)
            self.assertEqual(tablo.loc["Erkek", "pozitif"], 3256)
