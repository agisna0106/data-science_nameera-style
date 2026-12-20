
import pandas as pd


def clean_transactions(df):
    """
    Clean original Nameera Style transaction data.
    """

    df = df.copy()

    # Normalize text columns
    for column in ["sku", "product_name"]:
        df[column] = df[column].astype("string").str.strip()

    # Normalize SKU
    df["sku"] = df["sku"].str.upper()

    # Forward fill order number
    df["order_number"] = df["order_number"].replace(
        r"^\s*$", pd.NA, regex=True
    )

    df["order_number"] = df["order_number"].ffill()

    # Remove rows without product information
    df = df.dropna(
        subset=["sku", "product_name"]
    )

    # Remove rows with empty product information
    df = df[
        (df["sku"] != "") &
        (df["product_name"] != "")
    ]

    # Normalize quantity
    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    )

    # Remove rows without valid quantity
    df = df.dropna(subset=["quantity"])

    # Normalize unit price
    df["unit_price"] = pd.to_numeric(
        df["unit_price"],
        errors="coerce"
    )

    # Convert quantity to integer
    df["quantity"] = df["quantity"].astype(int)

    # Reset index
    df = df.reset_index(drop=True)

    return df
