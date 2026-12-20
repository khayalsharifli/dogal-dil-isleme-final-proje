# 3. Veri Seti

## 1. Veri setinin özellikleri

| Özellik | Açıklama |
| --- | --- |
| Ad ve sürüm | TalkMoves Dataset; dersin sorumlusunun paylaştığı arşiv (`TalkMoves-main`, GitHub deposunun ana dalı) |
| Kaynak | Suresh ve ark. (2022), LREC; <https://github.com/SumnerLab/TalkMoves> |
| İçerik | K-12 (ilkokuldan liseye) matematik derslerinin insan eliyle yazıya dökülmüş transkriptleri |
| Dil | İngilizce (az sayıda ders başka dilden çevrilmiştir) |
| Dosya biçimi | Excel (`.xlsx`); ders başına bir dosya + iki birleşik dosya (resmî eğitim / test) |
| Kayıt sayısı | 566 ders, 234 002 cümle (174 168 öğretmen, 59 834 öğrenci) |
| Alanlar | `Turn`, `Speaker`, `Sentence`, `Tag` (öğretmen hamlesi), `StudentTag` (öğrenci hamlesi), `Transcript` |
| Tam veri / alt küme | Tam veri kullanıldı; yalnızca 12 kopya ders çıkarıldı (bkz. §4) |
| Etiketler | Öğretmen: 6 hamle + "yok"; öğrenci: 4 hamle + "yok"; cümle düzeyinde, uzman kodlayıcılarca |
| Lisans | CC BY-NC-SA 4.0 |

Dosya adı `train_data_504` olsa da dosyada 503 farklı ders adı vardır; resmî test dosyasında 63.

## 2. Etiketler

Tanımlar veri setindeki `Coding Manual.pdf` belgesine dayanır. Sayısal kodlar hazır dosyalardaki kodlardır.

**Öğretmen hamleleri** (`Tag`)

| Kod | Özgün ad | Türkçe karşılığı | Kısaca |
| ---: | --- | --- | --- |
| 0 | None | Hamle yok | Hiçbir hamleye girmeyen cümle |
| 1 | Keeping everyone together | Herkesi bir arada tutma | Öğrencileri dinlemeye ve katılmaya yönlendirme |
| 2 | Getting students to relate | Öğrencileri ilişkilendirmeye yönlendirme | Bir öğrenciden başka bir öğrencinin fikrine tepki isteme |
| 3 | Restating | Yineleme | Öğrencinin söylediğini aynen tekrar etme |
| 4 | Revoicing | Yeniden seslendirme | Öğrencinin fikrini başka sözcüklerle ifade etme |
| 5 | Press for accuracy | Doğruluk için zorlama | Matematiksel bir yanıt, terim ya da işlem isteme |
| 6 | Press for reasoning | Akıl yürütme için zorlama | Açıklama, gerekçe ya da kanıt isteme |

**Öğrenci hamleleri** (`StudentTag`, bu çalışmanın hedef değişkeni)

| Kod | Özgün ad | Türkçe karşılığı | Kısaca |
| ---: | --- | --- | --- |
| 0 | None | Hamle yok | Hiçbir hamleye girmeyen cümle |
| 1 | Relating to another student | Başka bir öğrenciyle ilişkilendirme | Bir arkadaşının fikrine katılma, karşı çıkma ya da onu geliştirme |
| 2 | Asking for more information | Daha fazla bilgi isteme | Soru sorma, yardım ya da açıklama isteme |
| 3 | Making a claim | İddia öne sürme | Matematiksel bir yanıt ya da sav söyleme |
| 4 | Providing evidence / reasoning | Kanıt / gerekçe sunma | Düşüncesini açıklama, gerekçelendirme |

Ham transkriptlerdeki özgün numaralar (1, 2, 3, 4, 5, 8, 9) hazır dosyalarda 0–6 aralığına
indirgenmiştir. Bu eşleme bir ders üzerinde ham dosya ile hazır dosyanın etiket sayıları
karşılaştırılarak doğrulanmıştır (ör. `TalkBack.Year1.Benson.Fall.121019`: ham dosyada
"8 – press for accuracy" 49 kez, hazır dosyada kod 5 de 49 kez).

## 3. Ham veriden deney verisine

Güncel sayılar: [`results/tables/tablo3_temizleme_adimlari.md`](../results/tables/tablo3_temizleme_adimlari.md)

| Adım | İşlem | Kalan kayıt |
| ---: | --- | ---: |
| 0 | Ham veri (resmî eğitim + test dosyaları) | 234 002 cümle |
| 1 | Etiketin konuşmacıya göre belirlenmesi (72 çift etiketli satır) | 234 002 cümle |
| 2 | Boşluk normalleştirme; 1 218 boş metne yer tutucu | 234 002 cümle |
| 3 | 12 kopya dersin çıkarılması | 230 432 cümle |
| 4 | Analiz birimi: yalnızca öğrenci cümleleri | 58 690 öğrenci cümlesi |
| 5 | Öncesinde öğretmen sırası olmayanların çıkarılması | 58 423 öğrenci cümlesi |

## 4. Veri kalitesi bulguları

Bu bulgular veri incelenirken saptanmış ve kodda açıkça ele alınmıştır.

| Bulgu | Büyüklük | Ele alınışı |
| --- | --- | --- |
| **Kopya transkriptler:** aynı ders farklı dosya adıyla iki kez yer alıyor (ör. `Barry.Fall.121420` ≈ `Wolfram.Fall.121720-3`, örtüşme %99) | 12 ders | Biri çıkarıldı (`data/groups.py: find_duplicates`) |
| **Kısmen örtüşen dersler:** aynı kaydın farklı kesitleri | 4 ders çifti | Aynı grupta tutuldu; eğitim/doğrulama arasında bölünmez |
| **Boş metinli cümleler:** hazır dosyalarda metin `"nan"`. Ham dosyalarla karşılaştırıldığında bunların çoğunun yalnızca sayıdan oluşan yanıtlar olduğu görülür (ör. "200") | 1 218 cümle (%0,5) | Silinmedi; `bosmetin` yer tutucusu verildi |
| **"None" kelimesi:** pandas bu metni varsayılan olarak eksik değer sayar | 12 cümle | Okuma sırasında bu davranış kapatıldı (`data/loading.py`, `data/store.py`) |
| **Çift etiketli satırlar:** hem öğretmen hem öğrenci etiketi dolu | 72 satır | Konuşmacı sütununa göre tek etiket tutuldu |
| **Boş `Turn` değerleri** | 16 260 satır | `Turn` kullanılmadı; sıralar konuşmacı değişiminden türetildi |
| **Sınıf dengesizliği** | "Hamle yok" %42, "bilgi isteme" %3 | `class_weight="balanced"`, ana ölçüt macro-F1 |
| **Kümeler arası dağılım farkı:** "başka öğrenciyle ilişkilendirme" eğitimde %12,2, testte %6,7 | – | Sınırlılık olarak raporlandı |
| **Tekrarlanan kısa yanıtlar:** "Yes", "Okay" gibi | Öğrenci cümlelerinin %37'sinin metni başka bir cümleyle aynı | Silinmedi: sınıf diyaloğunun doğal özelliğidir; sızıntı ders düzeyinde önlenir |
| **Ham etiket yazım farkları:** "getting S / SS / students to relate" | Ham dosyalarda | Hazır dosyalar kullanıldığı için etkilemez |

## 5. Bölme ve sızıntı denetimi

Güncel sayılar: [`tablo4_veri_bolme.md`](../results/tables/tablo4_veri_bolme.md),
[`ek_sizinti_denetimi.md`](../results/tables/ek_sizinti_denetimi.md)

| Küme | Örnek | Ders | Grup |
| --- | ---: | ---: | ---: |
| Eğitim | 45 388 | 430 | 59 |
| Doğrulama | 5 898 | 59 | 11 |
| Test | 7 137 | 63 | 6 |

| Küme çifti | Ortak ders | Ortak grup | En yüksek içerik örtüşmesi |
| --- | ---: | ---: | ---: |
| Eğitim – Doğrulama | 0 | 0 | 0,197 |
| Eğitim – Test | 0 | 0 | 0,083 |
| Doğrulama – Test | 0 | 0 | 0,027 |

Test kümesindeki 6 grup, eğitim ve doğrulamada hiç dersi bulunmayan 6 öğretmendir; yani
test başarısı **görülmemiş öğretmenlere** genellemeyi ölçer.

## 6. Kişisel veri

Veri seti yazarlarca anonimleştirilmiş olarak yayımlanmıştır (Suresh ve ark., 2022).
Bu depo veriye yeni bir kişisel bilgi eklemez. Makalede kullanılan örnek cümleler,
içinde kişi adı geçmeyenlerden seçilmiştir.
