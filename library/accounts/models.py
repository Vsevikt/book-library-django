import uuid

from django.conf import settings
from django.db import models


class UserAccount(models.Model):
    class Role(models.TextChoices):
        READER = "reader", "Reader"
        LIBRARIAN = "librarian", "Librarian"
        ADMIN = "admin", "Administrator"

    guid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account",
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.READER,
    )

    def __str__(self):
        return self.user.get_username()

    @property
    def is_reader(self):
        return self.role == self.Role.READER

    @property
    def is_librarian(self):
        return self.role in (
            self.Role.LIBRARIAN,
            self.Role.ADMIN,
        )

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN


class ReaderProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reader_profile_new",
    )

    phone_number = models.CharField(
        max_length=30,
        blank=True,
    )

    def __str__(self):
        return self.user.get_full_name() or self.user.get_username()


class LibrarianProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="librarian_profile_new",
    )

    employee_id = models.CharField(
        max_length=30,
        unique=True,
    )

    phone_number = models.CharField(
        max_length=30,
        blank=True,
    )

    def __str__(self):
        return self.user.get_full_name() or self.user.get_username()
