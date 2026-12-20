import unittest

from streamlit.testing.v1 import AppTest

from main import KOK


class PanelTesti(unittest.TestCase):
    def test_esik_degisimi(self):
        panel = AppTest.from_file(str(KOK / "panel.py"), default_timeout=45).run()
        self.assertFalse(panel.exception)
        self.assertEqual(panel.slider[0].value, 0.5)
        self.assertEqual(panel.metric[0].value, "39,45 → 8,93")
        self.assertEqual(panel.metric[1].value, "2.242 → 2.421")
        ilk = panel.dataframe[0].value

        panel.slider[0].set_value(0.7).run()
        self.assertFalse(panel.exception)
        yeni = panel.dataframe[0].value
        self.assertTrue((yeni["Kaçırılan"] >= ilk["Kaçırılan"]).all())
        self.assertTrue((yeni["Yanlış pozitif"] <= ilk["Yanlış pozitif"]).all())
        self.assertEqual(yeni.iloc[0]["FNR (%)"], "82,48")

        panel.slider[0].set_value(0.5).run()
        self.assertTrue(panel.dataframe[0].value.equals(ilk))
