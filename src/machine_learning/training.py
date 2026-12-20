
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)


NUMERIC_FEATURES = [
    "early_count",
    "early_share",
    "early_rank_pct",
    "early_in_color",
    "color_share_early",
]

CATEGORICAL_FEATURES = [
    "product_type",
    "age_group",
    "size",
    "color",
]

FULL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
ATTRIBUTE_FEATURES = CATEGORICAL_FEATURES

CUTOFFS = [130, 174, 217, 260]


def create_preprocessor(numeric_features, categorical_features):
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features),
    ])


def create_models():
    full_preprocessor = create_preprocessor(
        NUMERIC_FEATURES,
        CATEGORICAL_FEATURES,
    )

    attribute_preprocessor = create_preprocessor(
        [],
        ATTRIBUTE_FEATURES,
    )

    return {
        "Logistic Regression": Pipeline([
            ("preprocessor", full_preprocessor),
            ("model", LogisticRegression(
                class_weight="balanced",
                max_iter=2000,
                random_state=42,
            )),
        ]),

        "Decision Tree": Pipeline([
            ("preprocessor", full_preprocessor),
            ("model", DecisionTreeClassifier(
                max_depth=3,
                min_samples_leaf=3,
                random_state=42,
            )),
        ]),

        "Random Forest": Pipeline([
            ("preprocessor", full_preprocessor),
            ("model", RandomForestClassifier(
                n_estimators=300,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1,
            )),
        ]),

        "RF Product Attributes": Pipeline([
            ("preprocessor", attribute_preprocessor),
            ("model", RandomForestClassifier(
                n_estimators=300,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1,
            )),
        ]),
    }


def calculate_metrics(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1],
    ).ravel()

    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(
            y_true, y_pred, zero_division=0
        ),
        "recall": recall_score(
            y_true, y_pred, zero_division=0
        ),
        "f1_score": f1_score(
            y_true, y_pred, zero_division=0
        ),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }


def evaluate_models(features, label_column, repeat_count=20):
    """
    Seluruh cutoff digabung menjadi 252 baris.
    SKU digunakan sebagai group agar baris SKU yang sama
    tidak tersebar ke train dan test dalam fold yang sama.

    Hasil metrik dihitung terpisah untuk setiap cutoff.
    """

    data = features.copy()

    required = (
        FULL_FEATURES
        + ["sku", "cutoff", label_column]
    )

    missing = set(required) - set(data.columns)

    if missing:
        raise ValueError(
            f"Kolom tidak ditemukan: {sorted(missing)}"
        )

    if data["sku"].nunique() != 63:
        raise ValueError("Jumlah SKU harus 63.")

    if len(data) != 252:
        raise ValueError("Jumlah data harus 252 baris.")

    if data.duplicated(["sku", "cutoff"]).any():
        raise ValueError("Ada kombinasi SKU dan cutoff duplikat.")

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
            y_test = y.iloc[test_idx]

            # Baseline mayoritas: kelas terbanyak pada train
            majority_class = int(y_train.mode().iloc[0])

            majority_predictions = np.full(
                len(test_idx),
                majority_class,
            )

            # Baseline naif:
            # Ambil top-N SKU berdasarkan early_count
            # untuk masing-masing cutoff.
            positive_count = int(y.sum() / 4)

            naive_predictions = []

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

                naive_predictions.append(
                    int(row["sku"] in top_skus)
                )

            # Baseline mayoritas
            for cutoff in CUTOFFS:
                mask = test_data["cutoff"].to_numpy() == cutoff

                if not mask.any():
                    continue

                metric = calculate_metrics(
                    y_test.to_numpy()[mask],
                    majority_predictions[mask],
                )

                records.append({
                    "repeat": repeat + 1,
                    "fold": fold,
                    "cutoff": cutoff,
                    "model_name": "Majority Baseline",
                    **metric,
                })

                # Baseline naif
                metric = calculate_metrics(
                    y_test.to_numpy()[mask],
                    np.array(naive_predictions)[mask],
                )

                records.append({
                    "repeat": repeat + 1,
                    "fold": fold,
                    "cutoff": cutoff,
                    "model_name": "Naive Early Rank",
                    **metric,
                })

            # Model machine learning
            for model_name, model in models.items():

                model.fit(
                    train_data[FULL_FEATURES]
                    if model_name != "RF Product Attributes"
                    else train_data[ATTRIBUTE_FEATURES],
                    y_train,
                )

                X_test = (
                    test_data[FULL_FEATURES]
                    if model_name != "RF Product Attributes"
                    else test_data[ATTRIBUTE_FEATURES]
                )

                predictions = model.predict(X_test)

                for cutoff in CUTOFFS:
                    mask = (
                        test_data["cutoff"].to_numpy() == cutoff
                    )

                    if not mask.any():
                        continue

                    metric = calculate_metrics(
                        y_test.to_numpy()[mask],
                        predictions[mask],
                    )

                    records.append({
                        "repeat": repeat + 1,
                        "fold": fold,
                        "cutoff": cutoff,
                        "model_name": model_name,
                        **metric,
                    })

    return pd.DataFrame(records)


def summarize_results(results):
    metrics = [
        "accuracy",
        "precision",
        "recall",
        "f1_score",
    ]

    summary = (
        results.groupby(["cutoff", "model_name"])[metrics]
        .agg(["mean", "std"])
        .reset_index()
    )

    summary.columns = [
        "_".join(str(part) for part in col if part)
        if isinstance(col, tuple)
        else col
        for col in summary.columns
    ]

    return summary
