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

Ortam hazırsa yalnızca aşağıdaki komutlar yeterli. Veri arşivi indirildikten sonra internet gerekmez.

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest -v
```

## Deney

32.561 eğitim kaydıyla iki lojistik regresyon modeli eğitildi. Yaş, eğitim yılı ve haftalık çalışma saati standartlaştırıldı. Meslek alanındaki eksikler ayrı kategoriye alındı. Kategorik değerler gösterge sütunlarına çevrildi. Dönüşümler yalnızca eğitim verisinden öğrenildi. İkinci modelde cinsiyet sadece test sonuçlarını gruplamak için kullanıldı.

Her iki model de aynı 16.281 test kaydında 0,50 eşiğiyle değerlendirildi. Yanlış negatif oranı (FNR), geliri 50.000 doları aşan kişilerden kaçırılanların oranıdır. Yanlış pozitif oranı (FPR) ise geliri bu sınırı aşmayanlar içinde yüksek gelirli tahmin edilenlerin oranıdır.

| Model | Doğruluk | Kadın FNR | Erkek FNR | FNR farkı (kadın − erkek) |
|---|---:|---:|---:|---:|
| Cinsiyet dahil | %80,73 | %91,69 | %52,24 | 39,45 yüzde puan |
| Cinsiyet hariç | %79,58 | %70,51 | %61,58 | 8,93 yüzde puan |

İlk model kadınlarda %89,08 doğruluğa ulaştı ancak yüksek gelirli 590 kadından yalnızca 49'unu buldu. Cinsiyet çıkarıldığında bu sayı 174'e yükseldi. Aynı değişiklikle yüksek gelirli erkeklerde kaçırılan kişi sayısı 1.701'den 2.005'e çıktı. Gruplar arasındaki farkın azalması her iki grubun da daha iyi sonuç aldığı anlamına gelmiyor.

![Gruplara göre hata oranları](outputs/hata_oranlari.png)

[Metrikler](outputs/metrikler.csv) oranları 0–1 aralığında, [karşılaştırma dosyası](outputs/karsilastirma.csv) farkları yüzde puan olarak gösterir.

Eşiği değiştirmek için `.\.venv\Scripts\python.exe main.py --esik 0.7` çalıştırılır. 0,50 dışındaki denemeler `.cache/deneme/` klasörüne yazılır.

## Sınırlılıklar

- 1994 ABD verileri günümüz Türkiye'sindeki gelir dağılımını temsil etmez.
- Cinsiyet analizi kaynaktaki iki kategoriyle sınırlıdır. Yüksek gelirli örnek sayıları gruplarda farklıdır.
- Meslek ve çalışma saati gibi değişkenler cinsiyetle ilişkili olabilir. Ölçülen fark tek başına ayrımcılığın nedenini göstermez.
- Veri setinde kredi geri ödemesi bilgisi yoktur. Sonuçlar kredi onayı amacıyla kullanılamaz.
