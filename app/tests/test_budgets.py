from decimal import Decimal


def test_budget_crud_and_status(client):
    headers = {"X-User-Id": "test-user-1"}

    # 1. Create / Replace budget for 2026-11
    budget_payload = {
        "planned_income": "80000.00",
        "savings_target": "25000.00",
        "notes": "November Budget Plan",
        "items": [
            {"category_id": "cat-shopping", "amount": "5000.00", "rollover": False},
            {"category_id": "cat-groceries", "amount": "10000.00", "rollover": False},
        ],
    }
    put_res = client.put("/api/v1/budgets/2026-11", json=budget_payload, headers=headers)
    assert put_res.status_code == 200
    b_data = put_res.json()
    assert b_data["period_start"] == "2026-11-01"
    assert float(b_data["planned_income"]) == 80000.00
    assert len(b_data["items"]) == 2

    # 2. Get the budget
    get_res = client.get("/api/v1/budgets/2026-11", headers=headers)
    assert get_res.status_code == 200
    assert len(get_res.json()["items"]) == 2

    # 3. Add transactions in November 2026
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "4500.00",
            "currency": "USD",
            "transaction_type": "expense",
            "category_id": "cat-shopping",
            "transaction_date": "2026-11-10T12:00:00Z",
            "status": "COMPLETED",
        },
        headers=headers,
    )
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "80000.00",
            "currency": "USD",
            "transaction_type": "income",
            "category_id": "cat-income",
            "transaction_date": "2026-11-01T09:00:00Z",
            "status": "COMPLETED",
        },
        headers=headers,
    )

    # 4. Check budget status
    status_res = client.get("/api/v1/budgets/2026-11/status", headers=headers)
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert float(status_data["total_budgeted"]) == 15000.00
    assert float(status_data["actual_income"]) == 80000.00
    shopping_status = next(i for i in status_data["items"] if i["category_id"] == "cat-shopping")
    assert float(shopping_status["spent"]) == 4500.00
    # 4500 / 5000 = 90% => status is 'warning' (80-100%)
    assert shopping_status["status"] == "warning"

    # 5. Copy budget from 2026-11 to 2026-12
    copy_res = client.post("/api/v1/budgets/2026-12/copy-from/2026-11", headers=headers)
    assert copy_res.status_code == 200
    copy_data = copy_res.json()
    assert copy_data["period_start"] == "2026-12-01"
    assert len(copy_data["items"]) == 2

    # 6. Delete December budget
    del_res = client.delete("/api/v1/budgets/2026-12", headers=headers)
    assert del_res.status_code == 204

    # 7. Check user isolation: test-user-2 cannot read test-user-1's budget
    user2_res = client.get("/api/v1/budgets/2026-11", headers={"X-User-Id": "test-user-2"})
    assert user2_res.status_code == 404
