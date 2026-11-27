from accounts.models import UserAccount


def get_or_create_account(user):
    account, _ = UserAccount.objects.get_or_create(user=user)
    return account


def set_user_role(user, role):
    account = get_or_create_account(user)
    account.role = role
    account.save(update_fields=["role"])
    return account


def is_admin(user):
    if not user or not user.is_authenticated:
        return False

    account = getattr(user, "account", None)

    return bool(
        user.is_superuser
        or (account and account.is_admin)
    )


def is_librarian(user):
    if not user or not user.is_authenticated:
        return False

    account = getattr(user, "account", None)

    return bool(
        is_admin(user)
        or (account and account.is_librarian)
    )
