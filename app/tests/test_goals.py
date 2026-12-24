from datetime import date
from app.domain.enums import PeriodType
from app.domain.periods import Period


def test_goals_lifecycle_and_progress(client):
    headers = {"X-User-Id": "test-user-1"}
    today = date.today()
    year_period = Period.for_date(PeriodType.YEARLY, today)
    month_period = Period.for_date(PeriodType.MONTHLY, today)

    # 1. Create a sinking fund goal
    sink_res = client.post(
        "/api/v1/goals",
        json={
            "title": "Emergency Fund",
            "goal_type": "sinking_fund",
            "period_type": "yearly",
            "target_amount": "50000.00",
            "start_date": year_period.start.isoformat(),
            "end_date": year_period.end.isoformat(),
            "notes": "Rainy day stash",
        },
        headers=headers,
    )
    assert sink_res.status_code == 201
    sink_data = sink_res.json()
    goal_id = sink_data["id"]
    assert sink_data["title"] == "Emergency Fund"
    assert sink_data["goal_type"] == "sinking_fund"

    # 2. Add contributions to the sinking fund
    c1 = client.post(
        f"/api/v1/goals/{goal_id}/contributions",
        json={"amount": "15000.00", "note": "Bonus deposit"},
        headers=headers,
    )
    assert c1.status_code == 201

    c2 = client.post(
        f"/api/v1/goals/{goal_id}/contributions",
        json={"amount": "10000.00", "note": "Monthly savings"},
        headers=headers,
    )
    assert c2.status_code == 201

    # 3. Check progress
    prog_res = client.get(f"/api/v1/goals/{goal_id}/progress", headers=headers)
    assert prog_res.status_code == 200
    prog = prog_res.json()
    assert float(prog["target"]) == 50000.00
    assert float(prog["current"]) == 25000.00
    assert prog["percent"] == 50.0

    # 4. Create spending cap goal
    cap_res = client.post(
        "/api/v1/goals",
        json={
            "title": "Dining Spend Cap",
            "goal_type": "spending_cap",
            "period_type": "monthly",
            "target_amount": "8000.00",
            "category_id": "cat-shopping",
            "start_date": month_period.start.isoformat(),
            "end_date": month_period.end.isoformat(),
        },
        headers=headers,
    )
    assert cap_res.status_code == 201
    cap_id = cap_res.json()["id"]

    # Add transaction in that category
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "2000.00",
            "currency": "USD",
            "transaction_type": "expense",
            "category_id": "cat-shopping",
            "transaction_date": f"{month_period.start.isoformat()}T12:00:00Z",
            "status": "COMPLETED",
        },
        headers=headers,
    )

    cap_prog = client.get(f"/api/v1/goals/{cap_id}/progress", headers=headers)
    assert cap_prog.status_code == 200
    assert float(cap_prog.json()["current"]) == 2000.00

    # 5. List all active progress
    all_prog = client.get("/api/v1/goals/progress", headers=headers)
    assert all_prog.status_code == 200
    assert len(all_prog.json()) >= 2

    # 6. User isolation: test-user-2 cannot read test-user-1's goal
    u2_res = client.get(f"/api/v1/goals/{goal_id}", headers={"X-User-Id": "test-user-2"})
    assert u2_res.status_code == 404
