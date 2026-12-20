
import pandas as pd

from sqlalchemy import func

from src.database.models import (
    Order,
    OrderItem,
    Product
)


def get_transaction_data(db, batch_id=None):
    """
    Retrieve transaction data from SQLite.
    """

    query = (
        db.query(
            Order.order_number,
            Order.sequence_number,
            Product.sku,
            Product.product_type,
            Product.age_group,
            Product.size,
            Product.color,
            OrderItem.quantity,
            OrderItem.unit_price
        )
        .join(OrderItem, Order.id == OrderItem.order_id)
        .join(Product, OrderItem.product_id == Product.id)
        .order_by(Order.sequence_number, OrderItem.id)
    )

    if batch_id is not None:
        query = query.filter(Order.batch_id == batch_id)

    return pd.DataFrame([
        {
            "order_number": row.order_number,
            "sequence_number": row.sequence_number,
            "sku": row.sku,
            "product_type": row.product_type,
            "age_group": row.age_group,
            "size": row.size,
            "color": row.color,
            "quantity": row.quantity,
            "unit_price": row.unit_price
        }
        for row in query.all()
    ])


def get_demand_by_attribute(df, attribute):
    """
    Aggregate demand by a selected product attribute.
    """

    result = (
        df.groupby(attribute, dropna=False)["quantity"]
        .sum()
        .reset_index()
    )

    result.columns = [attribute, "total_pcs"]

    return result.sort_values(
        "total_pcs",
        ascending=False
    )


def get_color_demand(df):
    """
    Aggregate total demand by color.
    """

    return get_demand_by_attribute(df, "color")


def get_demand_progress(df):
    """
    Calculate cumulative color demand at each PO cutoff.
    """

    cutoffs = [43, 87, 130, 174, 217, 260, 347, 434]

    records = []

    for cutoff in cutoffs:

        selected_orders = df[
            df["sequence_number"] <= cutoff
        ]

        demand = (
            selected_orders.groupby("color")["quantity"]
            .sum()
        )

        for color, total in demand.items():

            records.append({
                "transactions": cutoff,
                "color": color,
                "total_pcs": int(total)
            })

    return pd.DataFrame(records)


def get_demand_summary(df):
    """
    Generate general dataset statistics.
    """

    return {
        "total_items": int(df["quantity"].sum()),
        "total_transactions": int(
            df["sequence_number"].nunique()
        ),
        "total_sku": int(df["sku"].nunique()),
        "total_colors": int(df["color"].nunique())
    }


def get_top_products(df, limit=10):
    """
    Retrieve most requested SKUs.
    """

    result = (
        df.groupby(
            ["sku", "product_type", "age_group", "size", "color"],
            as_index=False
        )["quantity"]
        .sum()
        .sort_values("quantity", ascending=False)
        .head(limit)
    )

    result = result.rename(
        columns={"quantity": "total_pcs"}
    )

    return result
