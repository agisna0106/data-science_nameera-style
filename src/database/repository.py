
from sqlalchemy.orm import Session

from src.database.models import (
    ImportBatch,
    Order,
    Product,
    OrderItem
)


def save_dataset(df, file_name, db: Session):
    """
    Save cleaned Nameera Style dataset into SQLite.
    """

    try:
        # 1. Create import batch
        batch = ImportBatch(
            file_name=file_name,
            total_transactions=df["order_number"].nunique(),
            total_items=int(df["quantity"].sum()),
            status="completed"
        )

        db.add(batch)
        db.flush()

        # 2. Save unique products
        product_map = {}

        unique_products = df[
            ["sku", "product_type", "age_group", "size", "color"]
        ].drop_duplicates(subset=["sku"])

        for _, row in unique_products.iterrows():

            product = db.query(Product).filter_by(
                sku=row["sku"]
            ).first()

            if product is None:
                product = Product(
                    sku=row["sku"],
                    product_type=row["product_type"],
                    age_group=row["age_group"],
                    size=row["size"],
                    color=row["color"]
                )

                db.add(product)
                db.flush()

            else:
                # Verify existing SKU attributes
                attributes = [
                    "product_type",
                    "age_group",
                    "size",
                    "color"
                ]

                for attribute in attributes:
                    if getattr(product, attribute) != row[attribute]:
                        raise ValueError(
                            f"SKU {row['sku']} has inconsistent attributes."
                        )

            product_map[row["sku"]] = product.id

        # 3. Save orders and order items
        order_map = {}

        for sequence, (order_number, group) in enumerate(
            df.groupby("order_number", sort=False),
            start=1
        ):

            order = Order(
                batch_id=batch.id,
                order_number=str(order_number),
                sequence_number=sequence
            )

            db.add(order)
            db.flush()

            order_map[order_number] = order.id

            for _, row in group.iterrows():

                item = OrderItem(
                    order_id=order.id,
                    product_id=product_map[row["sku"]],
                    quantity=int(row["quantity"]),
                    unit_price=(
                        float(row["unit_price"])
                        if row["unit_price"] is not None
                        else None
                    )
                )

                db.add(item)

        db.commit()

        return {
            "success": True,
            "batch_id": batch.id,
            "total_orders": len(order_map),
            "total_products": len(product_map),
            "total_items": int(df["quantity"].sum())
        }

    except Exception:
        db.rollback()
        raise
