import time
from typing import Dict, Any, Optional
import httpx
from app.core.config import settings
from app.core.logging import logger


class PayPalClient:
    """
    PayPal REST API client for Sandbox integration.
    Handles OAuth 2.0 token management and HTTP communication.
    """

    def __init__(self):
        self.base_url = settings.PAYPAL_BASE_URL.rstrip("/")
        self.client_id = settings.PAYPAL_CLIENT_ID
        self.client_secret = settings.PAYPAL_CLIENT_SECRET
        self._access_token: Optional[str] = None
        self._token_expires_at: float = 0

    @property
    def is_configured(self) -> bool:
        return bool(
            self.client_id
            and self.client_secret
            and "replace" not in self.client_id
            and "placeholder" not in self.client_id
        )

    async def get_access_token(self) -> str:
        """Retrieves and caches OAuth access token using PayPal Client Credentials."""
        if not self.is_configured:
            # Simulated token in development sandbox mode
            return "mock_sandbox_access_token"

        now = time.time()
        if self._access_token and now < self._token_expires_at - 60:
            return self._access_token

        url = f"{self.base_url}/v1/oauth2/token"
        headers = {"Accept": "application/json", "Accept-Language": "en_US"}
        data = {"grant_type": "client_credentials"}

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                url,
                data=data,
                headers=headers,
                auth=(self.client_id, self.client_secret),
            )
            response.raise_for_status()
            res_json = response.json()
            self._access_token = res_json["access_token"]
            expires_in = res_json.get("expires_in", 32400)
            self._token_expires_at = now + expires_in
            return self._access_token

    async def create_order(
        self,
        amount: str,
        currency: str = "USD",
        description: str = "FinTracker Payment",
        return_url: str = "http://localhost:3000/checkout/success",
        cancel_url: str = "http://localhost:3000/checkout/cancel",
    ) -> Dict[str, Any]:
        """Creates an order via PayPal Orders V2 API."""
        if not self.is_configured:
            # Deterministic mock response for local testing without active PayPal credentials
            import uuid
            mock_order_id = f"ORDER-{uuid.uuid4().hex[:12].upper()}"
            return {
                "id": mock_order_id,
                "status": "CREATED",
                "links": [
                    {
                        "href": f"https://www.sandbox.paypal.com/checkoutnow?token={mock_order_id}",
                        "rel": "approve",
                        "method": "GET",
                    }
                ],
            }

        token = await self.get_access_token()
        url = f"{self.base_url}/v2/checkout/orders"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        }
        payload = {
            "intent": "CAPTURE",
            "purchase_units": [
                {
                    "description": description,
                    "amount": {
                        "currency_code": currency.upper(),
                        "value": str(amount),
                    },
                }
            ],
            "application_context": {
                "return_url": return_url,
                "cancel_url": cancel_url,
                "user_action": "PAY_NOW",
            },
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()

    async def capture_order(self, order_id: str) -> Dict[str, Any]:
        """Captures an approved PayPal order via Orders V2 API."""
        if not self.is_configured:
            import uuid
            mock_capture_id = f"CAP-{uuid.uuid4().hex[:12].upper()}"
            return {
                "id": order_id,
                "status": "COMPLETED",
                "purchase_units": [
                    {
                        "payments": {
                            "captures": [
                                {
                                    "id": mock_capture_id,
                                    "status": "COMPLETED",
                                    "amount": {"currency_code": "USD", "value": "25.00"},
                                }
                            ]
                        }
                    }
                ],
            }

        token = await self.get_access_token()
        url = f"{self.base_url}/v2/checkout/orders/{order_id}/capture"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(url, headers=headers)
            response.raise_for_status()
            return response.json()


paypal_client = PayPalClient()
