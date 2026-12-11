def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_hr_login_and_me(client):
    res = client.post("/api/auth/login", json={"email": "hr@onboardpilot.com", "password": "Admin@123"})
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["role"] == "hr_admin"

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {data['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "hr@onboardpilot.com"


def test_employee_login_and_rbac(client):
    res = client.post("/api/auth/login", json={"email": "alex@onboardpilot.com", "password": "Employee@123"})
    assert res.status_code == 200
    token = res.json()["access_token"]

    # Employee cannot access HR approvals endpoint
    approvals = client.get("/api/approvals", headers={"Authorization": f"Bearer {token}"})
    assert approvals.status_code == 403
