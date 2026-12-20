
from src.database.models import (
    AnalysisRun,
    ModelMetric,
)


def save_model_metrics(db, batch_id, label_rule, summary):
    """
    Simpan rata-rata metrik setiap model ke model_metrics.
    Satu baris untuk satu model pada setiap cutoff.
    """

    saved_count = 0

    try:
        for cutoff in [130, 174, 217, 260]:

            analysis = (
                db.query(AnalysisRun)
                .filter(
                    AnalysisRun.batch_id == batch_id,
                    AnalysisRun.cutoff == cutoff,
                    AnalysisRun.label_rule == label_rule,
                )
                .first()
            )

            if analysis is None:
                raise ValueError(
                    f"AnalysisRun tidak ditemukan: "
                    f"cutoff={cutoff}, rule={label_rule}"
                )

            # Hapus hasil sebelumnya agar tidak duplikat
            db.query(ModelMetric).filter(
                ModelMetric.analysis_id == analysis.id
            ).delete(synchronize_session=False)

            cutoff_summary = summary[
                summary["cutoff"] == cutoff
            ]

            for _, row in cutoff_summary.iterrows():

                metric = ModelMetric(
                    analysis_id=analysis.id,
                    model_name=row["model_name"],
                    accuracy=float(row["accuracy_mean"]),
                    precision=float(row["precision_mean"]),
                    recall=float(row["recall_mean"]),
                    f1_score=float(row["f1_score_mean"]),
                )

                db.add(metric)
                saved_count += 1

        db.commit()

        return saved_count

    except Exception:
        db.rollback()
        raise
