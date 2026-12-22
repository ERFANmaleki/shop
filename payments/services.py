from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError

from orders.models import Order

from .gateways import MockPaymentGateway
from .models import Payment


gateway = MockPaymentGateway()


@transaction.atomic
def initiate_payment(user, order_id):
    order = Order.objects.select_for_update().filter(
        pk=order_id,
        user=user,
    ).first()
    if order is None:
        raise NotFound("Order not found.")
    if order.status != Order.Status.PENDING:
        raise ValidationError({"order": "Only pending orders can be paid."})

    payment = Payment.objects.select_for_update().filter(order=order).first()
    created = payment is None
    if payment is None:
        payment = Payment.objects.create(
            order=order,
            amount=order.total,
            transaction_id=gateway.create_transaction_id(),
        )
    elif payment.status == Payment.Status.FAILED:
        payment.status = Payment.Status.PENDING
        payment.amount = order.total
        payment.transaction_id = gateway.create_transaction_id()
        payment.paid_at = None
        payment.save(
            update_fields=["status", "amount", "transaction_id", "paid_at"]
        )
    return payment, created


@transaction.atomic
def verify_payment(user, payment_id):
    payment_ref = Payment.objects.filter(
        pk=payment_id,
        order__user=user,
    ).values("order_id").first()
    if payment_ref is None:
        raise NotFound("Payment not found.")

    order = Order.objects.select_for_update().get(pk=payment_ref["order_id"])
    payment = Payment.objects.select_for_update().get(pk=payment_id)
    if payment.status == Payment.Status.SUCCEEDED:
        return payment
    if order.status != Order.Status.PENDING:
        raise ValidationError({"order": "This order is not awaiting payment."})
    if payment.status != Payment.Status.PENDING:
        raise ValidationError({"payment": "This payment cannot be verified."})
    if not gateway.verify_transaction(payment):
        payment.status = Payment.Status.FAILED
        payment.save(update_fields=["status"])
        return payment

    payment.status = Payment.Status.SUCCEEDED
    payment.paid_at = timezone.now()
    payment.save(update_fields=["status", "paid_at"])
    order.status = Order.Status.PAID
    order.save(update_fields=["status", "updated_at"])
    return payment
