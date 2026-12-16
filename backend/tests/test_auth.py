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

    # Uppercase email login works via normalization
    upper_login = client.post("/api/auth/login", json={"email": "HR@ONBOARDPILOT.COM", "password": "Admin@123"})
    assert upper_login.status_code == 200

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


def test_public_registration_restricts_hr_admin(client, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("HR_INVITE_CODE", "SECRET-HR-2026")
    get_settings.cache_clear()

    # Attempt to register as hr_admin without/with wrong invite code must be rejected
    bad = client.post(
        "/api/auth/register",
        json={
            "email": "attacker@onboardpilot.com",
            "full_name": "Attacker",
            "password": "Password@123",
            "role": "hr_admin",
            "hr_invite_code": "WRONG-CODE",
        },
    )
    assert bad.status_code == 403

    # HR Admin registration with valid invite code succeeds
    hr_ok = client.post(
        "/api/auth/register",
        json={
            "email": "new.hr@onboardpilot.com",
            "full_name": "New HR Admin",
            "password": "Password@123",
            "role": "hr_admin",
            "hr_invite_code": "SECRET-HR-2026",
        },
    )
    assert hr_ok.status_code == 201
    assert hr_ok.json()["user"]["role"] == "hr_admin"
    assert client.get("/api/approvals", headers={"Authorization": f"Bearer {hr_ok.json()['access_token']}"}).status_code == 200

    # Public employee registration succeeds and assigns employee role + linked employee_id
    ok = client.post(
        "/api/auth/register",
        json={
            "email": "new.emp@onboardpilot.com",
            "full_name": "New Employee",
            "password": "Password@123",
            "role": "employee",
        },
    )
    assert ok.status_code == 201
    assert ok.json()["user"]["role"] == "employee"
    assert ok.json()["user"]["employee_id"] is not None
