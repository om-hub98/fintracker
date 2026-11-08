def test_assistant_chat_tool_dispatch(client):
    # Seed an expense
    client.post(
        "/api/v1/transactions",
        json={
            "amount": "85.00",
            "currency": "USD",
            "transaction_type": "expense",
            "status": "COMPLETED",
            "merchant_name": "Nike Store",
            "category_id": "cat-shopping",
        },
    )

    # 1. Ask about category spending
    res = client.post(
        "/api/v1/assistant/chat",
        json={"question": "How much did I spend on shopping this month?"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["tool_used"] == "get_category_breakdown"
    assert "Shopping" in data["answer"]
    assert "85.00" in data["answer"]

    # 2. Ask about largest expenses
    res2 = client.post(
        "/api/v1/assistant/chat",
        json={"question": "What were my largest purchases?"},
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["tool_used"] == "get_largest_transactions"
    assert "85.00" in data2["answer"]
