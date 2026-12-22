from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Boolean, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
def utcnow(): return datetime.now(timezone.utc)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    email:Mapped[str]=mapped_column(String(180),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(255))
    role:Mapped[str]=mapped_column(String(30),default="ENGINEER")
    active:Mapped[bool]=mapped_column(Boolean,default=True)
class Store(Base):
    __tablename__="stores"
    id:Mapped[int]=mapped_column(primary_key=True)
    code:Mapped[str]=mapped_column(String(30),unique=True)
    name:Mapped[str]=mapped_column(String(120))
    location:Mapped[str]=mapped_column(String(180),default="")
    active:Mapped[bool]=mapped_column(Boolean,default=True)
class Material(Base):
    __tablename__="materials"
    id:Mapped[int]=mapped_column(primary_key=True)
    code:Mapped[str]=mapped_column(String(40),unique=True,index=True)
    name:Mapped[str]=mapped_column(String(160))
    category:Mapped[str]=mapped_column(String(80))
    specification:Mapped[str]=mapped_column(String(180),default="")
    base_unit:Mapped[str]=mapped_column(String(20))
    reorder_level:Mapped[float]=mapped_column(Float,default=0)
    active:Mapped[bool]=mapped_column(Boolean,default=True)
class Supplier(Base):
    __tablename__="suppliers"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(160))
    contact:Mapped[str]=mapped_column(String(80),default="")
    gstin:Mapped[str]=mapped_column(String(20),default="")
    email:Mapped[str]=mapped_column(String(180),default="")
    active:Mapped[bool]=mapped_column(Boolean,default=True)
class PurchaseOrder(Base):
    __tablename__="purchase_orders"
    id:Mapped[int]=mapped_column(primary_key=True)
    number:Mapped[str]=mapped_column(String(40),unique=True)
    supplier_id:Mapped[int]=mapped_column(ForeignKey("suppliers.id"))
    status:Mapped[str]=mapped_column(String(20),default="OPEN")
    created_by:Mapped[int]=mapped_column(ForeignKey("users.id"))
    supplier=relationship("Supplier")
    items=relationship("PurchaseOrderItem",cascade="all, delete-orphan")
class PurchaseOrderItem(Base):
    __tablename__="purchase_order_items"
    id:Mapped[int]=mapped_column(primary_key=True)
    po_id:Mapped[int]=mapped_column(ForeignKey("purchase_orders.id"))
    material_id:Mapped[int]=mapped_column(ForeignKey("materials.id"))
    quantity:Mapped[float]=mapped_column(Float)
    unit_rate:Mapped[float]=mapped_column(Float)
    received_qty:Mapped[float]=mapped_column(Float,default=0)
    material=relationship("Material")
class GRN(Base):
    __tablename__="grns"
    id:Mapped[int]=mapped_column(primary_key=True)
    number:Mapped[str]=mapped_column(String(40),unique=True)
    po_id:Mapped[int]=mapped_column(ForeignKey("purchase_orders.id"))
    store_id:Mapped[int]=mapped_column(ForeignKey("stores.id"))
    supplier_invoice:Mapped[str]=mapped_column(String(80))
    vehicle_no:Mapped[str]=mapped_column(String(40),default="")
    status:Mapped[str]=mapped_column(String(20),default="DRAFT")
    created_by:Mapped[int]=mapped_column(ForeignKey("users.id"))
    items=relationship("GRNItem",cascade="all, delete-orphan")
class GRNItem(Base):
    __tablename__="grn_items"
    id:Mapped[int]=mapped_column(primary_key=True)
    grn_id:Mapped[int]=mapped_column(ForeignKey("grns.id"))
    po_item_id:Mapped[int]=mapped_column(ForeignKey("purchase_order_items.id"))
    delivered_qty:Mapped[float]=mapped_column(Float)
    accepted_qty:Mapped[float]=mapped_column(Float)
    rejected_qty:Mapped[float]=mapped_column(Float)
    rejection_reason:Mapped[str]=mapped_column(String(240),default="")
    unit_rate:Mapped[float]=mapped_column(Float)
class Requisition(Base):
    __tablename__="requisitions"
    id:Mapped[int]=mapped_column(primary_key=True)
    number:Mapped[str]=mapped_column(String(40),unique=True)
    store_id:Mapped[int]=mapped_column(ForeignKey("stores.id"))
    requested_by:Mapped[int]=mapped_column(ForeignKey("users.id"))
    purpose:Mapped[str]=mapped_column(String(240))
    required_date:Mapped[str]=mapped_column(String(20),default="")
    status:Mapped[str]=mapped_column(String(20),default="PENDING")
    approved_by:Mapped[int|None]=mapped_column(ForeignKey("users.id"),nullable=True)
    items=relationship("RequisitionItem",cascade="all, delete-orphan")
class RequisitionItem(Base):
    __tablename__="requisition_items"
    id:Mapped[int]=mapped_column(primary_key=True)
    requisition_id:Mapped[int]=mapped_column(ForeignKey("requisitions.id"))
    material_id:Mapped[int]=mapped_column(ForeignKey("materials.id"))
    quantity:Mapped[float]=mapped_column(Float)
    issued_qty:Mapped[float]=mapped_column(Float,default=0)
    material=relationship("Material")
class StockBalance(Base):
    __tablename__="stock_balances"
    __table_args__=(UniqueConstraint("store_id","material_id",name="uq_store_material"),)
    id:Mapped[int]=mapped_column(primary_key=True)
    store_id:Mapped[int]=mapped_column(ForeignKey("stores.id"))
    material_id:Mapped[int]=mapped_column(ForeignKey("materials.id"))
    quantity:Mapped[float]=mapped_column(Float,default=0)
    average_rate:Mapped[float]=mapped_column(Float,default=0)
    material=relationship("Material"); store=relationship("Store")
class StockLedger(Base):
    __tablename__="stock_ledger"
    id:Mapped[int]=mapped_column(primary_key=True)
    transaction_type:Mapped[str]=mapped_column(String(30))
    reference:Mapped[str]=mapped_column(String(50),index=True)
    store_id:Mapped[int]=mapped_column(ForeignKey("stores.id"))
    material_id:Mapped[int]=mapped_column(ForeignKey("materials.id"))
    quantity_in:Mapped[float]=mapped_column(Float,default=0)
    quantity_out:Mapped[float]=mapped_column(Float,default=0)
    unit_rate:Mapped[float]=mapped_column(Float,default=0)
    balance_after:Mapped[float]=mapped_column(Float)
    note:Mapped[str]=mapped_column(String(240),default="")
    created_by:Mapped[int]=mapped_column(ForeignKey("users.id"))
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class Transfer(Base):
    __tablename__="transfers"
    id:Mapped[int]=mapped_column(primary_key=True)
    number:Mapped[str]=mapped_column(String(40),unique=True)
    source_store_id:Mapped[int]=mapped_column(ForeignKey("stores.id"))
    destination_store_id:Mapped[int]=mapped_column(ForeignKey("stores.id"))
    status:Mapped[str]=mapped_column(String(20),default="DRAFT")
    created_by:Mapped[int]=mapped_column(ForeignKey("users.id"))
    items=relationship("TransferItem",cascade="all, delete-orphan")
class TransferItem(Base):
    __tablename__="transfer_items"
    id:Mapped[int]=mapped_column(primary_key=True)
    transfer_id:Mapped[int]=mapped_column(ForeignKey("transfers.id"))
    material_id:Mapped[int]=mapped_column(ForeignKey("materials.id"))
    quantity:Mapped[float]=mapped_column(Float)
class AuditLog(Base):
    __tablename__="audit_logs"
    id:Mapped[int]=mapped_column(primary_key=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"))
    action:Mapped[str]=mapped_column(String(80))
    entity:Mapped[str]=mapped_column(String(80))
    entity_id:Mapped[int]=mapped_column(Integer)
    detail:Mapped[str]=mapped_column(Text,default="")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
