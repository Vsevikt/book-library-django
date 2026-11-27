from django.contrib.auth.models import User
from django.db import transaction

from accounts.models import UserAccount, ReaderProfile


def get_users():
    return User.objects.select_related("account").all()


def get_user(user_id):
    return (
        User.objects
        .select_related("account")
        .filter(id=user_id)
        .first()
    )


def get_readers():
    return (
        ReaderProfile.objects
        .select_related("user", "user__account")
        .filter(user__account__role=UserAccount.Role.READER)
    )


def get_current_user(request):
    user_id = getattr(request, "jwt_user_id", None)

    if not user_id:
        return None

    user = get_user(user_id)

    if user and user.is_active:
        return user

    return None


def get_user_context(request):
    current_user = get_current_user(request)

    account = None

    if current_user:
        try:
            account = current_user.account
        except UserAccount.DoesNotExist:
            pass

    return {
        "current_user": current_user,
        "is_librarian": (
            account.is_librarian
            if account else False
        ),
    }


def get_reader_context(reader_guid):
    reader = (
        ReaderProfile.objects
        .select_related("user", "user__account")
        .filter(user__account__guid=reader_guid)
        .first()
    )

    if reader is None:
        return {"error": "Reader not found."}

    loans = reader.loans_v2.select_related("book").order_by("-date_taken")

    active_loans = loans.filter(date_returned__isnull=True)

    return {
        "reader": reader,
        "loans": loans,
        "active_loans": active_loans,
        "total_fines": sum(loan.fine_amount for loan in loans),
    }


def create_reader(username, email, password, phone_number):
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
    )

    UserAccount.objects.create(
        user=user,
        role=UserAccount.Role.READER,
    )

    ReaderProfile.objects.create(
        user=user,
        phone_number=phone_number,
    )

    return user


def make_librarian(user_id):
    user = get_user(user_id)

    if user is None:
        return False

    user.account.role = UserAccount.Role.LIBRARIAN
    user.account.save()

    return True


def make_reader(user_id):
    user = get_user(user_id)

    if user is None:
        return False

    user.account.role = UserAccount.Role.READER
    user.account.save()

    return True