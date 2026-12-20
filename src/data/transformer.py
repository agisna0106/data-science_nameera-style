
import pandas as pd


def transform_product_attributes(df):

    df = df.copy()

    # Extract product type
    df["product_type"] = df["product_name"].str.extract(
        r"^(Dress|Koko)",
        expand=False,
        flags=0
    )

    # Extract age group
    df["age_group"] = df["product_name"].str.extract(
        r"(Dewasa|Anak)",
        expand=False
    )

    # Extract size
    df["size"] = df["product_name"].str.extract(
        r"(?:Dewasa|Anak)\s+([A-Za-z0-9]+)",
        expand=False
    )

    # Extract color
    df["color"] = df["product_name"].str.extract(
        r"\(([^()]*)\)",
        expand=False
    )

    # Normalize attributes
    for column in [
        "product_type",
        "age_group",
        "size",
        "color"
    ]:
        df[column] = df[column].str.strip()

    return df
