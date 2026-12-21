# FairLens | Gelir tahmininde cinsiyet ve yaş farkları

Bir finans uygulamasının yıllık gelir aralığı tahminlerini denetliyorum. Yıllık geliri 50.000 doları aşan kişileri model hangi grupta daha sık gözden kaçırıyor? Cinsiyet bilgisini girdilerden çıkarınca bu fark nasıl değişiyor?

0,50 karar eşiğinde cinsiyet girdisini çıkarmak, kadın ve erkeklerin yüksek geliri kaçırma oranları arasındaki farkı **39,45’ten 8,93 yüzde puana** indirdi. Aynı değişiklikte kaçırılan kişi sayısı **179 arttı**.

![FairLens paneli, 0,50 karar eşiğinde iki modelin karşılaştırması](docs/panel.png)

[Kurulum](#windows-üzerinde-kurulum) · [Cinsiyet sonuçları](outputs/metrikler.csv) · [Yaş sonuçları](outputs/yas_metrikleri.csv) · [KVKK tablosu](outputs/kvkk_riskleri.csv)

## Veri

[UCI Adult](https://archive.ics.uci.edu/dataset/2/adult) · Becker ve Kohavi · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Erişim 15 Aralık 2026

Proje klasöründe `data` klasörünü oluşturun. [Arşivi indirin](https://archive.ics.uci.edu/static/public/2/adult.zip) ve açmadan `data/adult.zip` olarak kaydedin. Ham kayıtlar yerelde kalır. Program UCI'nin eğitim ve test dosyalarını ayrı okur.

## Windows üzerinde kurulum

Python 3.12 ile proje dizininde PowerShell üzerinden çalıştırılır.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`py` komutu bulunamazsa ilk satırda `py -3.12` yerine Python 3.12 yorumlayıcısının tam yolunu PowerShell çağrı işleciyle kullanın (`& "C:\Python312\python.exe" -m venv .venv` örneğindeki yolu kendi kurulumunuza göre değiştirin).

Paketler kurulduktan ve veri arşivi indirildikten sonra aşağıdaki komutlar çevrimdışı çalışır.

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest -v
```

Varsayılan çalıştırma `outputs/` altında üç CSV ve bir PNG üretir. Beşinci dosya olan `kvkk_riskleri.csv` elle hazırlanmıştır. Testler için de veri arşivi gerekir.

## Etkileşimli panel

Proje klasöründe bağımlılıkları kurduktan sonra paneli başlatın.

```powershell
.\.venv\Scripts\python.exe -m streamlit run panel.py --server.address 127.0.0.1
```

Tarayıcıda [yerel paneli](http://127.0.0.1:8501) açın. Okların solunda cinsiyet girdisini kullanan modelin, sağında bu girdiyi çıkaran modelin sonuçları yer alır. Eşiği 0,50’den 0,70’e taşıyıp “Sonuç tablosu” sekmesinde kaçırılan kişi sayısını ve yanlış pozitifleri karşılaştırın.

Panel eşik değiştiğinde aynı tahmin olasılıklarını kullanır. Seçimler paneldeki sonuçları günceller. CSV indir düğmesi tarayıcıya bir kopya kaydeder. Panel, projenin `outputs/` klasörüne yazmaz. Sunucuyu durdurmak için terminalde Ctrl+C tuşlarına basın.

- **Gruplama** seçeneğiyle cinsiyet ve yaş arasında geçiş yapın. Her iki görünümde de aynı iki model karşılaştırılır.
- **Karşılaştırma** sekmesinde kaçırma oranı, yanlış pozitif oranı veya doğruluğu seçin. Çubuğun üzerine gelince kişi sayıları görünür. Sağdaki fark, cinsiyet hariç modelin oranından cinsiyet dahil modelin oranı çıkarılarak hesaplanır.
- **Hata matrisleri** sekmesinde test grubunu seçin. Satırlar gerçek sınıfı, sütunlar tahmini gösterir. TN ve TP doğru tahminleri, FP yanlış yüksek gelir tahminlerini, FN kaçırılan yüksek gelirlileri sayar.
- **Sonuç tablosu** sekmesinde kişi sayılarını ve yüzde cinsinden oranları karşılaştırın. İndirilen CSV’de aynı oranlar 0–1 aralığındadır.
- **CSV indir** seçili gruplamanın genel ve grup bazlı sonuçlarını seçili eşikte indirir. Dosyada iki modelin tüm ölçüleri bulunur. Grafik ölçüsü ve matris filtresi dosya kapsamını değiştirmez.

## Deney

![Veri hazırlığından grup bazlı sonuçlara kadar iki modelin akış şeması](docs/akis_semasi.png)

32.561 eğitim kaydıyla iki lojistik regresyon modeli eğitildi. Yaş, eğitim yılı ve haftalık çalışma saati standartlaştırıldı. Meslek alanındaki eksikler ayrı kategoriye alındı. Kategorik değerler gösterge sütunlarına çevrildi. Dönüşümler yalnızca eğitim verisinden öğrenildi. İkinci modelde cinsiyet sadece test sonuçlarını gruplamak için kullanıldı.

Her iki model de aynı 16.281 test kaydında 0,50 eşiğiyle değerlendirildi. Yanlış negatif oranı (FNR), geliri 50.000 doları aşan kişilerden kaçırılanların oranıdır. Yanlış pozitif oranı (FPR) ise geliri bu sınırı aşmayanlar içinde yüksek gelirli tahmin edilenlerin oranıdır.

| Model | Doğruluk | Kadın FNR | Erkek FNR | FNR farkı (kadın − erkek) |
|---|---:|---:|---:|---:|
| Cinsiyet dahil | %80,73 | %91,69 | %52,24 | 39,45 yüzde puan |
| Cinsiyet hariç | %79,58 | %70,51 | %61,58 | 8,93 yüzde puan |

İlk model kadınlarda %89,08 doğruluğa ulaştı ancak yüksek gelirli 590 kadından yalnızca 49'unu buldu. Cinsiyet girdisi çıkarıldığında bu sayı 174'e yükseldi. Aynı deneyde kaçırılan yüksek gelirli erkek sayısı 1.701'den 2.005'e çıktı. Böylece FNR farkı 39,45'ten 8,93 yüzde puana inerken toplam kaçırılan kişi sayısı 2.242'den 2.421'e yükseldi. Meslek ve çalışma saati gibi girdiler cinsiyetle ilişkili olabileceği için gruplar arasında hâlâ fark görülebilir. Bu deney farkın nedenini tek başına göstermez.

Yanlış pozitiflerde de iki grup farklı yönlerde değişti. Geliri sınırı aşmadığı hâlde yüksek gelirli sayılan kadınların sayısı 51’den 313’e çıktı. Erkeklerde bu sayı 844’ten 590’a indi. Genel toplam yalnızca 8 kişi arttı. Bu küçük değişim, gruplardaki büyük değişimleri tek başına göstermiyor.

![Gruplara göre hata oranları](outputs/hata_oranlari.png)

[Metrikler](outputs/metrikler.csv) oranları 0–1 aralığında, [karşılaştırma dosyası](outputs/karsilastirma.csv) farkları yüzde puan olarak gösterir.

Eşiği değiştirmek için `.\.venv\Scripts\python.exe main.py --esik 0.7` çalıştırılır. 0,50 dışındaki denemeler `.cache/deneme/` klasörüne yazılır. Yeni deneme bu klasördeki önceki sonuçları değiştirir. 0,70 eşiğinde ilk modelin yanlış negatif sayısı 2.242’den 3.172’ye yükselirken yanlış pozitif sayısı 895’ten 225’e düşer.

## Yaş gruplarında sonuçlar

İki modelde de yaş girdi olarak kullanıldı. Aşağıdaki dört aralığı test sonuçlarını ayrı ayrı incelemek için seçtim. Her kayıt tek bir yaş aralığına girer. Kaçırma oranının paydası o yaş grubundaki yüksek gelirli kişi sayısıdır.

| Yaş | Test kaydı | Yüksek gelirli | FNR (cinsiyet dahil) | FNR (cinsiyet hariç) |
|---|---:|---:|---:|---:|
| 17–29 | 4.804 | 235 | %89,79 | %93,62 |
| 30–44 | 6.198 | 1.841 | %67,08 | %73,33 |
| 45–59 | 3.868 | 1.437 | %46,97 | %50,17 |
| 60+ | 1.411 | 333 | %36,34 | %39,04 |

Cinsiyet girdisini kullanan model 17–29 yaş grubunda %94,63 doğruluğa ulaştı ancak yüksek gelirli 235 kişinin 211’ini kaçırdı. Cinsiyet çıkarılınca bu sayı 220’ye yükseldi. En yüksek ve en düşük yaş grubu FNR değerleri arasındaki fark 53,45’ten 54,58 yüzde puana çıktı. Farklar yuvarlamadan önce hesaplandı. Sonuçlar seçilen yaş sınırlarına bağlıdır.

[Yaş grubu metrikleri](outputs/yas_metrikleri.csv) iki model için doğruluk, hata oranı, precision, recall, F1, FNR, FPR ve hata matrisi sayılarını içerir. Genel satırlar bütün test kümesini özetler.

## KVKK risk değerlendirmesi

[Beş satırlık risk tablosu](outputs/kvkk_riskleri.csv), bir finans uygulamasında kayıtların doğrudan veya başka bilgilerle birlikte gerçek bir kişiyle ilişkilendirilebildiği senaryoyu ele alır. Tablodaki önlemler bu senaryo için önerilerdir. Tablo elle hazırlanmıştır ve karar eşiğinden bağımsızdır.

Yaş, meslek, cinsiyet ve gelir sınıfı bu koşulda kişisel veridir. Kanun’un 6. maddesi ırkı özel nitelikli veri olarak sayar. Adult’taki cinsiyet alanı (`sex`) kadın ve erkek kategorilerini içerir. Bu alanı 6. maddede geçen cinsel hayat bilgisinden ayrı değerlendirdim. Kaynak arşivdeki ırk sütunu (`race`) her iki deneyde de veri okunurken dışarıda bırakılır.

Değerlendirmede kişisel veri tanımı, amaçla sınırlılık, özel nitelikli veriler ve veri güvenliği için [6698 sayılı Kanun’un 3, 4, 6 ve 12. maddelerini](https://www.mevzuat.gov.tr/mevzuatmetin/1.5.6698.pdf), dolaylı tanınma riski için [Kurulun 2024/275 sayılı kararını](https://www.kvkk.gov.tr/Icerik/8862/2024-275) ve [Kurumun 6. madde değişikliğine ilişkin açıklamasını](https://www.kvkk.gov.tr/SharedFolderServer/CMSFiles/4eba766b-7425-4cd4-97f5-cb09c4cf4ef9.pdf) esas aldım.

## Güncel araştırma | Tek bir ölçü neyi gizleyebilir?

Chen ve Binnewies, üretken dil modellerinde cinsiyet önyargısını incelerken genel puandaki iyileşmenin bazı özelliklere ilişkin kalıpyargıları gizleyebildiğini gösterdi. FairLens’te benzer bir ölçüm sorununu iki grubun hata oranlarında görebiliriz. 0,50 eşiğinde cinsiyet girdisi çıkarılınca kadınlarda kaçırma oranı %91,69’dan %70,51’e indi, erkeklerde ise %52,24’ten %61,58’e çıktı. Yalnızca gruplar arasındaki farkın küçüldüğünü söyleseydik erkeklerdeki artışı gözden kaçırırdık. Bu yüzden panelde iki grubun oranlarıyla birlikte toplam kaçırılan kişi sayısını da gösteriyoruz.

Bob Jinyuan Chen ve Sebastian Binnewies, [Beyond Surface Fairness](https://arxiv.org/abs/2612.10697), arXiv ön baskısı, 7 Aralık 2026. Erişim 21 Aralık 2026.

## Kaynaklara erişim

- UCI veri arşivi ve 6698 sayılı Kanun metni 21 Aralık 2026'da kontrol edildi.
- Kurul kararı ve 6. madde değişikliğine ilişkin Kurum açıklaması 15 Aralık 2026'da incelendi.
- [scikit-learn lojistik regresyon belgeleri](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) ve [Streamlit eşik kaydırıcısı](https://docs.streamlit.io/develop/api-reference/widgets/st.slider) için erişim tarihi 21 Aralık 2026.

## Sınırlılıklar

- Oranlar tek bir test kümesinden hesaplandı. Özellikle 17–29 yaş grubunda FNR yalnızca 235 yüksek gelirli kişiye dayanıyor. Güven aralığı hesaplanmadı.
- 1994 ABD verileri günümüz Türkiye'sindeki gelir dağılımını temsil etmez.
- Cinsiyet analizi kaynaktaki iki kategoriyle sınırlıdır. Yüksek gelirli örnek sayıları gruplarda farklıdır.
- Veri setinde kredi geri ödemesi bilgisi yoktur. Sonuçlar kredi onayı amacıyla kullanılamaz.
