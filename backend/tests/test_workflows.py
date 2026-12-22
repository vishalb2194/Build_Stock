def login(c,email="admin@buildstock.demo"):
    r=c.post("/auth/login",json={"username":email,"password":"ChangeMe123!"})
    assert r.status_code==200
    return {"Authorization":"Bearer "+r.json()["access_token"]}
def test_health(client): assert client.get("/health").json()["status"]=="ok"
def test_dashboard_and_login(client):
    h=login(client);d=client.get("/dashboard",headers=h)
    assert d.status_code==200 and d.json()["material_count"]==5 and d.json()["inventory_value"]>0
def test_grn_stock(client):
    h=login(client);rows=client.get("/stock",headers=h).json()
    assert next(x for x in rows if x["code"]=="CEM-OPC53")["quantity"]==295
def test_requisition_approval_and_issue(client):
    h=login(client);m=client.get("/materials",headers=h).json();s=client.get("/stores",headers=h).json()
    cement=next(x for x in m if x["code"]=="CEM-OPC53")
    r=client.post("/requisitions",headers=h,json={"number":"REQ-T-1","store_id":s[0]["id"],"purpose":"Slab casting","required_date":"2026-12-30","items":[{"material_id":cement["id"],"quantity":20}]})
    assert r.status_code==200;rid=r.json()["id"]
    assert client.post(f"/requisitions/{rid}/approve",headers=h).status_code==200
    assert client.post(f"/requisitions/{rid}/issue",headers=h).status_code==200
    row=next(x for x in client.get("/stock",headers=h).json() if x["code"]=="CEM-OPC53")
    assert row["quantity"]==275
def test_negative_stock_blocked(client):
    h=login(client);m=client.get("/materials",headers=h).json();s=client.get("/stores",headers=h).json()
    steel=next(x for x in m if x["code"]=="STL-012")
    r=client.post("/adjustments",headers=h,json={"store_id":s[1]["id"],"material_id":steel["id"],"quantity_delta":-999999,"reason":"Verify negative stock block"})
    assert r.status_code==409
def test_transfer_lifecycle(client):
    h=login(client);m=client.get("/materials",headers=h).json();s=client.get("/stores",headers=h).json()
    cement=next(x for x in m if x["code"]=="CEM-OPC53")
    r=client.post("/transfers",headers=h,json={"number":"TR-T-1","source_store_id":s[0]["id"],"destination_store_id":s[1]["id"],"items":[{"material_id":cement["id"],"quantity":10}]})
    assert r.status_code==200;tid=r.json()["id"]
    assert client.post(f"/transfers/{tid}/dispatch",headers=h).status_code==200
    assert client.post(f"/transfers/{tid}/receive",headers=h).status_code==200
    row=next(x for x in client.get("/stock",headers=h).json() if x["code"]=="CEM-OPC53" and x["store_id"]==s[1]["id"])
    assert row["quantity"]==10
