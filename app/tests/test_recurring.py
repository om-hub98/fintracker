from datetime import date
from decimal import Decimal


def test_recurring_rules_lifecycle_and_materialization(client):
    headers = {"X-User-Id": "test-user-1"}

    # 1. Create a monthly Netflix recurring rule starting on the 1st of this month
    rule_payload = {
        "title": "Netflix Subscription",
        "merchant_name": "Netflix",
        "transaction_type": "expense",
        "amount": "15.99",
        "category_id": "cat-shopping",
        "frequency": "monthly",
        "day_of_period": 1,
        "start_date": "2026-11-01",
        "is_active": True,
    }
    create_res = client.post("/api/v1/recurring", json=rule_payload, headers=headers)
    assert create_res.status_code == 201
    rule_data = create_res.json()
    rule_id = rule_data["id"]
    assert rule_data["title"] == "Netflix Subscription"
    assert float(rule_data["amount"]) == 15.99

    # 2. Get upcoming bills
    upcoming_res = client.get("/api/v1/recurring/upcoming?days=60", headers=headers)
    assert upcoming_res.status_code == 200
    upcoming = upcoming_res.json()
    assert len(upcoming["items"]) >= 1

    # 3. Materialize due transactions (start_date is 2026-11-01, today is after that)
    mat_res1 = client.post("/api/v1/recurring/materialize", headers=headers)
    assert mat_res1.status_code == 200
    res1_data = mat_res1.json()
    assert res1_data["created_transactions_count"] >= 1

    # 4. Repeated materialization is idempotent (must create 0 new transactions)
    mat_res2 = client.post("/api/v1/recurring/materialize", headers=headers)
    assert mat_res2.status_code == 200
    res2_data = mat_res2.json()
    assert res2_data["created_transactions_count"] == 0

    # 5. User isolation: test-user-2 cannot read test-user-1's rule
    u2_res = client.get(f"/api/v1/recurring/{rule_id}", headers={"X-User-Id": "test-user-2"})
    assert u2_res.status_code == 404
