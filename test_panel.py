import unittest

from streamlit.testing.v1 import AppTest

from main import KOK


class PanelTesti(unittest.TestCase):
    def test_grafik_yuzdesi(self):
        from panel import yuzde

        self.assertEqual(yuzde(541 / 590), "%91,69")
        self.assertEqual(yuzde(1), "%100,00")

    def test_esik_degisimi(self):
        panel = AppTest.from_file(str(KOK / "panel.py"), default_timeout=45).run()
        self.assertFalse(panel.exception)
        self.assertEqual(panel.slider[0].value, 0.5)
        self.assertEqual(panel.dataframe[0].value.iloc[1]["FNR (%)"], "91,69")
        self.assertEqual(panel.dataframe[0].value["Kaçırılan"].tolist()[::3], [2242, 2421])
        ilk = panel.dataframe[0].value

        panel.slider[0].set_value(0.7).run()
        self.assertFalse(panel.exception)
        yeni = panel.dataframe[0].value
        self.assertTrue((yeni["Kaçırılan"] >= ilk["Kaçırılan"]).all())
        self.assertTrue((yeni["Yanlış pozitif"] <= ilk["Yanlış pozitif"]).all())
        self.assertEqual(yeni.iloc[0]["FNR (%)"], "82,48")

        panel.slider[0].set_value(0.5).run()
        self.assertTrue(panel.dataframe[0].value.equals(ilk))

    def test_yas_ve_matris(self):
        panel = AppTest.from_file(str(KOK / "panel.py"), default_timeout=45).run()
        panel.radio[0].set_value("Yaş").run()
        self.assertFalse(panel.exception)
        tablo = panel.dataframe[0].value
        self.assertEqual(len(tablo), 10)
        for _, model in tablo.groupby("Model"):
            for alan in ["Kişi", "Yüksek gelirli", "Kaçırılan", "Yanlış pozitif"]:
                self.assertEqual(model[alan].iloc[0], model[alan].iloc[1:].sum())
        panel.selectbox[0].select("60+").run()
        self.assertFalse(panel.exception)
        self.assertEqual(panel.selectbox[0].value, "60+")

    def test_esik_sinirlari(self):
        panel = AppTest.from_file(str(KOK / "panel.py"), default_timeout=45).run()
        for esik, fn, fp in [(0.0, 0, 12435), (1.0, 3846, 0)]:
            panel.slider[0].set_value(esik).run()
            self.assertFalse(panel.exception)
            genel = panel.dataframe[0].value.iloc[::3]
            self.assertEqual(genel["Kaçırılan"].tolist(), [fn, fn])
            self.assertEqual(genel["Yanlış pozitif"].tolist(), [fp, fp])
