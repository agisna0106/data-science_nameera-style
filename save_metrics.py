
from pathlib import Path
import pandas as pd

from src.database.connection import SessionLocal
from src.database.models import ImportBatch
from src.database.metrics_repository import save_model_metrics


RESULT_DIR = Path("artifacts/results")

db = SessionLocal()

try:
    batch = (
        db.query(ImportBatch)
        .order_by(ImportBatch.imported_at.desc())
        .first()
    )

    if batch is None:
        raise ValueError("Import batch tidak ditemukan.")

    experiments = ["median_8", "top_19"]

    total_saved = 0

    for rule_name in experiments:

        summary_path = (
            RESULT_DIR / f"{rule_name}_summary.csv"
        )

        if not summary_path.exists():
            raise FileNotFoundError(summary_path)

        summary = pd.read_csv(summary_path)

        saved = save_model_metrics(
            db=db,
            batch_id=batch.id,
            label_rule=rule_name,
            summary=summary,
        )

        total_saved += saved

        print(
            f"{rule_name}: {saved} metric records saved."
        )

    print("\nTotal metrics saved:", total_saved)

finally:
    db.close()
