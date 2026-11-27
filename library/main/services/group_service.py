from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from main.models import Book
from main.models import Loan


def add_user_to_readers_group(user):
    readers_group, created = Group.objects.get_or_create(
        name="Readers"
    )

    content_type = ContentType.objects.get_for_model(Book)

    view_book_permission = Permission.objects.get(
        content_type=content_type,
        codename="view_book",
    )

    readers_group.permissions.set([view_book_permission])

    user.groups.add(readers_group)


def ensure_staff_groups():
    librarian_group, _ = Group.objects.get_or_create(name="Librarians")
    librarian_models = (Book, Loan)
    librarian_permissions = Permission.objects.filter(
        content_type__in=[ContentType.objects.get_for_model(model) for model in librarian_models],
        codename__startswith="view_",
    ) | Permission.objects.filter(
        content_type=ContentType.objects.get_for_model(Book),
        codename__in=("add_book", "change_book", "delete_book"),
    )
    librarian_group.permissions.set(librarian_permissions.distinct())

    admin_group, _ = Group.objects.get_or_create(name="Administrators")
    admin_group.permissions.set(Permission.objects.all())
    return librarian_group, admin_group
