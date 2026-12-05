from django.db import transaction

from rest_framework import serializers

from apps.products.models import Product

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "unit_price", "quantity", "subtotal")
        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = (
            "id", "user", "status", "total_price", "shipping_address",
            "note", "items", "created_at", "updated_at",
        )
        read_only_fields = ("id", "user", "status", "total_price", "items", "created_at", "updated_at")


class CreateOrderSerializer(serializers.Serializer):
    """Creates an order from the user's current cart."""

    shipping_address = serializers.CharField(max_length=255)
    note = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs):
        request = self.context["request"]
        cart = getattr(request.user, "cart", None)
        if not cart or not cart.items.exists():
            raise serializers.ValidationError("Your cart is empty.")
        for item in cart.items.select_related("product"):
            if item.quantity > item.product.stock:
                raise serializers.ValidationError(
                    f"'{item.product.name}' only has {item.product.stock} unit(s) left in stock."
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        request = self.context["request"]
        cart = request.user.cart

        order = Order.objects.create(
            user=request.user,
            shipping_address=validated_data["shipping_address"],
            note=validated_data.get("note", ""),
        )

        # Lock each product row so two simultaneous checkouts can't both
        # oversell the same stock (no-op on SQLite, enforced on PostgreSQL).
        for item in cart.items.select_related("product"):
            product = Product.objects.select_for_update().get(pk=item.product_id)
            if item.quantity > product.stock:
                raise serializers.ValidationError(
                    f"'{product.name}' only has {product.stock} unit(s) left in stock."
                )
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                unit_price=product.price,
                quantity=item.quantity,
            )
            product.stock -= item.quantity
            product.save(update_fields=["stock"])

        order.recalculate_total()
        cart.items.all().delete()
        return order


class UpdateOrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ("status",)

    def validate_status(self, value):
        order = self.instance
        if not order.can_transition_to(value):
            raise serializers.ValidationError(
                f"Cannot move an order from '{order.status}' to '{value}'."
            )
        return value

    def update(self, instance, validated_data):
        new_status = validated_data["status"]
        if new_status == Order.Status.CANCELLED and instance.status != Order.Status.CANCELLED:
            # Restock items when an order is cancelled before shipping.
            for item in instance.items.select_related("product"):
                item.product.stock += item.quantity
                item.product.save(update_fields=["stock"])
        instance.status = new_status
        instance.save(update_fields=["status", "updated_at"])
        return instance
