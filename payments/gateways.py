import uuid

from django.conf import settings


class MockPaymentGateway:
    provider = "MOCK"

    def create_transaction_id(self):
        return f"mock-{uuid.uuid4().hex}"

    def verify_transaction(self, payment):
        return (
            settings.MOCK_PAYMENT_AUTO_APPROVE
            and payment.status == payment.Status.PENDING
            and payment.transaction_id.startswith("mock-")
        )
