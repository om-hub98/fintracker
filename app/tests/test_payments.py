def test_paypal_order_creation_and_capture_idempotency(client):
    # 1. Create order
    create_res = client.post(
        "/api/v1/payments/orders",
        json={"amount": "35.00", "currency": "USD", "description": "Test PayPal Order"},
    )
    assert create_res.status_code == 201
    order_data = create_res.json()
    assert "order_id" in order_data
    assert order_data["status"] in ("CREATED", "COMPLETED")
    order_id = order_data["order_id"]

    # 2. Capture order
    capture_res = client.post(f"/api/v1/payments/orders/{order_id}/capture")
    assert capture_res.status_code == 200
    capture_data = capture_res.json()
    assert capture_data["order_id"] == order_id
    assert "capture_id" in capture_data
    first_tx_id = capture_data["transaction_id"]

    # 3. Repeat capture (Idempotency check)
    repeat_res = client.post(f"/api/v1/payments/orders/{order_id}/capture")
    assert repeat_res.status_code == 200
    repeat_data = repeat_res.json()
    # Must return the SAME transaction ID, not duplicate records
    assert repeat_data["transaction_id"] == first_tx_id
    assert repeat_data["capture_id"] == capture_data["capture_id"]
