
from pathlib import Path

from src.database.connection import SessionLocal
from src.database.models import ImportBatch
from src.analysis.eda import get_transaction_data
from src.machine_learning.feature_engineering import generate_features
from src.machine_learning.interpretation import (
    generate_oof_predictions,
    create_confusion_summary,
    get_random_forest_importance,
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

    df = get_transaction_data(
        db,
        batch_id=batch.id,
    )

    features = generate_features(df)

    experiments = {
        "median_8": "priority_median",
        "top_19": "priority_top19",
    }

    for rule_name, label_column in experiments.items():

        print(f"\n=== {rule_name} ===")

        predictions = generate_oof_predictions(
            features,
            label_column,
            repeat_count=20,
        )

        confusion = create_confusion_summary(
            predictions
        )

        predictions.to_csv(
            OUTPUT_DIR / f"{rule_name}_predictions.csv",
            index=False,
        )

        confusion.to_csv(
            OUTPUT_DIR / f"{rule_name}_confusion.csv",
            index=False,
        )

        importance = get_random_forest_importance(
            features,
            label_column,
            cutoff=174,
        )

        importance.to_csv(
            OUTPUT_DIR / f"{rule_name}_feature_importance_174.csv",
            index=False,
        )

        print("\nConfusion Matrix Summary:")
        print(confusion.to_string(index=False))

        print("\nFeature Importance:")
        print(importance.head(15).to_string(index=False))

finally:
    db.close()
