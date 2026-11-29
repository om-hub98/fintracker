from decimal import Decimal


def test_cross_user_resource_isolation(client):
    user_a = {"X-User-Id": "user-alice"}
    user_b = {"X-User-Id": "user-bob"}

    # 1. User A creates a transaction
    tx_res = client.post(
        "/api/v1/transactions",
        json={
            "amount": "150.00",
            "currency": "USD",
            "transaction_type": "expense",
            "merchant_name": "Alice Exclusive Merchant",
            "status": "COMPLETED",
        },
        headers=user_a,
    )
    assert tx_res.status_code == 201
    tx_id = tx_res.json()["id"]

    # User B cannot read User A's transaction
    b_tx_res = client.get(f"/api/v1/transactions/{tx_id}", headers=user_b)
    assert b_tx_res.status_code == 404

    # User B list does not show User A's transaction
    b_list = client.get("/api/v1/transactions", headers=user_b)
    assert b_list.status_code == 200
    assert not any(t["id"] == tx_id for t in b_list.json())

    # 2. User A creates a budget
    b_res = client.put(
        "/api/v1/budgets/2026-11",
        json={"planned_income": "60000.00", "notes": "Alice Private Budget"},
        headers=user_a,
    )
    assert b_res.status_code == 200

    # User B cannot read User A's budget
    b_b_res = client.get("/api/v1/budgets/2026-11", headers=user_b)
    assert b_b_res.status_code == 404

    # 3. User A creates a goal
    goal_res = client.post(
        "/api/v1/goals",
        json={
            "title": "Alice Secret Trip",
            "goal_type": "sinking_fund",
            "period_type": "yearly",
            "target_amount": "20000.00",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
        },
        headers=user_a,
    )
    assert goal_res.status_code == 201
    goal_id = goal_res.json()["id"]

    # User B cannot read or contribute to User A's goal
    assert client.get(f"/api/v1/goals/{goal_id}", headers=user_b).status_code == 404
    assert client.get(f"/api/v1/goals/{goal_id}/progress", headers=user_b).status_code == 404
    assert (
        client.post(
            f"/api/v1/goals/{goal_id}/contributions",
            json={"amount": "500.00"},
            headers=user_b,
        ).status_code
        == 404
    )

    # 4. User A creates a recurring rule
    rule_res = client.post(
        "/api/v1/recurring",
        json={
            "title": "Alice Private Gym",
            "amount": "40.00",
            "frequency": "monthly",
            "day_of_period": 1,
            "start_date": "2026-01-01",
        },
        headers=user_a,
    )
    assert rule_res.status_code == 201
    rule_id = rule_res.json()["id"]

    # User B cannot read or delete User A's recurring rule
    assert client.get(f"/api/v1/recurring/{rule_id}", headers=user_b).status_code == 404
    assert client.delete(f"/api/v1/recurring/{rule_id}", headers=user_b).status_code == 404
