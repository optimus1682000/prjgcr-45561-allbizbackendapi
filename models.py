"""
Vending Machine Stock Management ORM Models
SQLAlchemy models for Google Cloud SQL PostgreSQL database
"""

from datetime import datetime
from typing import List, Optional
#from enum import Enum as PyEnum
from database import Base
from sqlalchemy import (
    create_engine, Column, Integer, String, Numeric, Boolean, Text,
    DateTime, Date, Enum, ForeignKey, UniqueConstraint, Index,
    CheckConstraint, func
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.pool import NullPool


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)


"""
# ==========================================
# ORM MODELS
# ==========================================

class Product(Base):
    #Product model - Stores information about each drink product
    __tablename__ = 'products'

    product_id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(100), nullable=False)
    sku = Column(String(50), unique=True, nullable=False)
    category = Column(String(50))
    unit_price = Column(Numeric(10, 2), nullable=False)
    cost_price = Column(Numeric(10, 2))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    warehouse_stock = relationship("WarehouseStock", back_populates="product", uselist=False, cascade="all, delete-orphan")
    machine_stocks = relationship("MachineStock", back_populates="product", cascade="all, delete-orphan")
    stock_movements = relationship("StockMovement", back_populates="product", cascade="all, delete-orphan")
    sales_transactions = relationship("SalesTransaction", back_populates="product", cascade="all, delete-orphan")
    restock_order_items = relationship("RestockOrderItem", back_populates="product", cascade="all, delete-orphan")
    stock_alerts = relationship("StockAlert", back_populates="product", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_sku', 'sku'),
        Index('idx_is_active', 'is_active'),
    )

    def __repr__(self):
        return f"<Product(product_id={self.product_id}, product_name='{self.product_name}', sku='{self.sku}')>"


class VendingMachine(Base):
    #VendingMachine model - Stores information about each vending machine

    __tablename__ = 'vending_machines'

    machine_id = Column(Integer, primary_key=True, autoincrement=True)
    machine_name = Column(String(100), nullable=False)
    location = Column(String(255), nullable=False)
    latitude = Column(Numeric(10, 8))
    longitude = Column(Numeric(11, 8))
    installation_date = Column(Date)
    last_serviced_date = Column(Date)
    status = Column(Enum(MachineStatus), default=MachineStatus.ACTIVE)
    max_capacity = Column(Integer, default=100)
    contact_person = Column(String(100))
    contact_phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    machine_stocks = relationship("MachineStock", back_populates="machine", cascade="all, delete-orphan")
    restock_orders = relationship("RestockOrder", back_populates="machine", cascade="all, delete-orphan")
    sales_transactions = relationship("SalesTransaction", back_populates="machine", cascade="all, delete-orphan")
    stock_movements = relationship("StockMovement", back_populates="machine", cascade="all, delete-orphan")
    stock_alerts = relationship("StockAlert", back_populates="machine", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_status', 'status'),
        Index('idx_location', 'location'),
        Index('idx_machine_name', 'machine_name'),
    )

    def __repr__(self):
        return f"<VendingMachine(machine_id={self.machine_id}, machine_name='{self.machine_name}', location='{self.location}')>"


class WarehouseStock(Base):
    #WarehouseStock model - Tracks inventory in the central warehouse

    __tablename__ = 'warehouse_stock'

    warehouse_stock_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.product_id', ondelete='CASCADE'), nullable=False, unique=True)
    quantity_on_hand = Column(Integer, default=0)
    reorder_point = Column(Integer, default=50)
    reorder_quantity = Column(Integer, default=200)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    product = relationship("Product", back_populates="warehouse_stock")

    __table_args__ = (
        Index('idx_low_stock', 'quantity_on_hand'),
        CheckConstraint('quantity_on_hand >= 0', name='check_warehouse_quantity_positive'),
    )

    def __repr__(self):
        return f"<WarehouseStock(warehouse_stock_id={self.warehouse_stock_id}, product_id={self.product_id}, quantity={self.quantity_on_hand})>"


class MachineStock(Base):
    #MachineStock model - Tracks current stock levels in each vending machine

    __tablename__ = 'machine_stock'

    machine_stock_id = Column(Integer, primary_key=True, autoincrement=True)
    machine_id = Column(Integer, ForeignKey('vending_machines.machine_id', ondelete='CASCADE'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.product_id', ondelete='CASCADE'), nullable=False)
    quantity_on_hand = Column(Integer, default=0)
    max_capacity = Column(Integer)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    machine = relationship("VendingMachine", back_populates="machine_stocks")
    product = relationship("Product", back_populates="machine_stocks")

    __table_args__ = (
        UniqueConstraint('machine_id', 'product_id', name='unique_machine_product'),
        Index('idx_machine_stock_low', 'quantity_on_hand'),
        Index('idx_machine_id', 'machine_id'),
        CheckConstraint('quantity_on_hand >= 0', name='check_machine_quantity_positive'),
    )

    def __repr__(self):
        return f"<MachineStock(machine_id={self.machine_id}, product_id={self.product_id}, quantity={self.quantity_on_hand})>"


class StockMovement(Base):
    #StockMovement model - Audit trail for all stock movements

    __tablename__ = 'stock_movements'

    movement_id = Column(Integer, primary_key=True, autoincrement=True)
    movement_type = Column(Enum(MovementType), nullable=False)
    product_id = Column(Integer, ForeignKey('products.product_id', ondelete='CASCADE'), nullable=False)
    from_location = Column(String(100))
    to_location = Column(String(100))
    machine_id = Column(Integer, ForeignKey('vending_machines.machine_id', ondelete='SET NULL'), nullable=True)
    warehouse_origin = Column(Boolean, default=False)
    quantity = Column(Integer, nullable=False)
    notes = Column(Text)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    product = relationship("Product", back_populates="stock_movements")
    machine = relationship("VendingMachine", back_populates="stock_movements")

    __table_args__ = (
        Index('idx_movement_type', 'movement_type'),
        Index('idx_product_id', 'product_id'),
        Index('idx_created_at', 'created_at'),
        Index('idx_machine_id', 'machine_id'),
        CheckConstraint('quantity > 0', name='check_movement_quantity_positive'),
    )

    def __repr__(self):
        return f"<StockMovement(movement_id={self.movement_id}, movement_type={self.movement_type}, quantity={self.quantity})>"


class RestockOrder(Base):
    #RestockOrder model - Tracks orders to restock vending machines from warehouse

    __tablename__ = 'restock_orders'

    order_id = Column(Integer, primary_key=True, autoincrement=True)
    machine_id = Column(Integer, ForeignKey('vending_machines.machine_id', ondelete='CASCADE'), nullable=False)
    order_date = Column(DateTime, default=datetime.utcnow)
    scheduled_date = Column(Date)
    completed_date = Column(Date)
    status = Column(Enum(RestockOrderStatus), default=RestockOrderStatus.PENDING)
    total_items = Column(Integer)
    assigned_technician = Column(String(100))
    notes = Column(Text)

    # Relationships
    machine = relationship("VendingMachine", back_populates="restock_orders")
    order_items = relationship("RestockOrderItem", back_populates="restock_order", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_machine_id', 'machine_id'),
        Index('idx_status', 'status'),
        Index('idx_scheduled_date', 'scheduled_date'),
    )

    def __repr__(self):
        return f"<RestockOrder(order_id={self.order_id}, machine_id={self.machine_id}, status={self.status})>"


class RestockOrderItem(Base):
    #RestockOrderItem model - Line items for each restock order

    __tablename__ = 'restock_order_items'

    order_item_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('restock_orders.order_id', ondelete='CASCADE'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.product_id', ondelete='CASCADE'), nullable=False)
    quantity_ordered = Column(Integer, nullable=False)
    quantity_delivered = Column(Integer, default=0)

    # Relationships
    restock_order = relationship("RestockOrder", back_populates="order_items")
    product = relationship("Product", back_populates="restock_order_items")

    __table_args__ = (
        Index('idx_order_id', 'order_id'),
        CheckConstraint('quantity_ordered > 0', name='check_ordered_quantity_positive'),
        CheckConstraint('quantity_delivered >= 0', name='check_delivered_quantity_positive'),
    )

    def __repr__(self):
        return f"<RestockOrderItem(order_item_id={self.order_item_id}, product_id={self.product_id}, quantity_ordered={self.quantity_ordered})>"


class SalesTransaction(Base):
    #SalesTransaction model - Records every sale transaction

    __tablename__ = 'sales_transactions'

    transaction_id = Column(Integer, primary_key=True, autoincrement=True)
    machine_id = Column(Integer, ForeignKey('vending_machines.machine_id', ondelete='CASCADE'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.product_id', ondelete='CASCADE'), nullable=False)
    quantity = Column(Integer, default=1)
    sale_price = Column(Numeric(10, 2), nullable=False)
    transaction_date = Column(DateTime, default=datetime.utcnow)
    payment_method = Column(String(50))

    # Relationships
    machine = relationship("VendingMachine", back_populates="sales_transactions")
    product = relationship("Product", back_populates="sales_transactions")

    __table_args__ = (
        Index('idx_machine_id', 'machine_id'),
        Index('idx_transaction_date', 'transaction_date'),
        CheckConstraint('quantity > 0', name='check_transaction_quantity_positive'),
    )

    def __repr__(self):
        return f"<SalesTransaction(transaction_id={self.transaction_id}, machine_id={self.machine_id}, quantity={self.quantity})>"


class StockAlert(Base):
    #StockAlert model - Tracks low stock alerts and system notifications

    __tablename__ = 'stock_alerts'

    alert_id = Column(Integer, primary_key=True, autoincrement=True)
    alert_type = Column(Enum(AlertType), nullable=False)
    machine_id = Column(Integer, ForeignKey('vending_machines.machine_id', ondelete='SET NULL'), nullable=True)
    product_id = Column(Integer, ForeignKey('products.product_id', ondelete='SET NULL'), nullable=True)
    alert_message = Column(Text)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    machine = relationship("VendingMachine", back_populates="stock_alerts")
    product = relationship("Product", back_populates="stock_alerts")

    __table_args__ = (
        Index('idx_alert_type', 'alert_type'),
        Index('idx_is_resolved', 'is_resolved'),
        Index('idx_created_at', 'created_at'),
    )

    def __repr__(self):
        return f"<StockAlert(alert_id={self.alert_id}, alert_type={self.alert_type}, is_resolved={self.is_resolved})>"


class User(Base):
    #User model - Tracks system users (technicians, managers, admins)

    __tablename__ = 'users'

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    full_name = Column(String(100))
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_role', 'role'),
        Index('idx_username', 'username'),
    )

    def __repr__(self):
        return f"<User(user_id={self.user_id}, username='{self.username}', role={self.role})>"

"""