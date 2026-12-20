
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import confusion_matrix

from src.machine_learning.training import (
    FULL_FEATURES,
    ATTRIBUTE_FEATURES,
    CUTOFFS,
    create_models,
)


def generate_oof_predictions(
    features,
    label_column,
    repeat_count=20,
):
    """
    Menghasilkan prediksi out-of-fold untuk setiap SKU,
    cutoff, model, pengulangan, dan fold.

    Satu SKU tidak boleh berada di train dan test
    pada fold yang sama.
    """

    data = features.copy().reset_index(drop=True)

    y = data[label_column].astype(int)
    groups = data["sku"]

    models = create_models()
    records = []

    for repeat in range(repeat_count):

        cv = StratifiedGroupKFold(
            n_splits=5,
            shuffle=True,
            random_state=42 + repeat,
        )

        for fold, (train_idx, test_idx) in enumerate(
            cv.split(data, y, groups),
            start=1,
        ):

            train_data = data.iloc[train_idx]
            test_data = data.iloc[test_idx]

            y_train = y.iloc[train_idx]

            y_test = y.iloc[test_idx].to_numpy()

            # Majority baseline
            majority_class = int(y_train.mode().iloc[0])

            majority_pred = np.full(
                len(test_idx),
                majority_class,
            )

            # Naive early-rank baseline
            naive_pred = []

            positive_count = int(
                data[
                    ["sku", label_column]
                ].drop_duplicates("sku")[label_column].sum()
            )

            for _, row in test_data.iterrows():

                cutoff_data = data[
                    data["cutoff"] == row["cutoff"]
                ]

                ranked = cutoff_data.sort_values(
                    ["early_count", "sku"],
                    ascending=[False, True],
                )

                top_skus = set(
                    ranked.head(positive_count)["sku"]
                )

                naive_pred.append(
                    int(row["sku"] in top_skus)
                )

            naive_pred = np.array(naive_pred)

            for index, row in test_data.iterrows():

                local_index = list(test_data.index).index(index)

                common = {
                    "repeat": repeat + 1,
                    "fold": fold,
                    "cutoff": int(row["cutoff"]),
                    "sku": row["sku"],
                    "actual_label": int(y.loc[index]),
                }

                records.append({
                    **common,
                    "model_name": "Majority Baseline",
                    "predicted_label": int(
                        majority_pred[local_index]
                    ),
                })

                records.append({
                    **common,
                    "model_name": "Naive Early Rank",
                    "predicted_label": int(
                        naive_pred[local_index]
                    ),
                })

            # Machine learning models
            for model_name, model in models.items():

                if model_name == "RF Product Attributes":
                    X_train = train_data[ATTRIBUTE_FEATURES]
                    X_test = test_data[ATTRIBUTE_FEATURES]
                else:
                    X_train = train_data[FULL_FEATURES]
                    X_test = test_data[FULL_FEATURES]

                model.fit(X_train, y_train)

                predictions = model.predict(X_test)

                probabilities = model.predict_proba(X_test)[:, 1]

                for local_index, (index, row) in enumerate(
                    test_data.iterrows()
                ):

                    records.append({
                        "repeat": repeat + 1,
                        "fold": fold,
                        "cutoff": int(row["cutoff"]),
                        "sku": row["sku"],
                        "actual_label": int(y.loc[index]),
                        "model_name": model_name,
                        "predicted_label": int(
                            predictions[local_index]
                        ),
                        "probability": float(
                            probabilities[local_index]
                        ),
                    })

    return pd.DataFrame(records)


def create_confusion_summary(predictions):

    records = []

    for (cutoff, model_name), group in predictions.groupby(
        ["cutoff", "model_name"]
    ):

        tn, fp, fn, tp = confusion_matrix(
            group["actual_label"],
            group["predicted_label"],
            labels=[0, 1],
        ).ravel()

        records.append({
            "cutoff": cutoff,
            "model_name": model_name,
            "TN": int(tn),
            "FP": int(fp),
            "FN": int(fn),
            "TP": int(tp),
            "total_predictions": len(group),
        })

    return pd.DataFrame(records)


def get_random_forest_importance(
    features,
    label_column,
    cutoff=174,
):
    """
    Menghitung impurity-based feature importance
    Random Forest pada seluruh SKU di cutoff terpilih.

    Digunakan untuk interpretasi deskriptif,
    bukan sebagai skor evaluasi generalisasi.
    """

    from sklearn.ensemble import RandomForestClassifier

    data = features[
        features["cutoff"] == cutoff
    ].copy()

    X = data[FULL_FEATURES]
    y = data[label_column].astype(int)

    model = create_models()["Random Forest"]
    model.fit(X, y)

    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["model"]

    feature_names = preprocessor.get_feature_names_out()

    importance = pd.DataFrame({
        "feature": feature_names,
        "importance": classifier.feature_importances_,
    })

    importance = importance.sort_values(
        "importance",
        ascending=False,
    ).reset_index(drop=True)

    return importance
