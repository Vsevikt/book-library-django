from django.conf import settings


from .services.token_service import (
    refresh_access_token,
    verify_access_token,
)


class RefreshAccessTokenMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        refreshed_token = None

        access_token = request.COOKIES.get("access_token")
        refresh_token = request.COOKIES.get("refresh_token")

        payload = verify_access_token(access_token) if access_token else None

        if payload is None and refresh_token:
            refreshed_token = refresh_access_token(refresh_token)

            if refreshed_token:
                request.COOKIES["access_token"] = refreshed_token
                payload = verify_access_token(refreshed_token)

        request.jwt_user_id = payload["user_id"] if payload else None

        response = self.get_response(request)

        if refreshed_token:
            response.set_cookie(
                "access_token",
                refreshed_token,
                httponly=True,
                secure=not settings.DEBUG,
                samesite="Lax",
                max_age=int(settings.ACCESS_TOKEN_LIFETIME.total_seconds()),
                path="/",
            )

        return response