from fastapi import FastAPI,Depends,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select,func
from .database import get_db,init_db
from .models import *
from .schemas import *
from .security import current_user,require_roles,verify_password,create_token
from .services import *
app=FastAPI(title="BuildStock API",version="1.0.0",description="Project-scoped construction material inventory MVP")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.on_event("startup")
def startup(): init_db()
@app.get("/health")
def health(): return {"status":"ok","service":"BuildStock"}
@app.post("/auth/login")
def login(d:LoginIn,db:Session=Depends(get_db)):
    u=db.scalar(select(User).where(User.email==d.username.lower()))
    if not u or not verify_password(d.password,u.password_hash): raise HTTPException(401,"Incorrect username or password")
    return {"access_token":create_token(u),"token_type":"bearer","name":u.name,"role":u.role}
@app.get("/me")
def me(u:User=Depends(current_user)): return {"id":u.id,"name":u.name,"email":u.email,"role":u.role}
@app.get("/stores")
def stores(db:Session=Depends(get_db),u:User=Depends(current_user)):
    return db.scalars(select(Store).where(Store.active==True).order_by(Store.name)).all()
@app.post("/stores")
def add_store(d:StoreIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER"))):
    if db.scalar(select(Store).where(Store.code==d.code)): raise HTTPException(409,"Store code exists")
    x=Store(**d.model_dump());db.add(x);db.commit();db.refresh(x);return x
@app.get("/materials")
def materials(db:Session=Depends(get_db),u:User=Depends(current_user)):
    return db.scalars(select(Material).where(Material.active==True).order_by(Material.name)).all()
@app.post("/materials")
def add_material(d:MaterialIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER"))):
    if db.scalar(select(Material).where(Material.code==d.code)): raise HTTPException(409,"Material code exists")
    x=Material(**d.model_dump());db.add(x);db.commit();db.refresh(x);return x
@app.get("/suppliers")
def suppliers(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.scalars(select(Supplier)).all()
@app.post("/suppliers")
def add_supplier(d:SupplierIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","PURCHASE"))):
    x=Supplier(**d.model_dump());db.add(x);db.commit();db.refresh(x);return x
@app.post("/purchase-orders")
def add_po(d:POIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","PURCHASE"))):
    if db.scalar(select(PurchaseOrder).where(PurchaseOrder.number==d.number)): raise HTTPException(409,"PO number exists")
    if not db.get(Supplier,d.supplier_id): raise HTTPException(404,"Supplier not found")
    po=PurchaseOrder(number=d.number,supplier_id=d.supplier_id,created_by=u.id)
    for i in d.items:
        if not db.get(Material,i.material_id): raise HTTPException(404,"Material not found")
        po.items.append(PurchaseOrderItem(**i.model_dump()))
    db.add(po);db.commit();db.refresh(po);return {"id":po.id,"number":po.number,"status":po.status}
@app.get("/purchase-orders")
def list_po(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.scalars(select(PurchaseOrder).order_by(PurchaseOrder.id.desc())).all()
@app.post("/grns")
def add_grn(d:GRNIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","STOREKEEPER"))):
    if db.scalar(select(GRN).where(GRN.number==d.number)): raise HTTPException(409,"GRN number exists")
    if not db.get(PurchaseOrder,d.po_id) or not db.get(Store,d.store_id): raise HTTPException(404,"PO or store not found")
    g=GRN(number=d.number,po_id=d.po_id,store_id=d.store_id,supplier_invoice=d.supplier_invoice,vehicle_no=d.vehicle_no,created_by=u.id)
    for i in d.items:
        if abs(i.delivered_qty-i.accepted_qty-i.rejected_qty)>.0001: raise HTTPException(422,"Delivered must equal accepted plus rejected")
        g.items.append(GRNItem(**i.model_dump()))
    db.add(g);db.commit();db.refresh(g);return {"id":g.id,"number":g.number,"status":g.status}
@app.get("/grns")
def list_grn(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.scalars(select(GRN).order_by(GRN.id.desc())).all()
@app.post("/grns/{gid}/post")
def post_grn_api(gid:int,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","STOREKEEPER"))):
    g=db.get(GRN,gid)
    if not g: raise HTTPException(404,"GRN not found")
    post_grn(db,g,u.id);return {"status":"POSTED","number":g.number}
@app.post("/requisitions")
def add_req(d:RequisitionIn,db:Session=Depends(get_db),u:User=Depends(current_user)):
    if db.scalar(select(Requisition).where(Requisition.number==d.number)): raise HTTPException(409,"Requisition number exists")
    if not db.get(Store,d.store_id): raise HTTPException(404,"Store not found")
    r=Requisition(number=d.number,store_id=d.store_id,requested_by=u.id,purpose=d.purpose,required_date=d.required_date)
    for i in d.items:
        if not db.get(Material,i.material_id): raise HTTPException(404,"Material not found")
        r.items.append(RequisitionItem(**i.model_dump()))
    db.add(r);db.commit();db.refresh(r);return {"id":r.id,"number":r.number,"status":r.status}
@app.get("/requisitions")
def list_req(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.scalars(select(Requisition).order_by(Requisition.id.desc())).all()
@app.post("/requisitions/{rid}/approve")
def approve(rid:int,approved:bool=True,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER"))):
    r=db.get(Requisition,rid)
    if not r: raise HTTPException(404,"Requisition not found")
    if r.status!="PENDING": raise HTTPException(409,"Requisition not pending")
    r.status="APPROVED" if approved else "REJECTED";r.approved_by=u.id
    audit(db,u.id,"APPROVE" if approved else "REJECT","REQUISITION",r.id,r.number);db.commit()
    return {"number":r.number,"status":r.status}
@app.post("/requisitions/{rid}/issue")
def issue(rid:int,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","STOREKEEPER"))):
    r=db.get(Requisition,rid)
    if not r: raise HTTPException(404,"Requisition not found")
    issue_requisition(db,r,u.id);return {"number":r.number,"status":r.status}
@app.post("/transfers")
def add_transfer(d:TransferIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","STOREKEEPER"))):
    if d.source_store_id==d.destination_store_id: raise HTTPException(422,"Stores must differ")
    if not db.get(Store,d.source_store_id) or not db.get(Store,d.destination_store_id): raise HTTPException(404,"Store not found")
    if db.scalar(select(Transfer).where(Transfer.number==d.number)): raise HTTPException(409,"Transfer number exists")
    t=Transfer(number=d.number,source_store_id=d.source_store_id,destination_store_id=d.destination_store_id,created_by=u.id)
    for i in d.items:
        if not db.get(Material,i.material_id): raise HTTPException(404,"Material not found")
        t.items.append(TransferItem(**i.model_dump()))
    db.add(t);db.commit();db.refresh(t);return {"id":t.id,"number":t.number,"status":t.status}
@app.get("/transfers")
def list_transfer(db:Session=Depends(get_db),u:User=Depends(current_user)): return db.scalars(select(Transfer).order_by(Transfer.id.desc())).all()
@app.post("/transfers/{tid}/dispatch")
def dispatch(tid:int,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","STOREKEEPER"))):
    t=db.get(Transfer,tid)
    if not t: raise HTTPException(404,"Transfer not found")
    dispatch_transfer(db,t,u.id);return {"number":t.number,"status":t.status}
@app.post("/transfers/{tid}/receive")
def receive(tid:int,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER","STOREKEEPER"))):
    t=db.get(Transfer,tid)
    if not t: raise HTTPException(404,"Transfer not found")
    receive_transfer(db,t,u.id);return {"number":t.number,"status":t.status}
@app.get("/stock")
def stock(db:Session=Depends(get_db),u:User=Depends(current_user)):
    rows=db.scalars(select(StockBalance).order_by(StockBalance.store_id,StockBalance.material_id)).all()
    return [{"store_id":x.store_id,"store":x.store.name,"material_id":x.material_id,"material":x.material.name,"code":x.material.code,"unit":x.material.base_unit,"quantity":x.quantity,"average_rate":x.average_rate,"value":round(x.quantity*x.average_rate,2),"low_stock":x.quantity<=x.material.reorder_level} for x in rows]
@app.get("/ledger")
def ledger(db:Session=Depends(get_db),u:User=Depends(current_user)):
    rows=db.scalars(select(StockLedger).order_by(StockLedger.id.desc()).limit(500)).all()
    return [{"id":x.id,"type":x.transaction_type,"reference":x.reference,"store_id":x.store_id,"material_id":x.material_id,"material":x.material.name,"in":x.quantity_in,"out":x.quantity_out,"balance":x.balance_after,"unit_rate":x.unit_rate,"created_at":x.created_at} for x in rows]
@app.post("/adjustments")
def adjust(d:AdjustmentIn,db:Session=Depends(get_db),u:User=Depends(require_roles("ADMIN","MANAGER"))):
    if not db.get(Store,d.store_id) or not db.get(Material,d.material_id): raise HTTPException(404,"Store or material not found")
    if abs(d.quantity_delta)<.0001: raise HTTPException(422,"Adjustment cannot be zero")
    if d.quantity_delta>0: movement(db,u.id,d.store_id,d.material_id,qty_in=d.quantity_delta,kind="STOCK_ADJUSTMENT",reference=d.reference or "ADJ",note=d.reason)
    else: movement(db,u.id,d.store_id,d.material_id,qty_out=abs(d.quantity_delta),kind="STOCK_ADJUSTMENT",reference=d.reference or "ADJ",note=d.reason)
    audit(db,u.id,"ADJUST","STOCK",d.material_id,d.reason);db.commit();return {"status":"POSTED"}
@app.get("/dashboard")
def dashboard(db:Session=Depends(get_db),u:User=Depends(current_user)):
    rows=db.scalars(select(StockBalance)).all()
    low=[{"material":x.material.name,"store":x.store.name,"quantity":x.quantity,"unit":x.material.base_unit,"reorder_level":x.material.reorder_level} for x in rows if x.quantity<=x.material.reorder_level]
    return {"material_count":db.scalar(select(func.count(Material.id))) or 0,"store_count":db.scalar(select(func.count(Store.id))) or 0,"inventory_value":round(sum(x.quantity*x.average_rate for x in rows),2),"low_stock_count":len(low),"pending_requisitions":db.scalar(select(func.count(Requisition.id)).where(Requisition.status=="PENDING")) or 0,"open_purchase_orders":db.scalar(select(func.count(PurchaseOrder.id)).where(PurchaseOrder.status=="OPEN")) or 0,"low_stock":low}
