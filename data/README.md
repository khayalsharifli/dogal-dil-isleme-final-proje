# Veri

## `raw/TalkMoves-main/` — TalkMoves veri seti

Dersin sorumlusu tarafından paylaşılan `ogretmen_ogrenci_diyaloglari.zip` arşivinin
açılmış hâlidir; içeriği **değiştirilmemiştir**. Proje yalnızca bu klasördeki veriyi kullanır.

| Yol | İçerik | Bu projede kullanımı |
| --- | --- | --- |
| `data/train_data_504.xlsx` | Resmî eğitim bölümü: 503 ders, 203 601 cümle | **Kullanılır** (eğitim + doğrulama) |
| `data/test_data_63.xlsx` | Resmî test bölümü: 63 ders, 30 401 cümle | **Kullanılır** (yalnızca son değerlendirme) |
| `Coding Manual.pdf` | Konuşma hamlelerinin tanımları ve kodlama kuralları | Etiket tanımları için başvuru |
| `data/Subset 1/`, `data/Subset 2/` | Ders başına ham transkriptler (noktalama ve zaman damgası içerir) | Etiket eşlemesini doğrulamak için incelendi |
| `data/*WithDialogActs/` | Otomatik üretilmiş diyalog eylemi etiketli transkriptler | Kullanılmaz |
| `data/*.tsv` | Yazarların model girdisi biçimindeki dosyaları | Kullanılmaz |
| `data/Datasheet for Public Release.xlsx` | Ders bazında üst veri (sınıf düzeyi, tarih vb.) | Veri seti betimlemesi için başvuru |
| `code/` | Yazarların kendi not defterleri | Kullanılmaz; çalıştırılmaz |

Sütunlar (`train_data_504.xlsx`, `test_data_63.xlsx`): `Turn`, `Speaker` (T/S), `Sentence`,
`Tag` (öğretmen hamlesi 0–6), `StudentTag` (öğrenci hamlesi 0–4), `Transcript` (ders dosyası).

**Kaynak:** <https://github.com/SumnerLab/TalkMoves> — Suresh ve ark. (2022), LREC.
**Lisans:** CC BY-NC-SA 4.0 (bkz. `raw/TalkMoves-main/LICENSE`). Ticari olmayan kullanım,
atıf ve aynı lisansla paylaşım koşullarıyla dağıtılabilir.

## `processed/` — ara veriler (depoya eklenmez)

`python -m talkmoves prepare` komutu ile yeniden üretilir:

| Dosya | İçerik |
| --- | --- |
| `utterances.csv` | Temizlenmiş cümle tablosu |
| `pairs.csv` | Öğretmen sırası → öğrenci cümlesi çiftleri, küme (`split`) ve grup (`group`) bilgisiyle |
| `lesson_overlaps.csv` | Ders çiftleri arasındaki içerik örtüşmesi |
