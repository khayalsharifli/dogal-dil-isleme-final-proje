# 6. Sonuçlar

Buradaki bütün sayılar `python -m talkmoves all` çıktısıdır; kaynak tablolar `results/tables/`
altındadır. Test kümesi: 63 ders, 7 137 öğrenci cümlesi, eğitimde hiç görülmemiş 6 öğretmen.

## 1. Betimsel bulgu: öğretmenin hamlesi öğrencinin yanıtını biçimlendiriyor

Test dışı 489 derste, öğretmen sırasını izleyen ilk öğrenci cümlesi (31 206 çift) incelendi.

![Geçiş matrisi](../results/figures/sekil2_gecis_matrisi.png)

| Öğretmenin son hamlesi | En olası öğrenci yanıtı | Olasılık | Beklenene göre |
| --- | --- | ---: | ---: |
| Doğruluk için zorlama | İddia öne sürme | 0,76 | 1,85× |
| Akıl yürütme için zorlama | Kanıt / gerekçe sunma | 0,62 | 6,34× |
| Öğrencileri ilişkilendirmeye yönlendirme | Başka bir öğrenciyle ilişkilendirme | 0,50 | 18,22× |
| Yineleme | İddia öne sürme | 0,60 | 1,46× |
| Hamle yok | Hamle yok | 0,63 | 1,46× |

İlişki güçlüdür: χ²(24) = 18 198,9; p < 0,001; Cramér V = 0,382 (ders bazında bootstrap
%95 GA [0,366; 0,399]). Öğretmen akıl yürütme istediğinde öğrencinin gerekçe sunma olasılığı
beklenenin 6 katına, başka bir öğrencinin fikrine tepki istediğinde ilişkilendirme olasılığı
18 katına çıkar. Ki-kare testi cümlelerin bağımsız olduğunu varsayar; aynı dersin cümleleri
bağımsız olmadığı için p-değeri iyimserdir, bu yüzden Cramér V için ders bazında güven aralığı
verilmiştir.

## 2. Ana sonuçlar

![Koşulların karşılaştırması](../results/figures/sekil3_kosul_karsilastirma.png)

| Koşul | Girdi | Macro-F1 | %95 GA | Accuracy |
| --- | --- | ---: | --- | ---: |
| A0 | yok (en sık sınıf) | 0,125 | [0,116; 0,133] | 0,452 |
| A1 | öğretmen hamlesi | 0,366 | [0,345; 0,386] | 0,600 |
| A2 | öğretmen metni | 0,338 | [0,319; 0,358] | 0,517 |
| A3 | öğretmen metni + hamlesi | 0,404 | [0,382; 0,425] | 0,599 |
| B0 | öğrenci metni | 0,529 | [0,507; 0,549] | 0,644 |
| B1 | öğrenci metni + öğretmen hamlesi | 0,552 | [0,527; 0,573] | 0,671 |
| B2 | öğrenci metni + öğretmen metni | 0,561 | [0,535; 0,582] | 0,697 |
| B3 | öğrenci metni + öğretmen metni + hamlesi | **0,579** | [0,551; 0,603] | **0,712** |

## 3. Hipotezlerin sınanması

| Karşılaştırma | Yalıtılan bileşen | Macro-F1 farkı | %95 GA | p | Sonuç |
| --- | --- | ---: | --- | ---: | --- |
| A1 − A0 | öğretmen hamlesi | +0,242 | [0,219; 0,263] | ≈ 0,001 | **H1 desteklendi** |
| A2 − A0 | öğretmen metni | +0,214 | [0,192; 0,237] | ≈ 0,001 | – |
| A3 − A2 | öğretmen hamlesi | +0,066 | [0,047; 0,086] | ≈ 0,001 | – |
| B1 − B0 | öğretmen hamlesi | +0,023 | [0,013; 0,033] | ≈ 0,001 | **H2 desteklendi** |
| B2 − B0 | öğretmen metni | +0,032 | [0,014; 0,047] | ≈ 0,001 | – |
| B3 − B2 | öğretmen hamlesi | +0,018 | [0,009; 0,029] | ≈ 0,001 | **H3 desteklendi** |

p ≈ 0,001, 2 000 tekrarlı bootstrap ile elde edilebilecek en küçük değerdir: hiçbir
yeniden örneklemede fark sıfırın altına düşmemiştir.

**Okuma:**

1. **Öğrencinin cümlesini hiç görmeden** yalnızca öğretmenin hamlesinden (14 ikili özellik)
   öğrencinin hamlesi macro-F1 0,366 ile tahmin edilir; bu, en sık sınıf temelinin (0,125)
   yaklaşık üç katıdır.
2. 14 özellikli hamle bilgisi, öğretmenin sözlerinin 52 901 özellikli TF-IDF temsilinden
   (0,338) daha bilgilendiricidir. Hamle etiketi, öğretmenin niyetinin yoğun bir özetidir.
3. Öğrencinin cümlesi biliniyorken hamle etiketinin katkısı küçülür ama kaybolmaz
   (+0,023); öğretmenin sözleri de modeldeyken bile sürer (+0,018).
4. En iyi koşul (B3), temel koşula göre macro-F1'i 0,529'dan 0,579'a, doğruluğu
   0,644'ten 0,712'ye çıkarır.

## 4. Sınıf bazında sonuçlar (F1)

| Sınıf | Test örneği | A1 | A3 | B0 | B3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hamle yok | 3 226 | 0,715 | 0,702 | 0,731 | 0,790 |
| Başka bir öğrenciyle ilişkilendirme | 475 | 0,172 | 0,214 | 0,189 | 0,241 |
| Daha fazla bilgi isteme | 144 | 0,056 | 0,103 | 0,413 | 0,480 |
| İddia öne sürme | 2 438 | 0,616 | 0,640 | 0,656 | 0,716 |
| Kanıt / gerekçe sunma | 854 | 0,271 | 0,362 | 0,656 | 0,668 |

![Karışıklık matrisleri](../results/figures/sekil4_karisiklik_matrisi.png)

* Öğretmen bağlamı (B3 − B0) en çok "daha fazla bilgi isteme" (+0,067), "iddia öne sürme"
  (+0,060) ve "hamle yok" (+0,058) sınıflarına yarar: tek kelimelik yanıtların ("Yes", "Six")
  iddia mı yoksa onay mı olduğu ancak öğretmenin ne sorduğuna bakılarak anlaşılır.
* "Başka bir öğrenciyle ilişkilendirme" bütün koşullarda en zayıf sınıftır (en iyi 0,241).
  Bu hamle tanımı gereği **başka bir öğrencinin** söylediğine bağlıdır; modelin gördüğü
  bağlam ise yalnızca öğretmen sırasıdır.
* "Kanıt / gerekçe sunma" öğrencinin kendi sözlerinden ("because", "so") büyük ölçüde
  tanınır; öğretmen bağlamı buna az şey ekler (+0,012).

## 5. Örnek türüne göre

| Örnek türü | Örnek | A3 | B0 | B3 | B3 − B0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tümü | 7 137 | 0,404 | 0,529 | 0,579 | +0,050 |
| Sıradaki ilk cümle (doğrudan yanıt) | 4 715 | 0,476 | 0,551 | 0,653 | **+0,101** |
| Sıradaki sonraki cümleler | 2 422 | 0,288 | 0,461 | 0,469 | +0,008 |
| 1 kelime | 1 922 | 0,373 | 0,373 | 0,438 | +0,065 |
| 2–5 kelime | 2 612 | 0,366 | 0,456 | 0,504 | +0,048 |
| 6+ kelime | 2 446 | 0,355 | 0,491 | 0,553 | +0,062 |
| Metni eksik (sayısal yanıt) | 157 | 0,348 | 0,151 | 0,183 | +0,032 |

Öğretmen bağlamının katkısı neredeyse tamamen **doğrudan yanıtlarda** ortaya çıkar (+0,101);
öğrenci sırasının sonraki cümlelerinde katkı yok denecek kadar azdır (+0,008). Bu, bulgunun
bir yan ürün değil, gerçekten öğretmen–öğrenci etkileşiminden kaynaklandığını gösterir.
Metni eksik cümlelerde öğrenci metni hiçbir bilgi taşımadığı için yalnızca öğretmene bakan
A3 (0,348), öğrenci metnini kullanan B0'dan (0,151) daha iyidir.

## 6. Hata analizi (B3)

B3'ün 2 056 hatasının en sık altı türü:

| Gerçek etiket | Tahmin | Hata | Tüm hatalardaki payı |
| --- | --- | ---: | ---: |
| Hamle yok | İddia öne sürme | 440 | %21,4 |
| İddia öne sürme | Hamle yok | 352 | %17,1 |
| İddia öne sürme | Kanıt / gerekçe sunma | 202 | %9,8 |
| Başka bir öğrenciyle ilişkilendirme | İddia öne sürme | 185 | %9,0 |
| Kanıt / gerekçe sunma | İddia öne sürme | 179 | %8,7 |
| Hamle yok | Daha fazla bilgi isteme | 154 | %7,5 |

Örnekler: [`tablo7_hata_ornekleri.md`](../results/tables/tablo7_hata_ornekleri.md).
Gözlenen hata başlıkları:

| Başlık | Açıklama | Örnek (kısaltılmış) |
| --- | --- | --- |
| Matematik içerikli ama görev dışı söz | Sayı ya da terim içeren her cümle "iddia" sanılıyor | "It still be 5" → gerçek: hamle yok |
| İddia ile gerekçe sınırı | "because" içeren iddia gerekçe sanılıyor; gerekçe işaretsiz olunca iddia sanılıyor | "16 x 2 is 32" → gerçek: kanıt |
| Bağlam eksikliği | İlişkilendirme, önceki öğrencinin söylediğine bağlı | "Six" → gerçek: ilişkilendirme |
| Soru biçimli ama bilgi isteği olmayan söz | Soru kelimeleri "bilgi isteme" tahminini tetikliyor | "Who was that" → gerçek: hamle yok |
| Yarım kalan cümleler | Tek kelimelik kesik sözler | "Its" → gerçek: hamle yok |

## 7. Doğrulama–test farkı

B3'ün doğrulama macro-F1'i 0,626, test macro-F1'i 0,579'dur. Farkın iki olası kaynağı vardır:
(i) test kümesi eğitimde hiç bulunmayan 6 öğretmenden oluşur, (ii) "başka bir öğrenciyle
ilişkilendirme" sınıfının payı eğitimde %12,2 iken testte %6,7'dir. Koşulların sıralaması
iki kümede de aynıdır (B3 > B2 > B1 > B0).

## 8. Çıktı dosyaları

| Dosya | İçerik |
| --- | --- |
| `results/tables/tablo3…tablo7_*.md` | Makale şablonundaki Tablo 3–7 |
| `results/tables/ek_b_*.md` | Ek B: hiperparametre seçimi |
| `results/tables/ek_c_*.md` | Ek C: ayrıntılı sonuçlar |
| `results/tables/ek_d_*.md` | Ek D: hata türleri |
| `results/tables/ek_gecis_*.md` | Geçiş analizi tabloları |
| `results/figures/sekil1…sekil4_*.png` | Şekiller |
| `results/test_predictions.csv` | Her test örneği için 8 koşulun tahmini |
| `results/ozet.json` | Sonuçların makinece okunur özeti |
