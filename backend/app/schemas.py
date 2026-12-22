from pydantic import BaseModel,Field
class LoginIn(BaseModel):
    username:str
    password:str
class MaterialIn(BaseModel):
    code:str=Field(min_length=2); name:str=Field(min_length=2); category:str
    specification:str=""; base_unit:str; reorder_level:float=Field(default=0,ge=0)
class SupplierIn(BaseModel):
    name:str; contact:str=""; gstin:str=""; email:str=""
class StoreIn(BaseModel):
    code:str; name:str; location:str=""
class POItemIn(BaseModel):
    material_id:int; quantity:float=Field(gt=0); unit_rate:float=Field(ge=0)
class POIn(BaseModel):
    number:str; supplier_id:int; items:list[POItemIn]=Field(min_length=1)
class GRNItemIn(BaseModel):
    po_item_id:int; delivered_qty:float=Field(gt=0); accepted_qty:float=Field(ge=0)
    rejected_qty:float=Field(ge=0); rejection_reason:str=""; unit_rate:float=Field(ge=0)
class GRNIn(BaseModel):
    number:str; po_id:int; store_id:int; supplier_invoice:str; vehicle_no:str=""
    items:list[GRNItemIn]=Field(min_length=1)
class ReqItemIn(BaseModel):
    material_id:int; quantity:float=Field(gt=0)
class RequisitionIn(BaseModel):
    number:str; store_id:int; purpose:str; required_date:str=""
    items:list[ReqItemIn]=Field(min_length=1)
class TransferItemIn(BaseModel):
    material_id:int; quantity:float=Field(gt=0)
class TransferIn(BaseModel):
    number:str; source_store_id:int; destination_store_id:int; items:list[TransferItemIn]=Field(min_length=1)
class AdjustmentIn(BaseModel):
    store_id:int; material_id:int; quantity_delta:float; reason:str=Field(min_length=5); reference:str=""
