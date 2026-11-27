from django.contrib import admin

from .models import UserAccount, ReaderProfile, LibrarianProfile


@admin.register(UserAccount)
class UserAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "guid", "role")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email", "guid")


@admin.register(ReaderProfile)
class ReaderProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name")


@admin.register(LibrarianProfile)
class LibrarianProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "employee_id", "phone_number")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name", "employee_id")
