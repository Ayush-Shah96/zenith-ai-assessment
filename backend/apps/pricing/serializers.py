from rest_framework import serializers

from .models import Price, PriceHistory


class PriceHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceHistory
        fields = '__all__'


class PriceSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    history = PriceHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Price
        fields = '__all__'
        read_only_fields = [
            'created_at',
            'updated_at',
            'history',
            'product_name',
            'product_sku',
            'created_by',
            'approved_by',
        ]

    def validate(self, attrs):
        if attrs.get('minimum_quantity') is not None and attrs.get('maximum_quantity') is not None:
            if attrs['maximum_quantity'] < attrs['minimum_quantity']:
                raise serializers.ValidationError(
                    {'maximum_quantity': 'Maximum quantity cannot be less than minimum quantity.'}
                )
        if attrs.get('valid_until') is not None and attrs.get('valid_from') is not None:
            if attrs['valid_until'] < attrs['valid_from']:
                raise serializers.ValidationError(
                    {'valid_until': 'Valid-until date cannot be before valid-from date.'}
                )
        return attrs
