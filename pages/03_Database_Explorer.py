
import streamlit as st

from sqlalchemy import func

from src.database.connection import SessionLocal
from src.database.models import (
    ImportBatch,
    Order,
    Product,
    OrderItem
)

st.set_page_config(
    page_title="Database Explorer",
    page_icon="🗄️",
    layout="wide"
)

st.title("Database Explorer")
st.caption("Nameera Style Research Database")

db = SessionLocal()

try:
    # Database statistics
    total_batches = db.query(ImportBatch).count()
    total_orders = db.query(Order).count()
    total_products = db.query(Product).count()
    total_items = db.query(
        func.coalesce(func.sum(OrderItem.quantity), 0)
    ).scalar()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Import Batches", total_batches)
    col2.metric("Transactions", total_orders)
    col3.metric("Unique SKU", total_products)
    col4.metric("Total Items", total_items)

    st.divider()

    st.subheader("Import History")

    batches = db.query(ImportBatch).order_by(
        ImportBatch.id.desc()
    ).all()

    batch_data = [
        {
            "ID": b.id,
            "File Name": b.file_name,
            "Imported At": b.imported_at,
            "Transactions": b.total_transactions,
            "Items": b.total_items,
            "Status": b.status
        }
        for b in batches
    ]

    st.dataframe(batch_data, use_container_width=True)

    st.divider()

    st.subheader("Product Data")

    products = db.query(Product).all()

    product_data = [
        {
            "SKU": p.sku,
            "Product Type": p.product_type,
            "Age Group": p.age_group,
            "Size": p.size,
            "Color": p.color
        }
        for p in products
    ]

    st.dataframe(product_data, use_container_width=True)

finally:
    db.close()
