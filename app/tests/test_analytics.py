from decimal import Decimal


def test_spending_summary_and_category_breakdown(client):
    headers = {"X-User-Id": "test-user-1"}

    # Add an expense in USD (base currency of test-user-1 is USD in tests)
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "60.00",
            "currency": "USD",
            "transaction_type": "expense",
            "status": "COMPLETED",
            "category_id": "cat-groceries",
            "merchant_name": "Trader Joe's",
            "transaction_date": "2026-11-05T10:00:00Z",
        },
        headers=headers,
    )
    # Add an income
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "500.00",
            "currency": "USD",
            "transaction_type": "income",
            "status": "COMPLETED",
            "category_id": "cat-income",
            "merchant_name": "Freelance Client",
            "transaction_date": "2026-11-01T10:00:00Z",
        },
        headers=headers,
    )

    # Test Summary with period
    summary_res = client.get("/api/v1/analytics/summary?period=monthly&anchor=2026-11-15", headers=headers)
    assert summary_res.status_code == 200
    summary = summary_res.json()
    assert float(summary["total_expenses"]) >= 60.00
    assert float(summary["total_income"]) >= 500.00
    assert summary["net_savings"] is not None
    assert summary["savings_rate"] is not None
    # Savings rate: (500 - 60) / 500 = 88.0%
    assert summary["savings_rate"] == 88.0

    # Test Category Breakdown
    cat_res = client.get("/api/v1/analytics/categories?period=monthly&anchor=2026-11-15", headers=headers)
    assert cat_res.status_code == 200
    cat_data = cat_res.json()
    assert len(cat_data["categories"]) >= 1
    groceries = next((c for c in cat_data["categories"] if c["category_name"] == "Groceries"), None)
    assert groceries is not None
    assert float(groceries["total_amount"]) == 60.00


def test_largest_expenses(client):
    headers = {"X-User-Id": "test-user-1"}
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "250.00",
            "currency": "USD",
            "transaction_type": "expense",
            "status": "COMPLETED",
            "merchant_name": "Best Buy",
            "transaction_date": "2026-11-12T15:00:00Z",
        },
        headers=headers,
    )
    res = client.get("/api/v1/analytics/largest?limit=3", headers=headers)
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 1
    assert float(items[0]["amount"]) >= 250.00


def test_trends_and_period_comparison(client):
    headers = {"X-User-Id": "test-user-1"}

    # Trends
    trends_res = client.get("/api/v1/analytics/trends?months=3&anchor=2026-11-15", headers=headers)
    assert trends_res.status_code == 200
    t_data = trends_res.json()
    assert len(t_data["trends"]) == 3

    # Compare periods
    comp_res = client.get("/api/v1/analytics/compare?period=monthly&anchor=2026-11-15", headers=headers)
    assert comp_res.status_code == 200
    comp_data = comp_res.json()
    assert "income_delta" in comp_data
    assert "expense_delta" in comp_data
    assert "category_deltas" in comp_data
