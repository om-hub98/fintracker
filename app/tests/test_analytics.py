def test_spending_summary_and_category_breakdown(client):
    # Add an expense
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "60.00",
            "currency": "USD",
            "transaction_type": "expense",
            "status": "COMPLETED",
            "category_id": "cat-groceries",
            "merchant_name": "Trader Joe's",
        },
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
        },
    )

    # Test Summary
    summary_res = client.get("/api/v1/analytics/summary")
    assert summary_res.status_code == 200
    summary = summary_res.json()
    assert float(summary["total_expenses"]) >= 60.00
    assert float(summary["total_income"]) >= 500.00
    assert summary["transaction_count"] >= 2

    # Test Category Breakdown
    cat_res = client.get("/api/v1/analytics/categories")
    assert cat_res.status_code == 200
    cat_data = cat_res.json()
    assert len(cat_data["categories"]) >= 1
    groceries = next((c for c in cat_data["categories"] if c["category_name"] == "Groceries"), None)
    assert groceries is not None
    assert float(groceries["total_amount"]) == 60.00


def test_largest_expenses(client):
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "250.00",
            "currency": "USD",
            "transaction_type": "expense",
            "status": "COMPLETED",
            "merchant_name": "Best Buy",
        },
    )
    res = client.get("/api/v1/analytics/largest?limit=3")
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 1
    assert float(items[0]["amount"]) >= 250.00
