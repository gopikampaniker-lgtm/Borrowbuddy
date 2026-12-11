
from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):

    def has_object_permission(self, request, view, obj):

        if hasattr(obj, 'user'):
            return request.user == obj.user

        if hasattr(obj, 'owner'):
            return request.user == obj.owner

        return request.user == obj
        

class IsBorrower(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.user_type == 'borrower'
        )


class IsLender(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.user_type == 'lender'
        )
