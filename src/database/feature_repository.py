
from src.database.models import (
    ImportBatch,
    Product,
    AnalysisRun,
    SKUFeature,
    SKULabel,
    Prediction,
    ModelMetric,
)


def save_feature_results(db, batch_id, features):
    """
    Menyimpan fitur dan label untuk:
    - 4 titik potong
    - 2 aturan label (median dan top 19)

    Total:
    - 8 AnalysisRun
    - 504 SKUFeature
    - 504 SKULabel
    """

    try:
        batch = (
            db.query(ImportBatch)
            .filter(ImportBatch.id == batch_id)
            .first()
        )

        if batch is None:
            raise ValueError("Import batch tidak ditemukan.")

        # Pastikan dataset berisi 63 SKU
        if features["sku"].nunique() != 63:
            raise ValueError("Dataset harus memiliki 63 SKU.")

        product_map = {
            product.sku: product.id
            for product in db.query(Product).all()
        }

        missing_skus = (
            set(features["sku"].unique()) - set(product_map.keys())
        )

        if missing_skus:
            raise ValueError(
                f"SKU tidak ditemukan di database: {missing_skus}"
            )

        cutoffs = [130, 174, 217, 260]

        label_rules = {
            "median_8": "priority_median",
            "top_19": "priority_top19",
        }

        saved_runs = 0
        saved_features = 0
        saved_labels = 0

        for cutoff in cutoffs:
            cutoff_data = features[
                features["cutoff"] == cutoff
            ]

            for label_rule, label_column in label_rules.items():

                # Hapus hasil lama jika script dijalankan ulang
                existing_runs = (
                    db.query(AnalysisRun)
                    .filter(
                        AnalysisRun.batch_id == batch_id,
                        AnalysisRun.cutoff == cutoff,
                        AnalysisRun.label_rule == label_rule,
                    )
                    .all()
                )

                for old_run in existing_runs:
                    db.query(Prediction).filter(
                        Prediction.analysis_id == old_run.id
                    ).delete(synchronize_session=False)

                    db.query(ModelMetric).filter(
                        ModelMetric.analysis_id == old_run.id
                    ).delete(synchronize_session=False)

                    db.query(SKUFeature).filter(
                        SKUFeature.analysis_id == old_run.id
                    ).delete(synchronize_session=False)

                    db.query(SKULabel).filter(
                        SKULabel.analysis_id == old_run.id
                    ).delete(synchronize_session=False)

                    db.delete(old_run)

                db.flush()

                # Buat analysis run baru
                analysis = AnalysisRun(
                    batch_id=batch_id,
                    cutoff=cutoff,
                    label_rule=label_rule,
                    model_name=None,
                )

                db.add(analysis)
                db.flush()

                feature_rows = []
                label_rows = []

                for _, row in cutoff_data.iterrows():
                    product_id = product_map[row["sku"]]

                    feature_rows.append(
                        SKUFeature(
                            analysis_id=analysis.id,
                            product_id=product_id,
                            early_count=float(row["early_count"]),
                            early_share=float(row["early_share"]),
                            early_rank_pct=float(row["early_rank_pct"]),
                            early_in_color=float(row["early_in_color"]),
                            color_share_early=float(
                                row["color_share_early"]
                            ),
                        )
                    )

                    label_rows.append(
                        SKULabel(
                            analysis_id=analysis.id,
                            product_id=product_id,
                            final_count=int(row["final_count"]),
                            priority_label=int(row[label_column]),
                        )
                    )

                db.add_all(feature_rows)
                db.add_all(label_rows)

                saved_runs += 1
                saved_features += len(feature_rows)
                saved_labels += len(label_rows)

        db.commit()

        return {
            "analysis_runs": saved_runs,
            "features": saved_features,
            "labels": saved_labels,
        }

    except Exception:
        db.rollback()
        raise
