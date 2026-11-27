from accounts.services.user_service import get_user_context


def user_context(request):
    return get_user_context(request)