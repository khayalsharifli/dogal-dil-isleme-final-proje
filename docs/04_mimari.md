# 4. Yazılım Mimarisi

## 1. Katmanlar

Bağımlılıklar tek yönlüdür: üst katman alt katmanı kullanır, tersi olmaz.

```mermaid
flowchart TB
    CLI["cli.py<br/>komut satırı"] --> PIPE["pipeline.py<br/>aşamaların orkestrasyonu"]

    PIPE --> DATA
    PIPE --> MODEL
    PIPE --> EVAL
    PIPE --> ANALYSIS
    PIPE --> REPORT

    subgraph DATA["data/ — veri katmanı"]
        direction LR
        loading["loading<br/>Excel okuma"] --> cleaning["cleaning<br/>temizleme + kayıt"]
        cleaning --> pairs["pairs<br/>öğretmen→öğrenci çiftleri"]
        groups["groups<br/>kopya ve benzer dersler"] --> split["split<br/>bölme + sızıntı denetimi"]
        pairs --> split
        split --> store["store<br/>CSV oku/yaz"]
    end

    subgraph MODEL["model katmanı"]
        direction LR
        conditions["conditions<br/>8 deney koşulu"] --> features["features<br/>TF-IDF + hamle özellikleri"]
        features --> models["models<br/>eğitim + C seçimi"]
    end

    subgraph EVAL["evaluation/ — değerlendirme"]
        direction LR
        metrics["metrics<br/>macro-F1, karışıklık"] --> bootstrap["bootstrap<br/>ders bazında GA"]
        metrics --> errors["errors<br/>hata analizi"]
    end

    subgraph ANALYSIS["analysis/ — betimsel analiz"]
        direction LR
        eda["eda<br/>dağılımlar"]
        transitions["transitions<br/>geçiş matrisi, Cramér V"]
    end

    subgraph REPORT["reporting/ — çıktı"]
        direction LR
        tables["tables<br/>CSV + Markdown"]
        figures["figures<br/>PNG"]
        style["style<br/>ortak görsel dil"] --> figures
    end

    BASE["config.py · labels.py · data/schema.py<br/>ayarlar, etiketler, sütun adları"]
    DATA --> BASE
    MODEL --> BASE
    EVAL --> BASE
    ANALYSIS --> BASE
```

## 2. Modüller ve sorumlulukları

| Modül | Tek sorumluluğu | Girdi → çıktı |
| --- | --- | --- |
| `config.py` | YAML ayarlarını tip güvenli nesnelere çevirmek ve doğrulamak | `configs/default.yaml` → `Config` |
| `labels.py` | Hamle kimlikleri ve adlarının tek kaynağı olmak | – |
| `data/schema.py` | Sütun adlarının tek kaynağı olmak | – |
| `data/loading.py` | Resmî Excel dosyalarını ortak şemaya çevirmek | `.xlsx` → cümle tablosu |
| `data/groups.py` | Dersler arası içerik örtüşmesini ölçmek; kopya ve grupları belirlemek | cümle tablosu → örtüşmeler, kopyalar, gruplar |
| `data/cleaning.py` | Temizleme kurallarını uygulamak ve her adımı kaydetmek | ham tablo → temiz tablo + `CleaningLog` |
| `data/pairs.py` | Analiz birimini (öğretmen sırası → öğrenci cümlesi) kurmak | temiz tablo → çift tablosu |
| `data/split.py` | Grup bazında bölmek ve sızıntıyı denetlemek | çiftler + gruplar → `split` sütunu |
| `data/store.py` | Ara tabloları güvenli biçimde yazmak/okumak | DataFrame ↔ CSV |
| `conditions.py` | Deney koşullarını ve sınanan karşılaştırmaları tanımlamak | – |
| `features.py` | Koşula göre özellik dönüştürücüsünü kurmak | `Condition` → `ColumnTransformer` |
| `models.py` | Modeli kurmak, doğrulama kümesinde C seçmek | eğitim + doğrulama → `FittedCondition` |
| `evaluation/metrics.py` | Ölçütleri hesaplamak | etiket + tahmin → skorlar |
| `evaluation/bootstrap.py` | Ders bazında güven aralığı ve eşleştirilmiş fark | ders başına karışıklık matrisleri → aralık, p |
| `evaluation/errors.py` | Sık karışıklıklar, örnek hatalar, örnek türüne göre skorlar | test + tahminler → tablolar |
| `analysis/eda.py` | Veri setini betimleyen tablolar | cümleler, çiftler → tablolar |
| `analysis/transitions.py` | Öğretmen hamlesi → öğrenci hamlesi geçiş analizi | çiftler → `TransitionResult` |
| `reporting/tables.py` | Tabloları CSV ve Markdown olarak yazmak | DataFrame → dosya |
| `reporting/figures.py`, `style.py` | Şekilleri ortak görsel dille çizmek | veriler → PNG |
| `pipeline.py` | Aşamaları sıraya koymak; modüller arasında veri taşımak | `Config` → diskteki çıktılar |
| `cli.py` | Komut satırı arayüzü | argümanlar → aşama çağrısı |

## 3. Tasarım kararları

| Karar | Neden |
| --- | --- |
| **Aşamalar yalnızca disk üzerinden haberleşir** | Her aşama tek başına yeniden çalıştırılabilir; örneğin şekil biçimi değişince 6 dakikalık eğitim tekrarlanmaz (`evaluate` < 3 sn) |
| **Bütün ayarlar `configs/default.yaml` içinde** | Kodda gömülü sayı yoktur; bir deneyin tam tanımı tek dosyadır |
| **Koşullar veri olarak tanımlanır** (`Condition` nesneleri) | Yeni koşul eklemek = listeye bir satır eklemek; eğitim ve değerlendirme kodu değişmez |
| **Dönüşümler `Pipeline` içinde** | TF-IDF'in test verisinden öğrenmesi yapısal olarak imkânsızdır |
| **Sızıntı denetimi bir `assert`** | Bölme her çalıştırmada doğrulanır; ihlalde iş akışı durur |
| **Bootstrap, ders başına karışıklık matrisleri üzerinden** | 2 000 tekrar × 8 koşul, tahminleri yeniden puanlamadan tek matris çarpımıyla hesaplanır |
| **Sütun adları ve etiketler tek yerde** (`schema.py`, `labels.py`) | Yazım hatası kaynaklı sessiz hatalar önlenir |
| **Tablolar hem CSV hem Markdown** | CSV yeniden işlenebilir; Markdown GitHub'da doğrudan okunur |

## 4. Yeniden üretilebilirlik

* Rastgelelik içeren üç yer aynı tohumu (`seed: 42`) kullanır: doğrulama bölmesi, bootstrap
  yeniden örneklemesi ve hata örneklerinin seçimi.
* Lojistik regresyon (L-BFGS) belirlenimcidir; aynı veri ve ayarla aynı sonucu verir.
* `results/` klasöründeki bütün tablolar ve şekiller `python -m talkmoves all` ile baştan üretilir.

## 5. Testler

`tests/` klasöründeki 22 birim testi gerçek veriye ihtiyaç duymaz (küçük yapay derlemler kullanır):

| Dosya | Sınadığı davranış |
| --- | --- |
| `test_pairs.py` | Çiftlerin kurulması: bağlam, hamle özellikleri, ders sınırı, sıra içi konum |
| `test_groups_and_split.py` | Seri anahtarı, kopya tespiti, gruplama, bölmenin sızıntısız ve belirlenimci olması |
| `test_evaluation.py` | Macro-F1'in scikit-learn ile aynı olması, bootstrap ağırlıkları, eşleştirilmiş fark, Cramér V |
| `test_cleaning_and_models.py` | Temizleme kuralları, koşulların tutarlılığı, özellik blokları, model seçimi |
