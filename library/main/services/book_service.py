from django.db import transaction
from django.db.models import ProtectedError

from main.forms import BookForm
from main.models import Book, BookImage
from main.services.request_context import get_current_user
from accounts.services.services import is_librarian as account_is_librarian


def manage_books():
    return Book.objects.prefetch_related("images").all().order_by("title")


def get_book(request, id):
    book = Book.objects.prefetch_related("images").filter(pk=id).first()

    if book is None:
        return None

    book_images = book.images.all()
    current_user = get_current_user(request)

    return {
        "book": book,
        "book_images": book_images,
        "cover": book_images.first(),
        "current_user": current_user,
        "is_librarian": account_is_librarian(current_user),
    }


def get_available_books():
    return Book.objects.filter(
        availability=True
    ).order_by("title")


def set_book_unavailable(book):
    book.availability = False
    book.save(update_fields=["availability"])


def set_book_available(book):
    book.availability = True
    book.save(update_fields=["availability"])


@transaction.atomic
def add_book(data, files=None):
    files = files or {}
    form = BookForm(data, files)

    if form.is_valid():
        book = form.save()

        if hasattr(files, "getlist"):
            for image in files.getlist("images"):
                BookImage.objects.create(
                    book=book,
                    image=image,
                )

        return book, form

    return None, form


def get_books(request):
    books = Book.objects.prefetch_related("images").all()

    availability = request.GET.get("availability", "all")

    if availability == "available":
        books = books.filter(availability=True)
    elif availability == "checked-out":
        books = books.filter(availability=False)

    title = request.GET.get("title", "").strip()
    if title:
        books = books.filter(title__icontains=title)

    genre = request.GET.get("genre", "")
    if genre:
        books = books.filter(genre=genre)

    sort = request.GET.get("sort", "title")
    if sort not in ["title", "author", "year_published"]:
        sort = "title"

    books = books.order_by(sort)

    genres = Book.objects.values_list(
        "genre", flat=True
    ).distinct().order_by("genre")

    return {
        "books": books,
        "genres": genres,
        "selected_availability": availability,
        "search_title": title,
        "selected_genre": genre,
        "selected_sort": sort,
    }


@transaction.atomic
def update_book(book_id, data, files=None):
    book = Book.objects.filter(id=book_id).first()

    if book is None:
        return None, None

    files = files or {}
    form = BookForm(data, files, instance=book)

    if form.is_valid():
        book = form.save()

        if hasattr(data, "getlist"):
            delete_ids = data.getlist("delete_image_ids")
            if delete_ids:
                BookImage.objects.filter(
                    book=book,
                    id__in=delete_ids
                ).delete()

        if hasattr(files, "getlist"):
            for image in files.getlist("images"):
                BookImage.objects.create(
                    book=book,
                    image=image,
                )

        return book, form

    return None, form


def delete_book(book_id):
    book = Book.objects.filter(pk=book_id).first()

    if book is None:
        return False, "Book not found."

    try:
        book.delete()
        return True, None
    except ProtectedError:
        return False, "Cannot delete this book because it is currently linked to borrow records."
