
from src.database.connection import SessionLocal
from src.analysis.eda import get_transaction_data
from src.machine_learning.feature_engineering import (
    generate_features,
    validate_features,
)

db = SessionLocal()

try:
    df = get_transaction_data(db)

    features = generate_features(df)

    validate_features(features)

except Exception as error:
    print("Terjadi kesalahan:", error)
    raise

finally:
    db.close()
