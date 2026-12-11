"""
URL configuration for Borrowbuddy project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from BorrowBudddy.views import *
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers  import DefaultRouter

router=DefaultRouter()
router.register('items',ItemViewSet,basename='items')
router.register('borrowrequest',BorrowRequestViewSet,basename='request')
router.register('payment', PaymentViewSet, basename='payment')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register',RegisterView.as_view(),name='register'),
    path('token',obtain_auth_token),
    path('logout',LogoutView.as_view()),
    path('profile',ProfileViewUpdate.as_view()),
    path('updaterequest/<int:id>/',UpdateRequestStatusView.as_view()),
    path('cancelrequest/<int:id>/',CancelRequestView.as_view()),
    path('borroweditems',BorrowedItemView.as_view()),
    path('borrowereturn/<int:id>/', BorrowerReturnRequestView.as_view()),
    path('returnitem/<int:id>/', ReturnItemView.as_view()),
    path('borrowinghistory', BorrowingHistoryView.as_view()),
    path('lendinghistory/', LendingHistoryView.as_view()),
    path('paymentstatus/<int:id>/', PaymentStatusUpdateView.as_view()),
    path('overdueitems/', OverdueItemsView.as_view()),
    path('updateavailability/<int:id>/', UpdateItemAvailabilityView.as_view()),

]+router.urls
