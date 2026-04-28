import json
from unittest.mock import patch

import stripe
from django.test import TestCase, override_settings

from .services import PaymentService


class StripeWebhookViewTests(TestCase):
    webhook_url = "/api/v1/orders/payments/webhook/"

    @override_settings(STRIPE_WEBHOOK_SECRET="")
    def test_returns_500_when_webhook_secret_is_missing(self):
        response = self.client.post(
            self.webhook_url,
            data=json.dumps({"id": "evt_missing_secret"}),
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=fake",
        )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["error"], "Webhook not configured")

    @override_settings(STRIPE_WEBHOOK_SECRET="whsec_test")
    @patch("orders.views.stripe.Webhook.construct_event")
    def test_returns_400_on_invalid_signature(self, mock_construct_event):
        mock_construct_event.side_effect = stripe.error.SignatureVerificationError(
            "invalid signature",
            "t=1,v1=fake",
        )

        response = self.client.post(
            self.webhook_url,
            data=json.dumps({"id": "evt_bad_sig"}),
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=fake",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "Invalid signature")

    @override_settings(STRIPE_WEBHOOK_SECRET="whsec_test")
    @patch("orders.views.PaymentService.handle_webhook_event")
    @patch("orders.views.stripe.Webhook.construct_event")
    def test_dispatches_event_data_to_payment_service(
        self,
        mock_construct_event,
        mock_handle_webhook_event,
    ):
        mock_construct_event.return_value = {
            "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_123", "metadata": {"order_id": "order-1"}}},
        }
        mock_handle_webhook_event.return_value = {"status": "success"}

        response = self.client.post(
            self.webhook_url,
            data=json.dumps({"id": "evt_ok"}),
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=valid",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "success"})
        mock_handle_webhook_event.assert_called_once_with(
            event_type="payment_intent.succeeded",
            event_data={"id": "pi_123", "metadata": {"order_id": "order-1"}},
        )


class PaymentServiceWebhookPayloadTests(TestCase):
    def test_payment_intent_succeeded_without_metadata_returns_error(self):
        thin_payload = {"id": "pi_thin_only"}

        result = PaymentService._handle_payment_succeeded(thin_payload)

        self.assertEqual(result["status"], "error")
        self.assertEqual(result["message"], "No order_id in metadata")
