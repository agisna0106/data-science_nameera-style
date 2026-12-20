
from pathlib import Path

from src.database.connection import SessionLocal
from src.database.models import ImportBatch
from src.analysis.eda import get_transaction_data
from src.machine_learning.feature_engineering import generate_features
from src.machine_learning.training import (
    evaluate_models,
    summarize_results,
)


OUTPUT_DIR = Path("artifacts/results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

db = SessionLocal()

try:
    batch = (
        db.query(ImportBatch)
        .order_by(ImportBatch.imported_at.desc())
        .first()
    )

    if batch is None:
        raise ValueError("Import batch tidak ditemukan.")

    df = get_transaction_data(db, batch_id=batch.id)
    features = generate_features(df)

    experiments = {
        "median_8": "priority_median",
        "top_19": "priority_top19",
    }

    for rule_name, label_column in experiments.items():

        print("\n" + "=" * 55)
        print("EXPERIMENT:", rule_name)
        print("=" * 55)

        results = evaluate_models(
            features=features,
            label_column=label_column,
            repeat_count=20,
        )

        summary = summarize_results(results)

        results.to_csv(
            OUTPUT_DIR / f"{rule_name}_fold_results.csv",
            index=False,
        )

        summary.to_csv(
            OUTPUT_DIR / f"{rule_name}_summary.csv",
            index=False,
        )

        print("\n=== SUMMARY RESULTS ===")
        print(summary.round(4).to_string(index=False))

        print("\nFile hasil disimpan.")

finally:
    db.close()
