from fastapi import HTTPException
from sqlalchemy import select
from .models import StockBalance,StockLedger,AuditLog,PurchaseOrder

def audit(db,uid,action,entity,eid,detail=""):
    db.add(AuditLog(user_id=uid,action=action,entity=entity,entity_id=eid,detail=detail))
def balance(db,sid,mid):
    row=db.scalar(select(StockBalance).where(StockBalance.store_id==sid,StockBalance.material_id==mid).with_for_update())
    if row is None:
        row=StockBalance(store_id=sid,material_id=mid,quantity=0,average_rate=0);db.add(row);db.flush()
    return row
def movement(db,uid,sid,mid,qty_in=0,qty_out=0,rate=0,kind="",reference="",note=""):
    if qty_in<0 or qty_out<0 or (qty_in and qty_out): raise HTTPException(422,"Invalid stock movement")
    row=balance(db,sid,mid)
    if qty_out>row.quantity+1e-9: raise HTTPException(409,f"Insufficient stock. Available: {row.quantity}")
    if qty_in:
        row.average_rate=(row.quantity*row.average_rate+qty_in*rate)/(row.quantity+qty_in)
        row.quantity+=qty_in
    else: row.quantity-=qty_out
    db.add(StockLedger(transaction_type=kind,reference=reference,store_id=sid,material_id=mid,
        quantity_in=qty_in,quantity_out=qty_out,unit_rate=rate,balance_after=row.quantity,note=note,created_by=uid))
    return row
def post_grn(db,grn,uid):
    if grn.status!="DRAFT": raise HTTPException(409,"GRN already posted")
    po=db.get(PurchaseOrder,grn.po_id)
    if not po: raise HTTPException(404,"PO not found")
    for item in grn.items:
        if abs(item.delivered_qty-item.accepted_qty-item.rejected_qty)>.0001: raise HTTPException(422,"Delivered must equal accepted plus rejected")
        line=next((x for x in po.items if x.id==item.po_item_id),None)
        if not line: raise HTTPException(422,"GRN item does not belong to PO")
        if line.received_qty+item.delivered_qty>line.quantity+.0001: raise HTTPException(422,"Receipt exceeds PO balance")
        if item.accepted_qty: movement(db,uid,grn.store_id,line.material_id,qty_in=item.accepted_qty,rate=item.unit_rate,kind="GRN_RECEIPT",reference=grn.number,note="Accepted receipt")
        line.received_qty+=item.delivered_qty
    grn.status="POSTED"
    if all(x.received_qty>=x.quantity-.0001 for x in po.items): po.status="CLOSED"
    audit(db,uid,"POST","GRN",grn.id,grn.number);db.commit()
def issue_requisition(db,req,uid):
    if req.status!="APPROVED": raise HTTPException(409,"Only approved requisitions can be issued")
    if any(x.issued_qty for x in req.items): raise HTTPException(409,"Requisition already issued")
    for x in req.items:
        movement(db,uid,req.store_id,x.material_id,qty_out=x.quantity,kind="MATERIAL_ISSUE",reference=req.number,note=req.purpose)
        x.issued_qty=x.quantity
    req.status="ISSUED";audit(db,uid,"ISSUE","REQUISITION",req.id,req.number);db.commit()
def dispatch_transfer(db,t,uid):
    if t.status!="DRAFT": raise HTTPException(409,"Transfer is not draft")
    for x in t.items: movement(db,uid,t.source_store_id,x.material_id,qty_out=x.quantity,kind="TRANSFER_OUT",reference=t.number,note="Transfer dispatch")
    t.status="IN_TRANSIT";audit(db,uid,"DISPATCH","TRANSFER",t.id,t.number);db.commit()
def receive_transfer(db,t,uid):
    if t.status!="IN_TRANSIT": raise HTTPException(409,"Transfer is not in transit")
    for x in t.items: movement(db,uid,t.destination_store_id,x.material_id,qty_in=x.quantity,kind="TRANSFER_IN",reference=t.number,note="Transfer receipt")
    t.status="RECEIVED";audit(db,uid,"RECEIVE","TRANSFER",t.id,t.number);db.commit()
