# 1. Öğretim Üyesinin Gereksinimleri ve Karşılanma Yerleri

Bu belge, dersin duyurusunda ve makale şablonunda istenen her maddeyi depodaki somut
karşılığıyla eşleştirir. Amaç: "istenen neydi, nerede karşılandı" sorusuna tek bakışta cevap vermek.

## 1.1. Duyurudaki koşullar

| # | Gereksinim | Nasıl karşılandı | Nerede |
| ---: | --- | --- | --- |
| 1 | Paylaşılan dört veri setinden biri seçilecek | TalkMoves (öğretmen–öğrenci sınıf diyalogları) seçildi | `data/raw/TalkMoves-main/` |
| 2 | Çalışma yalnızca seçilen veri setiyle yürütülecek | Başka veri, ek etiket veya önceden eğitilmiş dil modeli **kullanılmadı**; bütün temsiller (TF-IDF) eğitim kümesinden öğrenilir | `src/talkmoves/features.py` |
| 3 | Bir araştırma sorusu belirlenecek | "Öğretmenin konuşma hamlesi, öğrencinin konuşma hamlesi hakkında metnin ötesinde bilgi taşıyor mu?" | `docs/02_arastirma_tasarimi.md` |
| 4 | "Veri seti İngilizcedir" | Ön işleme İngilizceye göre yapıldı; Türkçeye özgü adımlar (İ/ı dönüşümü vb.) uygulanmadı ve bunun gerekçesi yazıldı | `docs/02_arastirma_tasarimi.md` §4 |
| 5 | **"Aynı dersin cümlelerini eğitim ve test kümelerine dağıtmayın"** | Bölme cümle değil **ders grubu** bazındadır. Test = veri setinin resmî 63 dersi; doğrulama, eğitim derslerinden grup bazında ayrılır. Aynı dersin parçaları, kopya transkriptler ve aynı öğretmenin dersleri aynı grupta tutulur. Kod, bir ders veya grup iki kümeye düşerse hata verir | `src/talkmoves/data/groups.py`, `src/talkmoves/data/split.py`, `results/tables/ek_sizinti_denetimi.md` |
| 6 | Yaklaşık 20 sayfalık bilimsel makale | Şablon doldurularak hazırlandı | `makale/` |

## 1.2. Makale şablonundaki bölümler

| Şablon bölümü | İstenen | Kaynağı (kod / çıktı) |
| --- | --- | --- |
| Özet | Ana sonuç **sayısal** olarak | `results/tables/tablo6_test_sonuclari.md`, `results/ozet.json` |
| 1.3 Araştırma sorusu ve hipotez | Ölçülebilir soru, yönü belirtilmiş hipotez | `docs/02_arastirma_tasarimi.md` §1–2 |
| Tablo 2 – Veri setinin özellikleri | Ad, kaynak, dil, biçim, kayıt sayısı, lisans | `docs/03_veri_seti.md` §1 |
| Tablo 3 – Veri temizleme adımları | Her adımda kalan kayıt | `results/tables/tablo3_temizleme_adimlari.md` (`data/cleaning.py`, `data/pairs.py`) |
| 3.3 Dağılımlar (Şekil 1) | Sınıf, uzunluk, konuşmacı dağılımı | `results/figures/sekil1_sinif_dagilimi.png`, `ek_derlem_ozeti`, `ek_*_hamle_dagilimi`, `ek_cift_istatistikleri` |
| 3.4 Veri kalitesi | Eksik alan, tekrar, dengesizlik, hatalı etiket | `docs/03_veri_seti.md` §4, `ek_benzer_dersler` |
| 3.5 Etiketleme | Yalnızca yeni etiket üretildiyse | Yeni etiket **üretilmedi**; veri setinin hazır etiketleri kullanıldı |
| 4.1 Görev tanımı | Girdi ve çıktı | `src/talkmoves/conditions.py` |
| 4.2 Ön işleme | Kararlar ve gerekçeleri | `src/talkmoves/data/cleaning.py`, `src/talkmoves/features.py` |
| Tablo 4 – Veri bölme | Örnek ve grup sayıları, tohum, sızıntı denetimi | `results/tables/tablo4_veri_bolme.md`, `ek_sizinti_denetimi.md` |
| Tablo 5 – Deney koşulları | Temel + karşılaştırma koşulları, sabit tutulanlar | `results/tables/tablo5_deney_kosullari.md` |
| 4.5 Model ve ayarlar | Dönüşümler yalnızca eğitim verisinde kurulur; test yalnızca sonda | `src/talkmoves/models.py` (`Pipeline`), `ek_b_hiperparametre_secimi.md` |
| 4.6 Değerlendirme | Macro-F1, sınıf bazında ölçütler, karışıklık matrisi, anlamlılık | `src/talkmoves/evaluation/` |
| 4.7 Yazılım ortamı | Sürümler ve donanım | `docs/05_kutuphaneler_ve_kaynaklar.md` |
| Tablo 6 – Test sonuçları | Tüm skorlar **aynı test kümesinden** | `results/tables/tablo6_test_sonuclari.md` |
| 5.2 Sınıf / örnek türü (Şekil 2) | Sınıf bazında F1, karışıklık matrisi | `ek_c_sinif_bazinda_*`, `ek_c_ornek_turune_gore_sonuclar`, `sekil4_karisiklik_matrisi.png` |
| Tablo 7 – Hatalı örnekler | Temsil edici, kısaltılmış örnekler | `results/tables/tablo7_hata_ornekleri.md`, `ek_d_en_sik_karisikliklar.md` |
| 5.4 Farkın yorumu | Farkın büyüklüğü ve belirsizliği | `results/tables/ek_c_karsilastirmalar.md` |
| Ek B – Hiperparametreler | Arama ızgarası ve seçilen değerler | `results/tables/ek_b_hiperparametre_secimi.md` |
| Ek C – Ayrıntılı sonuçlar | – | `results/tables/ek_c_*.md` |
| Ek D – Ek hata örnekleri | – | `results/tables/tablo7_hata_ornekleri.md` |

## 1.3. Teslim kontrol listesi

| Şablondaki madde | Durum | Kanıt |
| --- | --- | --- |
| Özette ana sonuç sayısal olarak verildi | ✔ | Makale, Özet |
| Araştırma sorusu ölçülebilir, hipotez yönü belirtildi | ✔ | `docs/02_arastirma_tasarimi.md` |
| Veri bölmede sızıntı kontrol edildi (tekrarlar, aynı ders) | ✔ | `ek_sizinti_denetimi.md`; `assert_no_leakage` her çalıştırmada denetler |
| Dönüşümler yalnızca eğitim verisinde kuruldu, test yalnızca sonda kullanıldı | ✔ | `models.py`: TF-IDF `Pipeline` içinde; C seçimi doğrulama kümesinde |
| Sonuçlar aynı test kümesinden, sınıf bazında ve hata analiziyle verildi | ✔ | `tablo6`, `ek_c_*`, `tablo7` |
| Örneklerde kimlik belirleyici bilgi yok | ✔ | Veri seti yazarlarca anonimleştirilmiştir; makaledeki örneklerde ad geçen cümleler seçilmedi |
| Yapay zekâ kullanımı açıklandı | Makalenin 6.4 bölümünde yazar tarafından beyan edilir | Makale §6.4 |
| Çalıştırılabilir kod: veri yükleme → ön işleme → deney → değerlendirme | ✔ | `python -m talkmoves all` |
| README: kütüphaneler, verinin kaynağı, dosya yolları, çalıştırma sırası | ✔ | `README.md` |
