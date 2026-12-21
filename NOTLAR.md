# Deney notları

## 15 Aralık 2026

Test dosyasındaki gelir etiketlerinin sonunda eğitim dosyasından farklı olarak nokta vardı. Etiketleri karşılaştırmadan önce sondaki noktayı kaldırıp yalnızca iki beklenen değeri kabul eden bir kontrol ekledim. İlk eğitimde varsayılan çözücü, SciPy'nin tanımadığı bir seçenek için uyarı verdi. İkili sınıflandırma için iki modelde de liblinear kullanarak deneyi tekrarladım. Testteki 3.846 yüksek gelirli kaydın 590'ı kadın, 3.256'sı erkek grubundaydı. Grupların hata sayıları toplamını genel sonuçla karşılaştıran bir test ekledim.

Eşiği 0,50'den 0,70'e çıkardığımda cinsiyet bilgisini kullanan modelde yanlış pozitif oranı %7,20'den %1,81'e düştü. Buna karşılık yüksek gelirli kişileri kaçırma oranı %58,29'dan %82,48'e yükseldi. Eşik denemelerinin ana sonuçların üzerine yazılmaması için çıktı klasörlerini ayırdım.

## 20 Aralık 2026

Panelde eşiği her değiştirdiğimde modelleri yeniden eğitmemek için eğitim ve değerlendirme adımlarını ayırdım. Aynı olasılıklara 0,70 eşiğini uyguladığımda cinsiyet dahil model 3.172, cinsiyet hariç model 3.357 yüksek gelirli kişiyi kaçırdı. Eşiği tekrar 0,50 yaptığımda ilk tablodaki tüm değerlerin geri geldiğini otomatik testle kontrol ettim. Eşik 1,00 olduğunda iki model de 3.846 yüksek gelirli kişinin tamamını kaçırdı. Bu örnekte gruplar arasındaki fark sıfır olsa da model yüksek gelirli kimseyi bulamadı.

## 21 Aralık 2026

İki modelin olasılıklarını yaş gruplarına göre de değerlendirdim. İlk grafik denemesinde kadınların kaçırma oranı %0,92 görünüyordu. Etikete yüzde işareti eklerken oranı 100 ile çarpmayı atlamıştım. Düzelttikten sonra 541 / 590 oranının %91,69 göründüğünü test ettim. Panelden indirdiğim 0,50 yaş ve 0,70 cinsiyet sonuçlarını aynı eşikteki komut satırı çıktılarıyla karşılaştırdım. İki dosyanın da satırları ve değerleri eşleşti.

Koyu sistem temasında gruplama seçenekleri ve seçili olmayan sekmeler açık zemin üzerinde neredeyse görünmüyordu. Panelin açık yüzeylerinde etiketlere sabit metin renkleri verdim. Chrome’da açık ve koyu sistem temalarını masaüstünde ve 390 piksel genişlikte kontrol ettim. Ölçtüğüm etiketlerde en düşük kontrast yaklaşık 6,15:1 oldu.

Temiz bir sanal ortamda requirements.txt ile kurulum yaptım. Ana analizi 0,50 ve 0,70 eşiklerinde çalıştırdım. Varsayılan eşikte yeniden üretilen üç CSV’yi satır sonlarını eşitleyerek, grafiği ise dosya içeriği üzerinden depodaki sonuçlarla karşılaştırdım. Sonuçlar eşleşti ve yedi test geçti. KVKK tablosu elle hazırlandığı için bu karşılaştırmadan ayrı olarak beş satır içerdiğini kontrol ettim.
