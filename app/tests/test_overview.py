def test_overview_and_forecast_endpoints(client):
    headers = {"X-User-Id": "test-user-1"}

    # Add transaction
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "120.00",
            "currency": "USD",
            "transaction_type": "expense",
            "category_id": "cat-groceries",
            "status": "COMPLETED",
        },
        headers=headers,
    )

    # 1. Test Overview aggregate endpoint
    res = client.get("/api/v1/overview?period=monthly", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "period" in data
    assert "summary" in data
    assert "top_categories" in data
    assert "forecast" in data
    assert "upcoming_bills" in data
    assert float(data["summary"]["total_expenses"]) >= 120.00

    # 2. Test Forecast endpoint
    f_res = client.get("/api/v1/forecast/month-end", headers=headers)
    assert f_res.status_code == 200
    f_data = f_res.json()
    assert "projected_expense" in f_data
    assert "projected_income" in f_data
    assert "assumptions" in f_data

    # 3. User isolation
    u2_res = client.get("/api/v1/overview?period=monthly", headers={"X-User-Id": "test-user-2"})
    assert u2_res.status_code == 200
    u2_data = u2_res.json()
    # test-user-2 has no transactions, total expenses should be 0
    assert float(u2_data["summary"]["total_expenses"]) == 0.00
