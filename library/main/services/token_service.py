import jwt

from datetime import datetime, timezone
from django.conf import settings
from django.contrib.auth.models import User


def create_access_token(user):
    payload = {
        "user_id": user.id,
        "type": "access",
        "exp": datetime.now(timezone.utc) + settings.ACCESS_TOKEN_LIFETIME,
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )


def create_refresh_token(user):
    payload = {
        "user_id": user.id,
        "type": "refresh",
        "exp": datetime.now(timezone.utc) + settings.REFRESH_TOKEN_LIFETIME,
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )


def verify_access_token(token):
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )

        if payload.get("type") != "access":
            return None

        User.objects.get(
            id=payload["user_id"],
            is_active=True,
        )

        return payload

    except (
        jwt.InvalidTokenError,
        User.DoesNotExist,
        KeyError,
        TypeError,
    ):
        return None


def refresh_access_token(refresh_token):
    try:
        payload = jwt.decode(
            refresh_token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )

        if payload.get("type") != "refresh":
            return None

        user = User.objects.get(
            id=payload["user_id"],
            is_active=True,
        )

        return create_access_token(user)

    except (
        jwt.InvalidTokenError,
        User.DoesNotExist,
        KeyError,
        TypeError,
    ):
        return None