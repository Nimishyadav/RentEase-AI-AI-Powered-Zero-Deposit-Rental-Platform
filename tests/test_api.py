def test_health(client):
    response=client.get("/api/health")
    assert response.status_code==200 and response.json()["status"]=="ok"

def test_property_search_and_detail(client):
    items=client.get("/api/properties",params={"city":"Bengaluru","max_rent":33000}).json()
    assert len(items)==2
    assert client.get("/api/properties/1").json()["title"]=="The Azure Loft"
    assert client.get("/api/properties/999").status_code==404

def test_calculator_endpoint_validation(client):
    response=client.post("/api/calculator",json={"monthly_rent":12000,"monthly_contribution":1000,"duration_months":6})
    assert response.status_code==200 and response.json()["estimated_refund"]==3000
    assert client.post("/api/calculator",json={"monthly_rent":0,"monthly_contribution":1,"duration_months":6}).status_code==422

def test_dashboards_and_moveout(client):
    assert client.get("/api/tenant/dashboard").json()["agreement"]["status"]=="Active"
    assert client.get("/api/landlord/dashboard").json()["active_tenants"]==1
    made=client.post("/api/move-outs",json={"agreement_id":1,"requested_date":"2026-07-01"})
    assert made.status_code==201 and made.json()["simulation"] is True
