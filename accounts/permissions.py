from rest_framework.permissions import BasePermission

from .models import Profile


def has_role(user, role):
    return user.is_authenticated and hasattr(user, "profile") and user.profile.role == role


class IsBuyer(BasePermission):
    message = "Only buyers can do this."

    def has_permission(self, request, view):
        return has_role(request.user, Profile.Role.BUYER)


class IsSeller(BasePermission):
    message = "Only sellers can do this."

    def has_permission(self, request, view):
        return has_role(request.user, Profile.Role.SELLER)