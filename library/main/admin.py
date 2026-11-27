from django.contrib import admin
from main.models import Book, Loan


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "year_published", "genre", "availability")
    search_fields = ("title", "author")
    list_filter = ("genre", "availability")


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("book", "reader_profile", "date_taken", "due_date", "date_returned")
    list_filter = ("date_taken", "date_returned")
