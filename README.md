# Öğretmen Ne Derse Öğrenci Nasıl Yanıt Verir?

**TalkMoves sınıf diyaloglarında öğretmen konuşma hamlesinin öğrenci konuşma hamlesiyle ilişkisi**

Doğal Dil İşleme dersi doktora final projesi · İstanbul Beykent Üniversitesi, Bilgisayar Mühendisliği (TR) Doktora Programı  
Hazırlayan: Khayal Sharifli  
Dersin sorumlusu: Dr. Öğr. Üyesi Ebru İnan Barutcu

---

## Tek paragrafta proje

Matematik derslerinde öğretmenin her cümlesi bir **konuşma hamlesi** taşır: bir yanıt ister
("4 times 50?"), gerekçe ister ("Why?"), öğrencileri birbirine bağlar ("Do you agree with her?").
Bu proje şunu ölçer: **öğretmenin hamlesini bilmek, öğrencinin bir sonraki cümlesinin ne tür
bir hamle olduğunu bilmeye ne kadar yardım eder?** Yalnızca dersin sorumlusunun paylaştığı
TalkMoves veri seti kullanılır; dış veri ya da önceden eğitilmiş model yoktur.

**Ana bulgu.** Öğrencinin cümlesi hiç görülmeden, yalnızca öğretmenin hamlesinden (14 ikili
özellik) öğrencinin hamlesi macro-F1 **0,366** ile tahmin edilir (en sık sınıf temeli: 0,125).
Öğrencinin cümlesi biliniyorken öğretmen bağlamını eklemek macro-F1'i **0,529'dan 0,579'a**
çıkarır; hamle etiketinin tek başına katkısı küçük ama tutarlıdır (+0,023; %95 GA [0,013; 0,033]).

## Büyük resim: veri nereden gelir, nereye gider

```mermaid
flowchart LR
    RAW[("data/raw/TalkMoves-main<br/>566 ders · 234 002 cümle")]

    subgraph P1["1 · prepare"]
        direction TB
        C1["Temizleme<br/>12 kopya ders çıkarılır"] --> C2["Çift kurma<br/>öğretmen sırası → öğrenci cümlesi"]
        C2 --> C3["Grup bazında bölme<br/>+ sızıntı denetimi"]
    end

    PAIRS[("data/processed/pairs.csv<br/>58 423 çift")]

    subgraph P2["2 · eda"]
        E1["Dağılımlar"]
    end
    subgraph P3["3 · transitions"]
        T1["Öğretmen hamlesi →<br/>öğrenci hamlesi geçişleri"]
    end
    subgraph P4["4 · experiment"]
        X1["8 koşul eğitilir<br/>C doğrulamada seçilir"]
    end
    subgraph P5["5 · evaluate"]
        V1["Macro-F1 · ders bazında bootstrap<br/>hata analizi"]
    end

    PRED[("results/test_predictions.csv")]
    OUT[("results/tables · results/figures")]
    PAPER[["makale/ · 20 sayfalık makale"]]

    RAW --> P1 --> PAIRS
    PAIRS --> P2 --> OUT
    PAIRS --> P3 --> OUT
    PAIRS --> P4 --> PRED --> P5 --> OUT
    OUT --> PAPER
```

Her kutu bir komuttur (`python -m talkmoves <aşama>`). Aşamalar yalnızca diskteki dosyalar
üzerinden haberleşir; bu yüzden biri değişince öncekileri yeniden çalıştırmak gerekmez.

## Analiz birimi: bir "çift" nedir?

```mermaid
flowchart LR
    subgraph T["Öğretmen sırası (art arda öğretmen cümleleri)"]
        direction TB
        T1["You called this one"]
        T2["What are you calling these<br/><i>son hamle: doğruluk için zorlama</i>"]
        T1 --> T2
    end
    S["Öğrenci cümlesi<br/><b>One sixth</b>"]
    Y(["HEDEF<br/>iddia öne sürme"])
    T -- "öğretmen metni<br/>+ hamle etiketleri" --> S
    S --> Y
```

Model her öğrenci cümlesi için beş sınıftan birini seçer: *hamle yok*, *başka bir öğrenciyle
ilişkilendirme*, *daha fazla bilgi isteme*, *iddia öne sürme*, *kanıt / gerekçe sunma*.

## Deney tasarımı

Hedef hep aynıdır; koşullar arasında yalnızca modele verilen bilgi değişir.

| Koşul | Görev | Öğrenci metni | Öğretmen metni | Öğretmen hamlesi |
| --- | --- | :---: | :---: | :---: |
| **A0** | A · yanıt tahmini (öğrenci cümlesi gizli) | | | |
| A1 | A | | | ✔ |
| A2 | A | | ✔ | |
| A3 | A | | ✔ | ✔ |
| **B0** | B · öğrenci cümlesini sınıflandırma | ✔ | | |
| B1 | B | ✔ | | ✔ |
| B2 | B | ✔ | ✔ | |
| B3 | B | ✔ | ✔ | ✔ |

Kalın yazılanlar temel (baseline) koşullardır. Model her koşulda aynıdır: kelime 1–2-gram
TF-IDF + çok sınıflı lojistik regresyon. Ayrıntı: [`docs/02_arastirma_tasarimi.md`](docs/02_arastirma_tasarimi.md).

## Sonuçlar

### Öğretmenin hamlesi öğrencinin yanıtını biçimlendiriyor

![Öğretmen hamlesinden sonra öğrenci hamlesi](results/figures/sekil2_gecis_matrisi.png)

Öğretmen **akıl yürütme istediğinde** öğrencinin gerekçe sunma olasılığı beklenenin 6,3 katı;
**öğrencileri birbirine yönlendirdiğinde** ilişkilendirme olasılığı beklenenin 18,2 katıdır
(Cramér V = 0,382).

### Bu ilişki tahmine dönüşüyor

![Koşulların test macro-F1 değerleri](results/figures/sekil3_kosul_karsilastirma.png)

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

Test kümesi: 63 ders, 7 137 öğrenci cümlesi, eğitimde hiç bulunmayan 6 öğretmen.
Güven aralıkları ders bazında bootstrap (2 000 tekrar) ile hesaplanmıştır.

### Katkı nerede ortaya çıkıyor?

![Karışıklık matrisleri](results/figures/sekil4_karisiklik_matrisi.png)

Öğretmen bağlamının katkısı neredeyse tamamen öğrencinin **doğrudan yanıtlarında** görülür
(macro-F1 +0,101); öğrenci sırasının sonraki cümlelerinde katkı +0,008'dir.
Bütün sonuçlar ve yorumları: [`docs/06_sonuclar.md`](docs/06_sonuclar.md).

## Kurulum ve çalıştırma sırası

Python 3.10 veya üzeri gerekir. Veri seti depoyla birlikte gelir; ayrıca indirme gerekmez.

```bash
git clone https://github.com/khayalsharifli/dogal-dil-isleme-final-proje.git
cd dogal-dil-isleme-final-proje

python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"                               # ya da: pip install -r requirements.txt
```

Bütün iş akışı tek komutla (yaklaşık 6,5 dakika, GPU gerekmez):

```bash
python -m talkmoves all
```

Aşamalar tek tek de çalıştırılabilir; sıra şöyledir:

| # | Komut | Ne yapar | Süre | Yazdıkları |
| ---: | --- | --- | ---: | --- |
| 1 | `python -m talkmoves prepare` | Veriyi okur, temizler, çiftleri kurar, böler, sızıntıyı denetler | 15 sn | `data/processed/`, `tablo3`, `tablo4`, `ek_sizinti_denetimi`, `ek_benzer_dersler` |
| 2 | `python -m talkmoves eda` | Keşifsel analiz | 2 sn | `ek_derlem_ozeti`, `ek_*_hamle_dagilimi`, `ek_cift_istatistikleri`, Şekil 1 |
| 3 | `python -m talkmoves transitions` | Geçiş analizi | 2 sn | `ek_gecis_*`, Şekil 2 |
| 4 | `python -m talkmoves experiment` | 8 koşulu eğitir, C seçer, test tahminlerini kaydeder | 5 dk 45 sn | `test_predictions.csv`, `tablo5`, `ek_b_hiperparametre_secimi` |
| 5 | `python -m talkmoves evaluate` | Ölçütler, güven aralıkları, hata analizi | 3 sn | `tablo6`, `tablo7`, `ek_c_*`, `ek_d_*`, Şekil 3–4, `ozet.json` |

`pip install -e .` yapılmadıysa komutların başına `PYTHONPATH=src` eklenir.
Testler ve kod denetimi: `pytest` ve `ruff check src tests`.

## Depo yapısı

```text
.
├── README.md                     bu dosya
├── pyproject.toml                paket tanımı, bağımlılıklar, araç ayarları
├── requirements.txt              bağımlılıkların düz listesi
├── configs/
│   └── default.yaml              deneyin bütün ayarları (tohum, eşikler, C ızgarası ...)
├── data/
│   ├── README.md                 verinin kaynağı, lisansı, dosya açıklamaları
│   └── raw/TalkMoves-main/       paylaşılan veri seti (değiştirilmemiş)
├── src/talkmoves/                Python paketi
│   ├── cli.py · pipeline.py      komut satırı ve aşamalar
│   ├── config.py · labels.py     ayarlar ve etiket tanımları
│   ├── conditions.py             8 deney koşulu ve sınanan karşılaştırmalar
│   ├── features.py · models.py   TF-IDF + hamle özellikleri; eğitim ve C seçimi
│   ├── data/                     yükleme · temizleme · gruplar · çiftler · bölme
│   ├── evaluation/               ölçütler · ders bazında bootstrap · hata analizi
│   ├── analysis/                 keşifsel analiz · geçiş analizi
│   └── reporting/                tablo ve şekil üretimi
├── tests/                        22 birim testi (gerçek veri gerektirmez)
├── results/
│   ├── tables/                   bütün tablolar (.csv ve .md)
│   ├── figures/                  Şekil 1–4 (.png)
│   ├── test_predictions.csv      her test örneği için 8 koşulun tahmini
│   └── ozet.json                 sonuçların makinece okunur özeti
├── docs/                         ayrıntılı belgeler (aşağıda)
└── makale/                       şablona göre hazırlanan makale
```

Kod mimarisi (katmanlar ve bağımlılık yönleri) şema hâlinde:
[`docs/04_mimari.md`](docs/04_mimari.md).

## Dersin gereksinimleri nasıl karşılandı?

| Gereksinim | Karşılığı |
| --- | --- |
| Yalnızca paylaşılan veri seti kullanılacak | Dış veri, hazır kelime gömmesi ya da önceden eğitilmiş model yok; temsiller eğitim kümesinden öğrenilir |
| Aynı dersin cümleleri eğitim ve test kümelerine dağıtılmayacak | Bölme ders **grubu** bazında; test = veri setinin resmî 63 dersi; kod her çalıştırmada sızıntıyı denetler (ortak ders: 0, ortak grup: 0) |
| Ölçülebilir soru, yönlü hipotez | Üç hipotez, her biri bir macro-F1 farkı ve güven aralığıyla sınanır |
| Dönüşümler yalnızca eğitim verisinde | TF-IDF `Pipeline` içinde; C doğrulama kümesinde seçilir; test yalnızca sonda |
| Sınıf bazında sonuç ve hata analizi | `results/tables/ek_c_*`, `tablo7_hata_ornekleri` |
| Çalıştırılabilir kod | `python -m talkmoves all` |

Şablonun her bölümünün hangi dosyadan beslendiği:
[`docs/01_ogretmen_gereksinimleri.md`](docs/01_ogretmen_gereksinimleri.md).

## Belgeler

| Belge | İçerik |
| --- | --- |
| [`docs/01_ogretmen_gereksinimleri.md`](docs/01_ogretmen_gereksinimleri.md) | Gereksinim → karşılandığı yer eşlemesi, teslim kontrol listesi |
| [`docs/02_arastirma_tasarimi.md`](docs/02_arastirma_tasarimi.md) | Soru, hipotezler, analiz birimi, ön işleme, koşullar, değerlendirme |
| [`docs/03_veri_seti.md`](docs/03_veri_seti.md) | Veri setinin özellikleri, etiketler, temizleme, veri kalitesi bulguları |
| [`docs/04_mimari.md`](docs/04_mimari.md) | Katmanlar, modüller, tasarım kararları, testler |
| [`docs/05_kutuphaneler_ve_kaynaklar.md`](docs/05_kutuphaneler_ve_kaynaklar.md) | Kütüphaneler ve sürümleri, hazır alınan ve yazılan bileşenler, kaynakça |
| [`docs/06_sonuclar.md`](docs/06_sonuclar.md) | Bütün sonuçlar ve yorumları |

## Kütüphaneler

pandas · NumPy · scikit-learn · SciPy · Matplotlib · openpyxl · PyYAML (çalışma zamanı);
pytest · Ruff (geliştirme). Sürümler ve her birinin ne için kullanıldığı:
[`docs/05_kutuphaneler_ve_kaynaklar.md`](docs/05_kutuphaneler_ve_kaynaklar.md).

## Verinin kaynağı ve lisansı

Suresh, A., Jacobs, J., Harty, C., Perkoff, M., Martin, J. H., & Sumner, T. (2022).
*The TalkMoves Dataset: K-12 Mathematics Lesson Transcripts Annotated for Teacher and
Student Discursive Moves.* LREC 2022, 4654–4662. <https://aclanthology.org/2022.lrec-1.497/>

Veri seti CC BY-NC-SA 4.0 lisansıyla dağıtılır (`data/raw/TalkMoves-main/LICENSE`);
bu depoda değiştirilmeden, yalnızca eğitim amacıyla yer alır.
