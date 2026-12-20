# 5. Kütüphaneler ve Kaynaklar

## 1. Kullanılan kütüphaneler

Sürümler, depodaki sonuçların üretildiği ortamın sürümleridir. `requirements.txt` alt sınırları verir.

| Kütüphane | Sürüm | Bu projede ne için kullanıldı | Kullanıldığı modül |
| --- | --- | --- | --- |
| Python | 3.13.18 | Çalışma ortamı (en az 3.10) | – |
| pandas | 3.0.5 | Tablo işlemleri, Excel/CSV okuma-yazma, gruplama | `data/`, `analysis/`, `pipeline.py` |
| openpyxl | 3.1.5 | pandas'ın `.xlsx` okuma motoru | `data/loading.py` (dolaylı) |
| NumPy | 2.5.3 | Vektörel hesap: karışıklık matrisleri, bootstrap | `evaluation/`, `analysis/transitions.py` |
| scikit-learn | 1.9.1 | `TfidfVectorizer`, `ColumnTransformer`, `Pipeline`, `LogisticRegression`, `DummyClassifier`, `GroupShuffleSplit`, ölçütler | `features.py`, `models.py`, `data/split.py`, `evaluation/metrics.py` |
| SciPy | 1.18.1 | Ki-kare bağımsızlık testi (`chi2_contingency`) | `analysis/transitions.py` |
| Matplotlib | 3.11.2 | Şekiller | `reporting/` |
| PyYAML | 6.0.3 | Ayar dosyasının okunması | `config.py` |
| pytest | 9.1.1 | Birim testleri | `tests/` |
| Ruff | 0.16.9 | Kod biçimi ve statik denetim | – |

**Kullanılmayanlar (bilinçli):** önceden eğitilmiş dil modelleri (BERT vb.), hazır kelime
gömmeleri, durak kelime listeleri, kök bulucular ve veri seti dışındaki her türlü metin.
Çalışma yalnızca paylaşılan veri setine dayanır.

**Donanım:** 2 çekirdekli işlemci, GPU yok. Uçtan uca çalışma süresi yaklaşık 6,5 dakika
(veri hazırlama 15 sn, eğitim 5 dk 45 sn, değerlendirme < 3 sn).

## 2. Kütüphanelerden alınan (yeniden yazılmayan) bileşenler

| Bileşen | Kaynağı | Neden hazır kullanıldı |
| --- | --- | --- |
| TF-IDF ağırlıklandırma | `sklearn.feature_extraction.text.TfidfVectorizer` | Standart, sınanmış uygulama |
| Çok sınıflı lojistik regresyon (L-BFGS, L2) | `sklearn.linear_model.LogisticRegression` | Standart, belirlenimci |
| Grup bazında bölme | `sklearn.model_selection.GroupShuffleSplit` | Bir grubun iki kümeye düşmemesini garanti eder |
| Sınıf bazında precision/recall/F1 | `sklearn.metrics.precision_recall_fscore_support` | Standart tanım |
| Ki-kare testi | `scipy.stats.chi2_contingency` | Standart tanım |

## 3. Bu projede yazılan bileşenler

| Bileşen | Modül | Not |
| --- | --- | --- |
| Dersler arası içerik örtüşmesi, kopya tespiti, gruplama (union-find) | `data/groups.py` | Veri setine özgü |
| Öğretmen sırası → öğrenci cümlesi çiftleri | `data/pairs.py` | Analiz biriminin tanımı |
| Ders bazında kümeli bootstrap (karışıklık matrisleri üzerinden) | `evaluation/bootstrap.py` | Macro-F1 için güven aralığı ve eşleştirilmiş fark |
| Karışıklık matrisinden vektörel F1 | `evaluation/metrics.py` | scikit-learn sonucuyla testte karşılaştırılır |
| Geçiş analizi, vektörel Cramér V | `analysis/transitions.py` | – |
| Markdown tablo yazıcısı | `reporting/tables.py` | Ek bağımlılık (tabulate) gerektirmemek için |

## 4. İncelenen kaynaklar

**Veri setinin kendi belgeleri (arşivin içinde)**

| Kaynak | Ne için bakıldı |
| --- | --- |
| `README.md` | Veri setinin tanımı, yayın listesi, lisans |
| `Coding Manual.pdf` | Hamlelerin tanımları |
| `data/Datasheet for Public Release.xlsx` | Derslerin üst verisi (sınıf düzeyi, tarih, tam/kısmi ders) |
| `data/Subset 1`, `data/Subset 2` ham transkriptleri | Etiket eşlemesinin ve boş metinlerin doğrulanması |
| `code/load_and_clean_data.ipynb` | Yazarların hazır dosyaları nasıl ürettiğini anlamak için okundu; kodu **kullanılmadı** |

**Yayınlar**

1. Suresh, A., Jacobs, J., Harty, C., Perkoff, M., Martin, J. H., & Sumner, T. (2022).
   The TalkMoves Dataset: K-12 Mathematics Lesson Transcripts Annotated for Teacher and
   Student Discursive Moves. *Proceedings of the Thirteenth Language Resources and
   Evaluation Conference (LREC 2022)*, 4654–4662. <https://aclanthology.org/2022.lrec-1.497/>
2. Suresh, A., Jacobs, J., Clevenger, C., Lai, V., Tan, C., Ward, W., Martin, J., & Sumner, T. (2021).
   Using AI to Promote Equitable Classroom Discussions: The TalkMoves Application.
   *Artificial Intelligence in Education (AIED 2021)*.
3. Suresh, A., Jacobs, J., Lai, V., Tan, C., Ward, W., Martin, J., & Sumner, T. (2021).
   Using Transformers to Provide Teachers with Personalized Feedback on their Classroom
   Discourse: The TalkMoves Application. *AAAI 2021 Spring Symposium on Artificial
   Intelligence for K-12 Education*.
4. Suresh, A., Sumner, T., Jacobs, J., Foland, B., & Ward, W. (2019). Automating Analysis
   and Feedback to Improve Mathematics Teachers' Classroom Discourse. *Proceedings of the
   AAAI Conference on Artificial Intelligence, 33*, 9721–9728.
5. Pedregosa, F., ve ark. (2011). Scikit-learn: Machine Learning in Python. *Journal of
   Machine Learning Research, 12*, 2825–2830.
6. Harris, C. R., ve ark. (2020). Array programming with NumPy. *Nature, 585*, 357–362.
7. Virtanen, P., ve ark. (2020). SciPy 1.0: Fundamental algorithms for scientific computing
   in Python. *Nature Methods, 17*, 261–272.
8. Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science &
   Engineering, 9*(3), 90–95.
9. McKinney, W. (2010). Data Structures for Statistical Computing in Python. *Proceedings
   of the 9th Python in Science Conference*, 56–61.
10. Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall.

2–4 numaralı yayınların künyeleri veri setinin `README.md` dosyasındaki listeden alınmıştır.
