# 2. Araştırma Tasarımı

## 1. Araştırma sorusu

Şablondaki örnek soru "önceki konuşma sırasını modele eklemek öğretmenin konuşma işlevini
sınıflandırmayı iyileştiriyor mu?" idi. Bu çalışma aynı veriyle ters yönden bakar:
öğretmenin söylediği, **öğrencinin** ne yapacağını ne kadar belirliyor?

> **Ana soru.** Öğretmenin konuşma hamlesi (talk move), öğrencinin konuşma hamlesini
> belirlemede metnin taşıdığı bilginin ötesinde ölçülebilir bir katkı sağlıyor mu?

Soru iki ölçülebilir alt soruya ayrılır:

| | Alt soru | Ölçüm |
| --- | --- | --- |
| **AS1** | Öğrencinin cümlesi hiç görülmeden, yalnızca öğretmenin son söyledikleriyle öğrencinin hamlesi ne ölçüde tahmin edilebilir? | Görev A: A1, A2, A3 koşullarının A0'a göre test macro-F1'i |
| **AS2** | Öğrencinin cümlesi biliniyorken, öğretmenin hamle etiketi sınıflandırmayı iyileştiriyor mu? | Görev B: B1 − B0 ve B3 − B2 macro-F1 farkları |

## 2. Hipotezler

* **H1.** Öğretmen hamlesini kullanan koşul (A1), en sık sınıfı tahmin eden temel koşula (A0)
  göre macro-F1 değerinde **daha yüksek** sonuç verir.
* **H2.** Öğrenci metnine öğretmen hamlesi eklenen koşul (B1), yalnızca öğrenci metnini
  kullanan temel koşula (B0) göre macro-F1 değerinde **daha yüksek** sonuç verir.
* **H3.** Öğretmenin metni zaten modeldeyken hamle etiketini eklemek (B3), eklememeye (B2)
  göre macro-F1 değerinde **daha yüksek** sonuç verir; yani hamle etiketi, metinden
  kelime düzeyinde çıkarılamayan bilgi taşır.

Bir hipotez, ders bazında bootstrap ile hesaplanan %95 güven aralığı sıfırı içermiyorsa
desteklenmiş sayılır.

## 3. Analiz birimi

Analiz birimi **öğrenci cümlesidir**; her öğrenci cümlesi, kendisinden hemen önceki
**öğretmen sırası** ile eşleştirilir.

```text
Öğretmen: "Im wondering which is bigger one half or two thirds"      hamle: yok
Öğretmen: "Why dont you work with your partner and see if ..."       hamle: herkesi bir arada tutma
                                                                     ─────────── öğretmen sırası
Öğrenci : "Well weve got that whole this is the whole ..."           HEDEF: iddia öne sürme
```

Her çift için öğretmen tarafından üç bilgi çıkarılır:

| Bilgi | Tanım | Sütun |
| --- | --- | --- |
| Öğretmen metni | Sıranın son 3 cümlesi | `teacher_text` |
| Son hamle | Sıranın son cümlesinin hamlesi (7 ikili özellik) | `t_last_0 … t_last_6` |
| Sıradaki hamleler | Sıra boyunca geçen hamlelerin kümesi (7 ikili özellik) | `t_run_0 … t_run_6` |

`Turn` sütunu derslerin bir kısmında boştur; bu yüzden sıralar konuşmacı değişiminden
yeniden türetilir (`src/talkmoves/data/pairs.py`).

## 4. Ön işleme kararları

| Karar | Gerekçe |
| --- | --- |
| Küçük harfe çevirme | Sözlüğü küçültür; noktalaması silinmiş metinde büyük harf güvenilir bir ipucu değildir |
| Noktalama | Veri setinin hazır dosyalarında yazarlarca silinmiştir; geri eklenmedi (karşılaştırılabilirlik) |
| Durak kelimeler **atılmaz** | "why", "because", "so", "not" gibi işlev kelimeleri hamlenin başlıca ipuçlarıdır |
| Tek karakterli belirteçler **tutulur** | Matematik dersinde "5", "x" gibi yanıtlar anlam taşır |
| Sayılar olduğu gibi tutulur | "200" gibi yanıtlar "iddia öne sürme" sınıfının tipik örneğidir |
| Boş metinler silinmez, `bosmetin` yer tutucusu alır | Bu cümleler etiketlidir ve çoğu yalnızca sayıdan oluşan yanıtlardır (bkz. `03_veri_seti.md`) |
| Türkçeye özgü adımlar (İ/ı, ek ayırma) uygulanmaz | Veri seti İngilizcedir |
| Kök bulma / lemmatizasyon yok | Ek kaynak (sözlük, model) gerektirir; çalışma yalnızca veri setiyle sınırlıdır |

## 5. Deney koşulları

Hedef her koşulda aynıdır: öğrencinin konuşma hamlesi (5 sınıf). Değişen tek şey modele
verilen bilgidir.

| Koşul | Görev | Öğrenci metni | Öğretmen metni | Öğretmen hamlesi | Rolü |
| --- | --- | :---: | :---: | :---: | --- |
| A0 | A – yanıt tahmini | | | | Temel: en sık sınıf |
| A1 | A | | | ✔ | Yalnızca hamle etiketi |
| A2 | A | | ✔ | | Yalnızca öğretmenin sözleri |
| A3 | A | | ✔ | ✔ | Sözler + hamle |
| B0 | B – sınıflandırma | ✔ | | | Temel: yalnızca öğrenci cümlesi |
| B1 | B | ✔ | | ✔ | + hamle |
| B2 | B | ✔ | ✔ | | + öğretmenin sözleri |
| B3 | B | ✔ | ✔ | ✔ | + ikisi birden |

**Sabit tutulanlar:** veri bölmesi, ön işleme, TF-IDF ayarları (kelime 1–2-gram, `min_df=2`,
alt-doğrusal tf), sınıflandırıcı (çok sınıflı lojistik regresyon, `class_weight="balanced"`),
C arama ızgarası ve seçim ölçütü.

**Sınanan karşılaştırmalar** (her biri tek bir bileşeni yalıtır):
A1−A0, A2−A0, A3−A2, B1−B0, B2−B0, B3−B2.

## 6. Veri bölme

| Küme | Kaynağı | Kullanımı |
| --- | --- | --- |
| Test | Veri setinin resmî 63 test dersi | Yalnızca son değerlendirme, bir kez |
| Doğrulama | Resmî eğitim derslerinin gruplarının %15'i (tohum = 42) | C seçimi, hata analizi koşulunun seçimi |
| Eğitim | Kalan eğitim dersleri | TF-IDF sözlüğü ve model ağırlıkları |

Bölme **grup** bazındadır. İki ders şu durumlarda aynı gruptadır:

1. Aynı ders serisinin parçalarıysa (ör. "Boats and Fish 1…4", "… pt 1 … pt 8"),
2. Subset 2'de aynı öğretmene aitse,
3. Uzun cümlelerinin en az %30'u ortaksa.

Uzun cümlelerinin en az %80'i ortak olan dersler kopya sayılır ve biri çıkarılır.

## 7. Model ve hiperparametre seçimi

* Temsil: kelime 1–2-gram TF-IDF; öğretmen ve öğrenci metni **ayrı** sözlüklerle.
* Sınıflandırıcı: çok sınıflı lojistik regresyon (L2), `class_weight="balanced"`.
* Seçim: `C ∈ {0,03; 0,1; 0,3; 1; 3; 10}`; her koşul için doğrulama macro-F1'i en yüksek
  olan değer seçilir, eşitlikte küçük olan.
* TF-IDF `Pipeline` içindedir: sözlük ve idf ağırlıkları yalnızca eğitim kümesinden öğrenilir.

Lojistik regresyonun seçilme nedeni: (i) dış kaynak gerektirmez, (ii) belirlenimcidir
(aynı tohumla aynı sonuç), (iii) GPU'suz bir bilgisayarda bütün deney yaklaşık 6 dakikada biter,
(iv) koşullar arasındaki farkı model karmaşıklığına değil girdiye bağlamayı kolaylaştırır.

## 8. Değerlendirme

* **Ana ölçüt:** macro-F1 (sınıflar dengesiz: "hamle yok" %45, "bilgi isteme" %2).
* **Ek ölçütler:** accuracy, ağırlıklı F1; sınıf bazında precision, recall, F1; karışıklık matrisi.
* **Belirsizlik:** ders bazında (kümeli) bootstrap, 2 000 tekrar, %95 yüzdelik güven aralığı.
  Aynı dersin cümleleri bağımsız olmadığı için yeniden örnekleme birimi cümle değil derstir.
* **Karşılaştırma:** iki koşul aynı yeniden örneklemelerle puanlanır (eşleştirilmiş fark);
  p-değeri, farkın sıfırın öbür yanına düşme sıklığından hesaplanır. 2 000 tekrarla elde
  edilebilecek en küçük p-değeri ≈ 0,001'dir.
* **Betimsel analiz:** öğretmenin son hamlesi × öğrencinin ilk yanıtı çapraz tablosu,
  koşullu olasılıklar, kaldıraç (lift) ve Cramér V (test dışı derslerde).

## 9. Bilinen sınırlılıklar

* Öğretmen hamlesi etiketleri **insan kodlayıcıların** etiketleridir. Gerçek bir uygulamada
  bu etiketler bir modelden gelir ve hata içerir; bu nedenle hamle etiketinin katkısı bir
  üst sınır olarak okunmalıdır.
* Yalnızca doğrusal bir model ve torba-kelime temsili sınandı; sonuçlar bu aileyle sınırlıdır.
* Bağlam yalnızca hemen önceki öğretmen sırasıdır; daha geriye bakılmadı.
* Veri ABD ağırlıklı, İngilizce matematik dersleridir; başka dil ve derslere genellenemez.
