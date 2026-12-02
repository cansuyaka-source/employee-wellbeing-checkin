# Haftalık İyi Oluş & Odak Check-in Otomasyonu

Çalışanları denetim veya performans baskısı hissettirmeden, haftalık iş yükü dengesini, motivasyon/netlik durumunu ve destek ihtiyaçlarını 60 saniyede ölçen psikolojik açıdan güvenli bir mini check-in ve veri analiz prototipi.

## Proje Ne Yapıyor?
* **Hafif Check-in Arayüzü (`frontend/index.html`):** Haftada bir kez doldurulan 3 kısa soru ile çalışanların enerjisini ve ihtiyaçlarını toplar, yargılamayan destekleyici bir geri bildirim gösterir ve veriyi CSV olarak dışa aktarır.
* **Yapılandırılmış SQL Tablosu (`sql/01_schema.sql` & `sql/02_seed_data.sql`):** Yanıtları kurallı bir tabloda saklar; ekip bazlı ortalama skorları ve öne çıkan destek taleplerini (`sql/03_analytics_queries.sql`) analiz eder.
* **Otomatik Veri Aktarımı ve Özet (`scripts/analyze_checkins.py`):** İndirilen CSV dosyasını okuyup SQLite veritabanına (`wellbeing.db`) aktarır ve ekip bazlı haftalık nabız özetini üretir.

## Temel Yaklaşım
Amaç bireysel takip değil; **ekip düzeyindeki sürtünme noktalarını** (toplantı yoğunluğu, belirsiz öncelikler veya odak ihtiyacı) erken fark edip çalışma düzenini destekleyici yönde iyileştirmektir.
