"""Shared context helpers for pages authenticated with the project's JWT cookies."""

from django.contrib.auth.models import User

from .token_service import verify_access_token


def get_current_user(request):
    token = request.COOKIES.get("access_token")
    payload = verify_access_token(token) if token else None
    if not payload:
        return None
    return User.objects.filter(id=payload["user_id"], is_active=True).first()
