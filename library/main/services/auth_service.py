from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.conf import settings
from django.db import transaction

from ..forms import RegisterForm, LoginForm, style_form_fields
from .token_service import create_access_token, create_refresh_token
from .group_service import add_user_to_readers_group
from accounts.services.services import set_user_role
from accounts.models import UserAccount
from accounts.models import ReaderProfile


@transaction.atomic
def register_user(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["email"],
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )

            ReaderProfile.objects.create(
                user=user,
                phone_number=form.cleaned_data["phone_number"],
            )

            add_user_to_readers_group(user)
            set_user_role(user, UserAccount.Role.READER)

            return redirect("login")

    else:
        form = RegisterForm()

    style_form_fields(form)

    return render(
        request,
        "main/register.html",
        {"form": form},
    )



def login_user(request):
    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["email"].strip().lower(),
                password=form.cleaned_data["password"],
            )

            if user is not None and user.is_active:
                access_token = create_access_token(user)
                refresh_token = create_refresh_token(user)

                response = redirect("home")

                response.set_cookie(
                    "access_token",
                    access_token,
                    httponly=True,
                    secure=not settings.DEBUG,
                    samesite="Lax",
                    max_age=int(
                        settings.ACCESS_TOKEN_LIFETIME.total_seconds()
                    ),
                    path="/",
                )

                response.set_cookie(
                    "refresh_token",
                    refresh_token,
                    httponly=True,
                    secure=not settings.DEBUG,
                    samesite="Lax",
                    max_age=int(
                        settings.REFRESH_TOKEN_LIFETIME.total_seconds()
                    ),
                    path="/",
                )

                return response

            form.add_error(
                None,
                "Incorrect email or password."
            )

    else:
        form = LoginForm()

    style_form_fields(form)

    return render(
        request,
        "main/login.html",
        {"form": form},
    )


def logout_user(request):
    response = redirect("home")

    response.delete_cookie(
        "access_token",
        path="/",
        samesite="Lax",
    )

    response.delete_cookie(
        "refresh_token",
        path="/",
        samesite="Lax",
    )

    return response
