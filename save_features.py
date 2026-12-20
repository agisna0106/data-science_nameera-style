
from src.database.connection import SessionLocal
from src.database.models import ImportBatch
from src.analysis.eda import get_transaction_data
from src.machine_learning.feature_engineering import (
    generate_features,
    validate_features,
)
from src.database.feature_repository import save_feature_results


db = SessionLocal()

try:
    # Ambil batch import terbaru
    batch = (
        db.query(ImportBatch)
        .order_by(ImportBatch.imported_at.desc())
        .first()
    )

    if batch is None:
        raise ValueError("Belum ada dataset yang diimpor.")

    print("Batch ID:", batch.id)
    print("File:", batch.file_name)
    print("Transactions:", batch.total_transactions)
    print("Items:", batch.total_items)

    # Ambil transaksi dari batch tersebut
    df = get_transaction_data(db, batch_id=batch.id)

    # Generate fitur dan label
    features = generate_features(df)

    # Validasi sebelum penyimpanan
    validate_features(features)

    # Simpan ke SQLite
    result = save_feature_results(
        db,
        batch.id,
        features
    )

    print("\n=== DATABASE SAVE RESULT ===")
    print("Analysis Runs:", result["analysis_runs"])
    print("SKU Features:", result["features"])
    print("SKU Labels:", result["labels"])
    print("\nPenyimpanan berhasil.")

except Exception as error:
    print("\nTerjadi kesalahan:", error)
    raise

finally:
    db.close()
