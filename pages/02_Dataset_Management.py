
import streamlit as st
from src.data.cleaner import clean_transactions
from src.data.transformer import transform_product_attributes
from src.database.connection import SessionLocal
from src.database.repository import save_dataset

from src.data.importer import (
    import_excel,
    extract_transaction_columns
)

st.set_page_config(
    page_title="Dataset Management",
    page_icon="📂",
    layout="wide"
)

st.title("Dataset Management")
st.caption("Nameera Style Research Application")

st.divider()

uploaded_file = st.file_uploader(
    "Upload Original Excel Dataset",
    type=["xlsx"]
)

if uploaded_file:

    try:
        raw_df = import_excel(uploaded_file)

        transaction_df = extract_transaction_columns(raw_df)

        # Data cleaning
        cleaned_df = clean_transactions(transaction_df)

        # Product transformation
        transformed_df = transform_product_attributes(cleaned_df)

        st.success("Dataset berhasil dibaca!")

        st.divider()

        st.subheader("Data Cleaning Results")

        col1, col2, col3 = st.columns(3)

        col1.metric("Before Cleaning", len(transaction_df))
        col2.metric("After Cleaning", len(cleaned_df))
        col3.metric(
            "Removed Rows",
            len(transaction_df) - len(cleaned_df)
        )

        st.subheader("Transformed Dataset")

        st.dataframe(
            transformed_df,
            use_container_width=True
        )

        st.subheader("Validation")

        st.write({
            "Unique SKU": transformed_df["sku"].nunique(),
            "Unique Transactions": transformed_df["order_number"].nunique(),
            "Missing Attributes": transformed_df[
                ["product_type", "age_group", "size", "color"]
            ].isnull().sum().to_dict()
        })

    except Exception as e:
        st.error(f"Import failed: {e}")


st.divider()

st.subheader("Save Dataset to Database")

if st.button(
    "Save Clean Dataset",
    type="primary",
    use_container_width=True
):

    db = SessionLocal()

    try:
        result = save_dataset(
            df=transformed_df,
            file_name=uploaded_file.name,
            db=db
        )

        if result["success"]:

            st.success("Dataset successfully saved!")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Transactions",
                result["total_orders"]
            )

            col2.metric(
                "Unique SKU",
                result["total_products"]
            )

            col3.metric(
                "Total Items",
                result["total_items"]
            )

            st.write(
                f"Import Batch ID: {result['batch_id']}"
            )

    except Exception as e:
        st.error(f"Database error: {e}")

    finally:
        db.close()

