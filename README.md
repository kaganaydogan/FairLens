# FairLens | Gelir tahmininde grup bazlı hata analizi

Yıllık geliri 50.000 doları aşan kişileri model hangi grupta daha sık gözden kaçırıyor? Cinsiyet bilgisini girdilerden çıkarınca bu fark nasıl değişiyor?

## Veri

[UCI Adult](https://archive.ics.uci.edu/dataset/2/adult) · Becker ve Kohavi · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Erişim 15 Aralık 2026

[Arşivi indir](https://archive.ics.uci.edu/static/public/2/adult.zip) ve açmadan `data/adult.zip` olarak kaydet. Ham kayıtlar yerelde kalır. Program UCI'nin eğitim ve test dosyalarını ayrı okur.

## Windows üzerinde kurulum

Python 3.12 ile proje dizininde PowerShell üzerinden çalıştırılır.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
