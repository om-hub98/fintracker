def test_assistant_chat_tool_dispatch(client):
    headers = {"X-User-Id": "test-user-1"}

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
        headers=headers,
    )

    # 1. Ask about category spending
    res = client.post(
        "/api/v1/assistant/chat",
        json={"question": "How much did I spend on shopping this month?"},
        headers=headers,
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
        headers=headers,
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["tool_used"] == "get_largest_transactions"
    assert "85.00" in data2["answer"]

    # 3. Ask about budget status
    res3 = client.post(
        "/api/v1/assistant/chat",
        json={"question": "Which category will blow my budget?"},
        headers=headers,
    )
    assert res3.status_code == 200
    assert res3.json()["tool_used"] == "get_budget_status"

    # 4. Ask about goal progress
    res4 = client.post(
        "/api/v1/assistant/chat",
        json={"question": "Am I on track for my savings goal?"},
        headers=headers,
    )
    assert res4.status_code == 200
    assert res4.json()["tool_used"] == "get_goal_progress"

    # 5. Ask about month-end forecast
    res5 = client.post(
        "/api/v1/assistant/chat",
        json={"question": "How much will I save this month?"},
        headers=headers,
    )
    assert res5.status_code == 200
    assert res5.json()["tool_used"] == "get_month_end_forecast"

    # 6. Ask about upcoming bills
    res6 = client.post(
        "/api/v1/assistant/chat",
        json={"question": "What bills are due in the next two weeks?"},
        headers=headers,
    )
    assert res6.status_code == 200
    assert res6.json()["tool_used"] == "get_upcoming_bills"
