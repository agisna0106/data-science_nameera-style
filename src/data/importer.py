
import pandas as pd


def import_excel(file):
    """
    Read original Nameera Style spreadsheet.
    """

    df = pd.read_excel(
        file,
        sheet_name="Sheet1",
        header=None
    )

    return df


def extract_transaction_columns(df):
    """
    Extract relevant transaction columns.
    """

    transaction_df = df.iloc[3:, [4, 8, 9, 10, 11]].copy()

    transaction_df.columns = [
        "order_number",
        "sku",
        "product_name",
        "quantity",
        "unit_price"
    ]

    return transaction_df.reset_index(drop=True)
