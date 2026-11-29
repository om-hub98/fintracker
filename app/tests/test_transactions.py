from decimal import Decimal


def test_create_and_list_transactions(client):
    # Create an expense
    tx_payload = {
        "amount": "45.50",
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Target Store",
        "category_id": "cat-shopping",
    }
    headers = {"X-User-Id": "test-user-1"}
    create_res = client.post("/api/v1/transactions", json=tx_payload, headers=headers)
    assert create_res.status_code == 201
    created_data = create_res.json()
    assert created_data["merchant_name"] == "Target Store"
    assert created_data["amount"] == "45.50"
    assert created_data["user_id"] == "test-user-1"

    # List transactions
    list_res = client.get("/api/v1/transactions", headers=headers)
    assert list_res.status_code == 200
    txs = list_res.json()
    assert len(txs) >= 1
    assert any(t["id"] == created_data["id"] for t in txs)


def test_user_data_isolation(client):
    # Create transaction for test-user-1
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "99.00",
            "currency": "USD",
            "transaction_type": "expense",
            "merchant_name": "User 1 Secret Purchase",
        },
        headers={"X-User-Id": "test-user-1"},
    )

    # Request as test-user-2 using X-User-Id header
    user2_res = client.get("/api/v1/transactions", headers={"X-User-Id": "test-user-2"})
    assert user2_res.status_code == 200
    user2_txs = user2_res.json()
    # test-user-2 should NOT see test-user-1's transactions
    assert not any(t["merchant_name"] == "User 1 Secret Purchase" for t in user2_txs)


def test_list_categories(client):
    res = client.get("/api/v1/transactions/categories")
    assert res.status_code == 200
    cats = res.json()
    assert len(cats) >= 3
    names = [c["name"] for c in cats]
    assert "Shopping" in names
    assert "Groceries" in names
