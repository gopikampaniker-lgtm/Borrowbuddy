# from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny,IsAuthenticated
from .serializers import *
from BorrowBudddy.models import Item
from rest_framework.viewsets import ModelViewSet
from datetime import date
# Create your views here.

# register lender and borrower
class RegisterView(APIView):
    permission_classes=[AllowAny]

    def post(self,request):
        serializer=Userserializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"msg":"Registration successful",
                             "data":serializer.data},status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)






# logout for all users

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.auth.delete()

        return Response(
            {"msg": "Logout successful"},
            status=status.HTTP_200_OK
        )



# profile view for users
class ProfileViewUpdate(RetrieveUpdateAPIView):
    serializer_class = Userserializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# add item by lender
class ItemViewSet(ModelViewSet):
    serializer_class = Itemserializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'lender':
            return Item.objects.filter(lender=self.request.user)

        return Item.objects.filter(is_available=True)

    def perform_create(self, serializer):
        serializer.save(lender=self.request.user)



# borrower can send request and lender can view that request

class BorrowRequestViewSet(ModelViewSet):
    serializer_class = BorrowRequestserializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'lender':
            return BorrowRequest.objects.filter(
                item__lender=self.request.user
            )

        return BorrowRequest.objects.filter(
            borrower=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(borrower=self.request.user)


# update request of borrower

class UpdateRequestStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        borrow_request = BorrowRequest.objects.get(id=id)

        if borrow_request.item.lender != request.user:
            return Response(
                {"msg": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        if borrow_request.status != 'pending':
            return Response(
                {"msg": "Only pending requests can be updated"},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_status = request.data.get('status')

        if new_status == 'approved':

            if not borrow_request.item.is_available:
                return Response(
                    {"msg": "Item is already borrowed"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            borrow_request.status = 'approved'
            borrow_request.item.is_available = False
            borrow_request.item.save()

        elif new_status == 'rejected':
            borrow_request.status = 'rejected'

        else:
            return Response(
                {"msg": "Invalid status"},
                status=status.HTTP_400_BAD_REQUEST
            )

        borrow_request.save()

        return Response({
            "msg": "Request status updated",
            "status": borrow_request.status
        })
    #cancel request
    # 
class CancelRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        borrow_request = BorrowRequest.objects.get(id=id)

        if borrow_request.borrower != request.user:
            return Response(
                {"msg": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        if borrow_request.status != 'pending':
            return Response(
                {"msg": "Only pending requests can be cancelled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        borrow_request.status = 'cancelled'
        borrow_request.save()

        return Response({
            "msg": "Request cancelled successfully",
            "status": borrow_request.status
        }) 



# list item when lender apporove the request

class BorrowedItemView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        borrowed_items = BorrowRequest.objects.filter(
            borrower=request.user,
            status='approved'
        )

        serializer = BorrowRequestserializer(borrowed_items, many=True)

        return Response(serializer.data)  


class BorrowerReturnRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):

        borrow_request = BorrowRequest.objects.get(id=id)

        if borrow_request.borrower != request.user:
            return Response(
                {"msg": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        if borrow_request.status != 'approved':
            return Response(
                {"msg": "Only approved items can be returned"},
                status=status.HTTP_400_BAD_REQUEST
            )

        borrow_request.status = 'return_requested'
        borrow_request.save()

        return Response({
            "msg": "Return request sent successfully",
            "status": borrow_request.status
        })      

    

class ReturnItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):

        borrow_request = BorrowRequest.objects.get(id=id)

        if borrow_request.item.lender != request.user:
            return Response(
                {"msg": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        if borrow_request.status != 'return_requested':
            return Response(
                {"msg": "Borrower has not requested item return"},
                status=status.HTTP_400_BAD_REQUEST
            )

        borrow_request.status = 'returned'
        borrow_request.save()

        borrow_request.item.is_available = True
        borrow_request.item.save()

        return Response({
            "msg": "Item returned successfully",
            "status": borrow_request.status
        })


class BorrowingHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = BorrowRequest.objects.filter(
            borrower=request.user,
            status='returned'
        )

        serializer = BorrowRequestserializer(history, many=True)

        return Response(serializer.data)





class LendingHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = BorrowRequest.objects.filter(
            item__lender=request.user,
            status='returned'
        )

        serializer = BorrowRequestserializer(history, many=True)

        return Response(serializer.data)    





    #payment


class PaymentViewSet(ModelViewSet):
    serializer_class = Paymentserializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'lender':
            return Payment.objects.filter(
                borrow_request__item__lender=self.request.user
            )

        return Payment.objects.filter(
            borrow_request__borrower=self.request.user
        )

    def perform_create(self, serializer):
        borrow_request = serializer.validated_data['borrow_request']

        if borrow_request.borrower != self.request.user:
            raise serializers.ValidationError(
                {"msg": "You can pay only for your own request"}
            )

        if borrow_request.status != 'approved':
            raise serializers.ValidationError(
                {"msg": "Payment is allowed only for approved requests"}
            )

        if Payment.objects.filter(borrow_request=borrow_request).exists():
            raise serializers.ValidationError(
                {"msg": "Payment already exists for this request"}
            )

        serializer.save(amount=borrow_request.total_amount)






class PaymentStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):

        payment = Payment.objects.get(id=id)

        if payment.borrow_request.item.lender != request.user:
            return Response(
                {"msg": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        if payment.payment_status != 'pending':
            return Response(
                {"msg": "Payment status already updated"},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_status = request.data.get('payment_status')

        if new_status not in ['success', 'failed']:
            return Response(
                {"msg": "Invalid payment status"},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment.payment_status = new_status
        payment.save()

        return Response({
            "msg": "Payment status updated successfully",
            "payment_status": payment.payment_status
        })



class OverdueItemsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.user_type == 'borrower':
            overdue_items = BorrowRequest.objects.filter(
                borrower=request.user,
                status='approved',
                end_date__lt=date.today()
            )

        else:
            overdue_items = BorrowRequest.objects.filter(
                item__lender=request.user,
                status='approved',
                end_date__lt=date.today()
            )

        serializer = BorrowRequestserializer(
            overdue_items, many=True
        )

        return Response(serializer.data)    





class UpdateItemAvailabilityView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):

        try:
            item = Item.objects.get(id=id)
        except Item.DoesNotExist:
            return Response(
                {"msg": "Item not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if item.lender != request.user:
            return Response(
                {"msg": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        if BorrowRequest.objects.filter(
            item=item,
            status__in=['approved', 'return_requested']
        ).exists():
            return Response(
                {"msg": "Item is currently borrowed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        item.is_available = request.data.get('is_available')
        item.save()

        return Response({
            "msg": "Item availability updated",
            "is_available": item.is_available
        })    