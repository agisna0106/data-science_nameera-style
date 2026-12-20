
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.orm import relationship

from src.database.connection import Base


class ImportBatch(Base):
    __tablename__ = "import_batches"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String(255), nullable=False)
    imported_at = Column(DateTime, default=datetime.now)
    total_transactions = Column(Integer, default=0)
    total_items = Column(Integer, default=0)
    status = Column(String(50), default="imported")

    orders = relationship("Order", back_populates="batch")
    analysis_runs = relationship(
        "AnalysisRun",
        back_populates="batch"
    )


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(
        Integer,
        ForeignKey("import_batches.id"),
        nullable=False
    )
    order_number = Column(String(100), nullable=False)
    sequence_number = Column(Integer, nullable=False)

    batch = relationship("ImportBatch", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(100), unique=True, nullable=False)
    product_type = Column(String(100), nullable=False)
    age_group = Column(String(100), nullable=False)
    size = Column(String(50), nullable=False)
    color = Column(String(100), nullable=False)

    order_items = relationship(
        "OrderItem",
        back_populates="product"
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )
    quantity = Column(Integer, default=1)
    unit_price = Column(Float, nullable=True)

    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(
        Integer,
        ForeignKey("import_batches.id"),
        nullable=False
    )
    cutoff = Column(Integer, nullable=False)
    label_rule = Column(String(100), nullable=False)
    model_name = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.now)

    batch = relationship("ImportBatch", back_populates="analysis_runs")


class SKUFeature(Base):
    __tablename__ = "sku_features"

    __table_args__ = (
        UniqueConstraint(
            "analysis_id",
            "product_id",
            name="uq_analysis_feature"
        ),
    )

    id = Column(Integer, primary_key=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_runs.id"),
        nullable=False
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    early_count = Column(Float, nullable=False)
    early_share = Column(Float, nullable=False)
    early_rank_pct = Column(Float, nullable=False)
    early_in_color = Column(Float, nullable=False)
    color_share_early = Column(Float, nullable=False)


class SKULabel(Base):
    __tablename__ = "sku_labels"

    __table_args__ = (
        UniqueConstraint(
            "analysis_id",
            "product_id",
            name="uq_analysis_label"
        ),
    )

    id = Column(Integer, primary_key=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_runs.id"),
        nullable=False
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    final_count = Column(Integer, nullable=False)
    priority_label = Column(Integer, nullable=False)


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_runs.id"),
        nullable=False
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )
    model_name = Column(String(100), nullable=False)
    predicted_label = Column(Integer, nullable=False)
    probability = Column(Float, nullable=True)


class ModelMetric(Base):
    __tablename__ = "model_metrics"

    id = Column(Integer, primary_key=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_runs.id"),
        nullable=False
    )
    model_name = Column(String(100), nullable=False)

    accuracy = Column(Float, nullable=True)
    precision = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
