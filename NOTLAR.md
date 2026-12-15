# Deney notları

## 15 Aralık 2026

Test dosyasındaki gelir etiketlerinin sonunda eğitim dosyasından farklı olarak nokta vardı. Etiketleri karşılaştırmadan önce sondaki noktayı kaldırıp yalnızca iki beklenen değeri kabul eden bir kontrol ekledim. İlk eğitimde varsayılan çözücü, SciPy'nin tanımadığı bir seçenek için uyarı verdi. İkili sınıflandırma için iki modelde de liblinear kullanarak deneyi tekrarladım. Testteki 3.846 yüksek gelirli kaydın 590'ı kadın, 3.256'sı erkek grubundaydı. Grupların hata sayıları toplamını genel sonuçla karşılaştıran bir test ekledim.

Eşiği 0,50'den 0,70'e çıkardığımda cinsiyet bilgisini kullanan modelde yanlış pozitif oranı %7,20'den %1,81'e düştü. Buna karşılık yüksek gelirli kişileri kaçırma oranı %58,29'dan %82,48'e yükseldi. Eşik denemelerinin ana sonuçların üzerine yazılmaması için çıktı klasörlerini ayırdım.
