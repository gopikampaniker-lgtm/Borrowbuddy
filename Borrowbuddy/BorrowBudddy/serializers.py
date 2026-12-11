from rest_framework import serializers
from .models import *


class Userserializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,required=False)

    class Meta:
        model=User
        fields=["id","email","username","password","phone","address","user_type"]
        read_only_fields=["id"]

    
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)





class Itemserializer(serializers.ModelSerializer):
    is_available = serializers.BooleanField(default=True)
    class Meta:
        model = Item
        fields = '__all__'    
        read_only_fields=['lender']


class BorrowRequestserializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowRequest
        fields = '__all__'
        read_only_fields = ['borrower', 'status', 'request_date', 'total_amount']








class Paymentserializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = [
            'amount',
            'payment_status',
            'payment_date'
        ]