# Data model

Core entities: users, stores, materials, suppliers, purchase_orders, purchase_order_items, grns, grn_items, requisitions, requisition_items, stock_balances, stock_ledger, transfers, transfer_items, audit_logs.

```mermaid
erDiagram
  STORE ||--o{ STOCK_BALANCE : holds
  MATERIAL ||--o{ STOCK_BALANCE : quantified
  STORE ||--o{ STOCK_LEDGER : records
  MATERIAL ||--o{ STOCK_LEDGER : moved
  SUPPLIER ||--o{ PURCHASE_ORDER : receives
  PURCHASE_ORDER ||--o{ PURCHASE_ORDER_ITEM : contains
  PURCHASE_ORDER ||--o{ GRN : fulfilled_by
  GRN ||--o{ GRN_ITEM : contains
  REQUISITION ||--o{ REQUISITION_ITEM : contains
  TRANSFER ||--o{ TRANSFER_ITEM : contains
  USER ||--o{ AUDIT_LOG : performs
```

Stock balance is unique by store and material. Stock ledger is the movement history; balance is a projection. Material and document codes are unique. GRN delivered quantity must equal accepted plus rejected. Only accepted quantity posts to usable stock. Negative stock is blocked.
