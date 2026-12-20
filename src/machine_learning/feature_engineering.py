
import pandas as pd


CUTOFFS = [130, 174, 217, 260]
MEDIAN_THRESHOLD = 8
TOP_19_THRESHOLD = 23.4


def generate_features(df):
    """
    Menghasilkan dataset fitur klasifikasi untuk setiap SKU
    pada empat titik potong transaksi.
    """

    required_columns = {
        "sequence_number",
        "sku",
        "product_type",
        "age_group",
        "size",
        "color",
        "quantity",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Kolom berikut tidak ditemukan: {sorted(missing)}"
        )

    # Identitas dan atribut seluruh SKU
    products = (
        df[
            ["sku", "product_type", "age_group", "size", "color"]
        ]
        .drop_duplicates(subset=["sku"])
        .copy()
    )

    if products["sku"].nunique() != 63:
        raise ValueError(
            f"Jumlah SKU seharusnya 63, ditemukan "
            f"{products['sku'].nunique()}."
        )

    # Permintaan akhir: hanya digunakan untuk membentuk label
    final_demand = (
        df.groupby("sku")["quantity"]
        .sum()
        .rename("final_count")
        .reset_index()
    )

    products = products.merge(
        final_demand,
        on="sku",
        how="left"
    )

    # Label utama dan label sensitivitas
    products["priority_median"] = (
        products["final_count"] >= MEDIAN_THRESHOLD
    ).astype(int)

    products["priority_top19"] = (
        products["final_count"] >= TOP_19_THRESHOLD
    ).astype(int)

    feature_datasets = []

    for cutoff in CUTOFFS:

        # Transaksi sampai titik potong
        early_df = df[
            df["sequence_number"] <= cutoff
        ].copy()

        total_early = early_df["quantity"].sum()

        # Permintaan setiap SKU pada transaksi awal
        early_demand = (
            early_df.groupby("sku")["quantity"]
            .sum()
            .rename("early_count")
            .reset_index()
        )

        # Gabungkan dengan seluruh SKU agar SKU tanpa
        # permintaan awal tetap memiliki baris
        features = products.merge(
            early_demand,
            on="sku",
            how="left"
        )

        features["early_count"] = (
            features["early_count"].fillna(0)
        )

        # Total permintaan awal berdasarkan warna
        color_demand = (
            early_df.groupby("color")["quantity"]
            .sum()
        )

        features["early_color_total"] = (
            features["color"].map(color_demand).fillna(0)
        )

        # Fitur permintaan awal
        features["early_share"] = (
            features["early_count"] / total_early
        )

        features["early_rank_pct"] = (
            features["early_count"]
            .rank(method="average", ascending=False, pct=True)
        )

        features["early_in_color"] = (
            features["early_count"]
            / features["early_color_total"].replace(0, pd.NA)
        ).fillna(0)

        features["color_share_early"] = (
            features["early_color_total"] / total_early
        )

        features["cutoff"] = cutoff

        feature_datasets.append(features)

    result = pd.concat(
        feature_datasets,
        ignore_index=True
    )

    return result


def validate_features(features):

    print("\n=== FEATURE ENGINEERING VALIDATION ===")

    print("Total rows:", len(features))
    print("Unique SKU:", features["sku"].nunique())
    print(
        "Cutoff:",
        sorted(features["cutoff"].unique().tolist())
    )

    print("\nJumlah SKU per cutoff:")
    print(
        features.groupby("cutoff")["sku"]
        .nunique()
    )

    print("\nDistribusi label median:")
    print(
        features[
            ["sku", "priority_median"]
        ]
        .drop_duplicates("sku")["priority_median"]
        .value_counts()
        .sort_index()
    )

    print("\nDistribusi label top 19:")
    print(
        features[
            ["sku", "priority_top19"]
        ]
        .drop_duplicates("sku")["priority_top19"]
        .value_counts()
        .sort_index()
    )

    print("\nContoh fitur:")
    print(
        features[
            [
                "sku",
                "cutoff",
                "early_count",
                "early_share",
                "early_rank_pct",
                "early_in_color",
                "color_share_early",
                "final_count",
                "priority_median",
            ]
        ].head(10).to_string(index=False)
    )

    assert len(features) == 252, (
        "Jumlah baris seharusnya 252."
    )

    assert features.groupby("cutoff")["sku"].nunique().eq(63).all(), (
        "Setiap cutoff harus memiliki 63 SKU."
    )

    assert features["final_count"].notna().all()
    assert features["early_share"].notna().all()
    assert features["early_rank_pct"].notna().all()

    assert (
        features[
            ["sku", "priority_median"]
        ].drop_duplicates("sku")["priority_median"].sum() == 33
    ), "Label median seharusnya menghasilkan 33 SKU prioritas tinggi."

    assert (
        features[
            ["sku", "priority_top19"]
        ].drop_duplicates("sku")["priority_top19"].sum() == 19
    ), "Label top 19 seharusnya menghasilkan 19 SKU prioritas tinggi."

    print("\nSemua validasi berhasil.")
