from .database import init_db,SessionLocal
from .models import *
from .security import hash_password
from .services import post_grn
def seed():
    init_db();db=SessionLocal()
    try:
        if db.query(User).count(): print("Seed skipped: users already exist");return
        users=[User(name="BuildStock Admin",email="admin@buildstock.demo",password_hash=hash_password("ChangeMe123!"),role="ADMIN"),
        User(name="Project Manager",email="manager@buildstock.demo",password_hash=hash_password("ChangeMe123!"),role="MANAGER"),
        User(name="Site Storekeeper",email="storekeeper@buildstock.demo",password_hash=hash_password("ChangeMe123!"),role="STOREKEEPER"),
        User(name="Site Engineer",email="engineer@buildstock.demo",password_hash=hash_password("ChangeMe123!"),role="ENGINEER")]
        db.add_all(users);db.flush()
        stores=[Store(code="ST-01",name="Main Site Store",location="Material yard"),Store(code="ST-02",name="Tower A Store",location="Tower A"),Store(code="ST-03",name="Finishing Store",location="Finishing block")]
        mats=[Material(code="CEM-OPC53",name="OPC Cement 53 Grade",category="Cement",specification="50 kg bag",base_unit="bag",reorder_level=100),
        Material(code="STL-012",name="TMT Steel 12 mm",category="Steel",specification="Fe 500D",base_unit="kg",reorder_level=1000),
        Material(code="SND-MSAND",name="M-Sand",category="Aggregates",specification="Zone II",base_unit="brass",reorder_level=20),
        Material(code="BRK-RED",name="Red Clay Bricks",category="Masonry",specification="Standard",base_unit="nos",reorder_level=2000),
        Material(code="CHM-WP",name="Waterproofing Compound",category="Chemicals",specification="20 L drum",base_unit="litre",reorder_level=40)]
        supplier=Supplier(name="Shree Building Materials",contact="+91 98765 43210",gstin="27ABCDE1234F1Z5",email="sales@example.demo")
        db.add_all(stores+mats+[supplier]);db.flush()
        po=PurchaseOrder(number="PO-2026-0001",supplier_id=supplier.id,created_by=users[0].id)
        po.items=[PurchaseOrderItem(material_id=mats[0].id,quantity=500,unit_rate=390),PurchaseOrderItem(material_id=mats[1].id,quantity=5000,unit_rate=68)]
        db.add(po);db.flush()
        grn=GRN(number="GRN-2026-0001",po_id=po.id,store_id=stores[0].id,supplier_invoice="INV-DEMO-1001",vehicle_no="MH12AB1234",created_by=users[2].id)
        grn.items=[GRNItem(po_item_id=po.items[0].id,delivered_qty=300,accepted_qty=295,rejected_qty=5,rejection_reason="Torn/wet bags",unit_rate=390),
                   GRNItem(po_item_id=po.items[1].id,delivered_qty=2500,accepted_qty=2500,rejected_qty=0,unit_rate=68)]
        db.add(grn);db.commit();post_grn(db,grn,users[2].id)
        print("BuildStock demo data created.")
    finally: db.close()
if __name__=="__main__": seed()
