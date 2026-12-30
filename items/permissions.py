from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsItemOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.seller_id == request.user.id