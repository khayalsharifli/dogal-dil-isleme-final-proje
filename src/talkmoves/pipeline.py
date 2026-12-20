"""Uçtan uca iş akışı: her işlev bir aşamadır ve çıktısını diske yazar.

    prepare      ham veri -> temiz cümleler -> öğretmen-öğrenci çiftleri -> bölme
    eda          keşifsel analiz tabloları ve Şekil 1
    transitions  öğretmen hamlesi -> öğrenci hamlesi geçiş analizi ve Şekil 2
    experiment   koşulların eğitimi, doğrulamada seçim, test tahminleri
    evaluate     test ölçütleri, güven aralıkları, hata analizi, Şekil 3-4

Aşamalar yalnızca diskteki çıktılar üzerinden haberleşir; bu sayede her biri
tek başına yeniden çalıştırılabilir.
"""

from __future__ import annotations

import json
import logging

import numpy as np
import pandas as pd

from talkmoves.analysis import eda as eda_tables
from talkmoves.analysis.transitions import analyze_transitions
from talkmoves.conditions import BASELINE_BY_TASK, CONDITIONS, CONTRASTS, by_code
from talkmoves.config import Config
from talkmoves.data import schema as s
from talkmoves.data import store
from talkmoves.data.cleaning import CleaningLog, clean_utterances
from talkmoves.data.groups import assign_groups, find_duplicates, lesson_overlaps
from talkmoves.data.loading import load_raw_utterances
from talkmoves.data.pairs import build_pairs
from talkmoves.data.split import assert_no_leakage, assign_splits, leakage_report, split_summary
from talkmoves.evaluation import bootstrap
from talkmoves.evaluation.errors import error_examples, slice_scores, top_confusions
from talkmoves.evaluation.metrics import confusion, per_class_scores, summary_scores
from talkmoves.labels import STUDENT_MOVES, TEACHER_MOVES, names_tr
from talkmoves.models import fit_condition
from talkmoves.reporting import figures
from talkmoves.reporting.tables import save_table

logger = logging.getLogger(__name__)

_PREDICTIONS = "test_predictions.csv"
_SELECTION = "ek_b_hiperparametre_secimi"
_SUMMARY = "ozet.json"
_FIXED_COMPONENTS = "veri bölmesi, ön işleme, TF-IDF ayarları, lojistik regresyon, C arama ızgarası"


# --------------------------------------------------------------------------- #
# 1) Veri hazırlama
# --------------------------------------------------------------------------- #
def prepare(config: Config) -> None:
    """Ham veriden deney verisini üretir ve bölmeyi sızıntıya karşı doğrular."""
    config.paths.ensure()
    raw = load_raw_utterances(config)

    overlaps = lesson_overlaps(raw, config)
    source_split = raw.drop_duplicates(s.LESSON).set_index(s.LESSON)[s.SOURCE_SPLIT].to_dict()
    duplicates = find_duplicates(overlaps, source_split, config.data.duplicate_threshold)

    log = CleaningLog()
    utterances = clean_utterances(raw, duplicates, config, log)
    pairs = build_pairs(utterances, config, log)

    groups = assign_groups(sorted(pairs[s.LESSON].unique()), overlaps, config.data.group_threshold)
    pairs = assign_splits(pairs, groups, config)
    assert_no_leakage(pairs)

    store.save_processed(utterances, pairs, overlaps, config)

    tables = config.paths.tables_dir
    save_table(log.to_frame(), tables, "tablo3_temizleme_adimlari")
    save_table(split_summary(pairs), tables, "tablo4_veri_bolme")
    save_table(leakage_report(pairs, overlaps), tables, "ek_sizinti_denetimi")

    similar = overlaps[overlaps["overlap"] >= config.data.group_threshold].copy()
    similar["Karar"] = np.where(
        similar["lesson_a"].isin(duplicates) | similar["lesson_b"].isin(duplicates),
        "kopya: biri çıkarıldı",
        "benzer: aynı grupta tutuldu",
    )
    similar = similar.rename(
        columns={
            "lesson_a": "Ders A",
            "lesson_b": "Ders B",
            "shared": "Ortak uzun cümle",
            "overlap": "Örtüşme",
        }
    )
    save_table(similar, tables, "ek_benzer_dersler", decimals=2)
    logger.info(
        "Hazırlandı: %d çift, %d ders (%d kopya ders çıkarıldı).",
        len(pairs),
        pairs[s.LESSON].nunique(),
        len(duplicates),
    )


# --------------------------------------------------------------------------- #
# 2) Keşifsel analiz
# --------------------------------------------------------------------------- #
def eda(config: Config) -> None:
    """Veri setini betimleyen tabloları ve sınıf dağılımı şeklini üretir."""
    utterances, pairs = store.load_utterances(config), store.load_pairs(config)
    tables = config.paths.tables_dir

    save_table(eda_tables.corpus_overview(utterances), tables, "ek_derlem_ozeti", decimals=2)
    teacher = eda_tables.teacher_move_distribution(utterances)
    student = eda_tables.student_move_distribution(pairs)
    save_table(teacher, tables, "ek_ogretmen_hamle_dagilimi")
    save_table(student, tables, "ek_ogrenci_hamle_dagilimi")
    save_table(eda_tables.pair_statistics(pairs), tables, "ek_cift_istatistikleri", decimals=2)

    teacher_counts = teacher.filter(like="(n)").sum(axis=1).to_numpy()
    student_counts = student.filter(like="(n)").sum(axis=1).to_numpy()
    figures.class_distribution(
        names_tr(TEACHER_MOVES),
        teacher_counts / teacher_counts.sum(),
        names_tr(STUDENT_MOVES),
        student_counts / student_counts.sum(),
        config.paths.figures_dir / "sekil1_sinif_dagilimi.png",
    )
    logger.info("Keşifsel analiz tabloları ve Şekil 1 yazıldı.")


# --------------------------------------------------------------------------- #
# 3) Geçiş analizi
# --------------------------------------------------------------------------- #
def transitions(config: Config) -> None:
    """Öğretmen hamlesinden sonra hangi öğrenci hamlesinin geldiğini inceler."""
    result = analyze_transitions(store.load_pairs(config), config)
    tables = config.paths.tables_dir
    save_table(result.counts, tables, "ek_gecis_sayilari", index=True)
    save_table(result.probabilities, tables, "ek_gecis_olasiliklari", index=True)
    save_table(result.lift, tables, "ek_gecis_kaldirac", decimals=2, index=True)

    v = result.cramers_v
    stats = pd.DataFrame(
        [
            ("Doğrudan yanıt çifti sayısı", str(result.n_pairs)),
            ("Ders sayısı (test dışı)", str(result.n_lessons)),
            ("Ki-kare", _tr(result.chi2, 1)),
            ("Serbestlik derecesi", str(result.dof)),
            ("p-değeri", "< 0,001" if result.p_value < 0.001 else _tr(result.p_value, 3)),
            ("Cramér V", _tr(v.estimate, 3)),
            ("Cramér V %95 GA (ders bazında bootstrap)", f"[{_tr(v.low, 3)}; {_tr(v.high, 3)}]"),
        ],
        columns=["Ölçü", "Değer"],
    )
    save_table(stats, tables, "ek_gecis_istatistikleri")
    figures.transition_heatmaps(
        result.probabilities, result.lift, config.paths.figures_dir / "sekil2_gecis_matrisi.png"
    )
    logger.info("Geçiş analizi yazıldı (Cramér V = %.3f).", result.cramers_v.estimate)


# --------------------------------------------------------------------------- #
# 4) Deney
# --------------------------------------------------------------------------- #
def experiment(config: Config) -> None:
    """Bütün koşulları eğitir; test tahminlerini ve seçim sürecini kaydeder."""
    pairs = store.load_pairs(config)
    train = pairs[pairs[s.SPLIT].eq(s.TRAIN)]
    validation = pairs[pairs[s.SPLIT].eq(s.VALIDATION)]
    test = pairs[pairs[s.SPLIT].eq(s.TEST)]

    predictions = test[[s.PAIR_ID, s.LESSON, s.LABEL]].copy()
    selection = []
    for condition in CONDITIONS:
        logger.info("Koşul %s: %s", condition.code, condition.name)
        fitted = fit_condition(condition, train, validation, config)
        # Test kümesi yalnızca burada, seçim tamamlandıktan sonra kullanılır.
        predictions[condition.code] = fitted.model.predict(test)
        selection.append(
            {
                "Koşul": condition.code,
                "Görev": condition.task,
                "Girdi": condition.inputs,
                "Seçilen C": fitted.best_c,
                "Doğrulama macro-F1": max(fitted.validation_scores.values()),
                **{
                    f"C={c:g}": fitted.validation_scores.get(c, float("nan"))
                    for c in config.model.c_grid
                },
                "Özellik sayısı": _feature_count(fitted.model),
            }
        )

    config.paths.results_dir.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(config.paths.results_dir / _PREDICTIONS, index=False)
    save_table(pd.DataFrame(selection), config.paths.tables_dir, _SELECTION)

    conditions_table = pd.DataFrame(
        [
            {
                "Koşul": c.code,
                "Görev": c.task,
                "Ad": c.name,
                "Değişen bileşen (girdi)": c.inputs,
                "Sabit tutulanlar": _FIXED_COMPONENTS,
            }
            for c in CONDITIONS
        ]
    )
    save_table(conditions_table, config.paths.tables_dir, "tablo5_deney_kosullari")
    logger.info("Deney tamamlandı: %d koşul, %d test örneği.", len(CONDITIONS), len(test))


def _tr(value: float, decimals: int) -> str:
    """Sayıyı Türkçe yazıma uygun (ondalık virgüllü) metne çevirir."""
    return f"{value:.{decimals}f}".replace(".", ",")


def _feature_count(model) -> int:
    """Eğitilmiş modelin kullandığı özellik sayısı (temel koşulda 0)."""
    classifier = getattr(model, "named_steps", {}).get("classifier")
    return int(classifier.coef_.shape[1]) if classifier is not None else 0


# --------------------------------------------------------------------------- #
# 5) Değerlendirme
# --------------------------------------------------------------------------- #
def evaluate(config: Config) -> None:
    """Test tahminlerinden bütün sonuç tablolarını ve şekillerini üretir."""
    predictions_path = config.paths.results_dir / _PREDICTIONS
    selection_path = config.paths.tables_dir / f"{_SELECTION}.csv"
    if not predictions_path.exists() or not selection_path.exists():
        raise FileNotFoundError("Önce `python -m talkmoves experiment` komutunu çalıştırın.")

    predictions = pd.read_csv(predictions_path)
    selection = pd.read_csv(selection_path).set_index("Koşul")
    pairs = store.load_pairs(config)
    test = pairs[pairs[s.SPLIT].eq(s.TEST)].set_index(s.PAIR_ID).loc[predictions[s.PAIR_ID]]
    predictions = predictions.set_index(s.PAIR_ID)
    y_true = test[s.LABEL]
    tables = config.paths.tables_dir

    # --- Koşul başına sonuçlar ve güven aralıkları ---------------------------
    lessons = sorted(test[s.LESSON].unique())
    weights = bootstrap.resample_weights(len(lessons), config.bootstrap.n_resamples, config.seed)
    confusions = {
        c.code: bootstrap.lesson_confusions(test[s.LESSON], y_true, predictions[c.code], lessons)
        for c in CONDITIONS
    }
    rows = []
    for condition in CONDITIONS:
        scores = summary_scores(y_true, predictions[condition.code])
        interval = bootstrap.macro_f1_interval(
            confusions[condition.code], weights, config.bootstrap.confidence
        )
        rows.append(
            {
                "Koşul": condition.code,
                "Görev": condition.task,
                "Girdi": condition.inputs,
                "Macro-F1": scores["macro_f1"],
                "%95 GA alt": interval.low,
                "%95 GA üst": interval.high,
                "Accuracy": scores["accuracy"],
                "Ağırlıklı F1": scores["weighted_f1"],
            }
        )
    results = pd.DataFrame(rows)
    save_table(results, tables, "tablo6_test_sonuclari")

    # --- Eşleştirilmiş karşılaştırmalar --------------------------------------
    contrast_rows = []
    for tested, reference in CONTRASTS:
        interval, p_value = bootstrap.paired_difference(
            confusions[tested], confusions[reference], weights, config.bootstrap.confidence
        )
        contrast_rows.append(
            {
                "Karşılaştırma": f"{tested} − {reference}",
                "Yalıtılan bileşen": _isolated_component(tested, reference),
                "Macro-F1 farkı": interval.estimate,
                "%95 GA alt": interval.low,
                "%95 GA üst": interval.high,
                "p (bootstrap)": p_value,
            }
        )
    contrasts = pd.DataFrame(contrast_rows)
    save_table(contrasts, tables, "ek_c_karsilastirmalar", decimals=4)

    # --- Sınıf bazında sonuçlar ----------------------------------------------
    per_class = pd.concat(
        [per_class_scores(y_true, predictions[c.code]).assign(Koşul=c.code) for c in CONDITIONS],
        ignore_index=True,
    )
    per_class = per_class[["Koşul", "Sınıf", "Precision", "Recall", "F1", "Destek"]]
    save_table(per_class, tables, "ek_c_sinif_bazinda_sonuclar")
    f1_wide = per_class.pivot(index="Sınıf", columns="Koşul", values="F1").loc[
        names_tr(STUDENT_MOVES)
    ]
    save_table(f1_wide, tables, "ek_c_sinif_bazinda_f1", index=True)

    # --- Hata analizi: Görev B'nin doğrulamada en iyi koşulu ------------------
    task_b = selection[selection["Görev"].eq("B")]
    focus = str(task_b["Doğrulama macro-F1"].idxmax())
    baseline = BASELINE_BY_TASK["B"]
    task_a = selection[selection["Görev"].eq("A")]
    best_a = str(task_a["Doğrulama macro-F1"].idxmax())

    save_table(
        top_confusions(test, predictions[focus], config.errors.top_confusions),
        tables,
        "ek_d_en_sik_karisikliklar",
    )
    save_table(error_examples(test, predictions[focus], config), tables, "tablo7_hata_ornekleri")
    slice_codes = list(dict.fromkeys([best_a, baseline, focus]))
    save_table(
        slice_scores(test, {code: predictions[code] for code in slice_codes}),
        tables,
        "ek_c_ornek_turune_gore_sonuclar",
    )

    for code in dict.fromkeys([baseline, focus]):
        matrix = pd.DataFrame(
            confusion(y_true, predictions[code]),
            index=names_tr(STUDENT_MOVES),
            columns=names_tr(STUDENT_MOVES),
        )
        matrix.index.name = "Gerçek \\ Tahmin"
        save_table(matrix, tables, f"ek_c_karisiklik_matrisi_{code}", index=True)

    # --- Şekiller -------------------------------------------------------------
    plot_data = results.rename(
        columns={"Macro-F1": "macro_f1", "%95 GA alt": "low", "%95 GA üst": "high"}
    )
    figures.condition_comparison(
        plot_data,
        set(BASELINE_BY_TASK.values()),
        config.paths.figures_dir / "sekil3_kosul_karsilastirma.png",
    )
    figures.confusion_matrices(
        {
            f"{code}: {by_code(code).inputs}": confusion(y_true, predictions[code])
            for code in dict.fromkeys([baseline, focus])
        },
        names_tr(STUDENT_MOVES),
        config.paths.figures_dir / "sekil4_karisiklik_matrisi.png",
    )

    summary = {
        "test_ornek_sayisi": int(len(test)),
        "test_ders_sayisi": len(lessons),
        "bootstrap_tekrar": config.bootstrap.n_resamples,
        "hata_analizi_kosulu": focus,
        "gorev_a_en_iyi_kosul": best_a,
        "sonuclar": results.set_index("Koşul").round(4).to_dict(orient="index"),
        "karsilastirmalar": contrasts.set_index("Karşılaştırma").round(4).to_dict(orient="index"),
    }
    (config.paths.results_dir / _SUMMARY).write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    logger.info("Değerlendirme yazıldı. Hata analizi koşulu: %s", focus)


def _isolated_component(tested: str, reference: str) -> str:
    """İki koşul arasında değişen tek bileşeni adlandırır."""
    a, b = by_code(tested), by_code(reference)
    changed = [
        label
        for label, x, y in (
            ("öğrenci metni", a.student_text, b.student_text),
            ("öğretmen metni", a.teacher_text, b.teacher_text),
            ("öğretmen hamlesi", a.teacher_move, b.teacher_move),
        )
        if x != y
    ]
    return " + ".join(changed)


def run_all(config: Config) -> None:
    """Bütün aşamaları sırayla çalıştırır."""
    for stage in (prepare, eda, transitions, experiment, evaluate):
        logger.info("=== Aşama: %s ===", stage.__name__)
        stage(config)
