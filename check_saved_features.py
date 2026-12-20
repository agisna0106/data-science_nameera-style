
from src.database.connection import SessionLocal
from src.database.models import (
    AnalysisRun,
    SKUFeature,
    SKULabel,
)

db = SessionLocal()

try:
    print("=== ANALYSIS RUNS ===")

    runs = (
        db.query(AnalysisRun)
        .order_by(
            AnalysisRun.cutoff,
            AnalysisRun.label_rule
        )
        .all()
    )

    for run in runs:
        feature_count = (
            db.query(SKUFeature)
            .filter(SKUFeature.analysis_id == run.id)
            .count()
        )

        label_count = (
            db.query(SKULabel)
            .filter(SKULabel.analysis_id == run.id)
            .count()
        )

        print(
            f"ID={run.id} | "
            f"Cutoff={run.cutoff} | "
            f"Rule={run.label_rule} | "
            f"Features={feature_count} | "
            f"Labels={label_count}"
        )

    print("\n=== TOTAL ===")
    print("Analysis Runs:", db.query(AnalysisRun).count())
    print("SKU Features:", db.query(SKUFeature).count())
    print("SKU Labels:", db.query(SKULabel).count())

finally:
    db.close()
