def test_scenario_1_onboarding_workflow(client):
    login = client.post("/api/auth/login", json={"email": "hr@onboardpilot.com", "password": "Admin@123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post(
        "/api/agents/orchestrate",
        json={
            "request_type": "onboarding_setup",
            "employee_id": 1,
            "message": "Create onboarding plan for Software Engineer",
        },
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["verification_status"] == "verified"
    assert "SupervisorAgent" in data["agents_invoked"]
    assert "ProfileAgent" in data["agents_invoked"]
    assert "TaskAgent" in data["agents_invoked"]
    assert "TrainingAgent" in data["agents_invoked"]
    assert "VerifierAgent" in data["agents_invoked"]
    assert len(data["result"]["onboarding_plan"]["milestones_30"]) > 0


def test_scenario_2_policy_rag_workflow(client):
    login = client.post("/api/auth/login", json={"email": "alex@onboardpilot.com", "password": "Employee@123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post("/api/policies/ask", json={"question": "What is the annual leave policy?"}, headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["verified"] is True
    assert "PolicyRAGAgent" in data["agents_invoked"]
    assert "VerifierAgent" in data["agents_invoked"]
    assert len(data["references"]) > 0
    assert "20 days" in data["answer"] or "annual leave" in data["answer"].lower()


def test_scenario_4_weekly_checkin_workflow(client):
    login = client.post("/api/auth/login", json={"email": "alex@onboardpilot.com", "password": "Employee@123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post(
        "/api/checkins",
        json={
            "week_number": 1,
            "mood_score": 4,
            "accomplishments": "Completed local dev setup and first PR",
            "challenges": "Need VPN access for staging",
            "support_needed": "IT ticket approval",
        },
        headers=headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["ai_summary"] is not None
    assert data["follow_up_actions"] is not None
