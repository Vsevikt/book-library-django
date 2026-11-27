from functools import wraps
from django.shortcuts import redirect


def jwt_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not getattr(request, "jwt_user_id", None):
            return redirect("login")

        return view_func(request, *args, **kwargs)

    return wrapper