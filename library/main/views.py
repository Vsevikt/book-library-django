from django.http import HttpResponse, Http404
from django.views.decorators.http import require_POST

from main.services import *
from accounts.services import *

from main.services.book_service import (
    add_book as add_book_service,
    update_book as update_book_service,
    delete_book as delete_book_service,
)

# html
def home(request):
    context = get_books(request)
    context.update(get_user_context(request))
    return render(request, "main/index.html", context)


def login(request):
    return render(request, "main/login.html")


def register(request):
    return render(request, "main/register.html")


def books(request):
    context = get_books(request)
    context.update(get_user_context(request))
    return render(request, "main/books.html", context)


def book_add(request):
    return render(request, "main/book_add.html")


def book_detail(request):
    return render(request, "main/book_detail.html")


def book_update(request):
    return render(request, "main/book_update.html")


def issue_book_view(request):
    return issue_book(request, "main/issue_book.html")


def user_detail(request):
    return render(request, "main/user_reader.html")


# auth
def login_view(request):
    return login_user(request)


def register_view(request):
    return register_user(request)


@require_POST
def logout_view(request):
    return logout_user(request)


# books
def manage_book_view():
    return manage_books()


def get_book_view(request, id):
    context = get_book(request, id)

    if context is None:
        raise Http404("Book not found.")

    return render(request, "main/book_detail.html", context)


def add_book(request):
    form = BookForm()

    if request.method == "POST":
        book, form = add_book_service(
            request.POST,
            request.FILES,
        )

        if book:
            return redirect("manage_books")

    return render(request, "main/book_add.html", {
        "form": form,
    })


def update_book_view(request, id):
    book = Book.objects.filter(pk=id).first()

    if book is None:
        raise Http404("Book not found.")

    if request.method == "POST":
        updated_book, form = update_book_service(
            id,
            request.POST,
            request.FILES,
        )

        if updated_book:
            return redirect("manage_books")
    else:
        form = BookForm(instance=book)

    return render(request, "main/book_update.html", {
        "form": form,
        "book": book,
    })


@require_POST
def delete_book_view(id):
    success, error = delete_book_service(id)

    if not success:
        return HttpResponse(error)

    return redirect("manage_books")


# loans
def get_loans_view(request):
    return get_loans()


def get_loan_view(request, loan_id):
    return get_loan(loan_id)


def borrow_book_view(request, book_id, reader_id, due_date):
    return borrow_book(book_id, reader_id, due_date)


def borrow_book_for_profile_view(request, book_id, reader_profile, due_date):
    return borrow_book_for_profile(book_id, reader_profile, due_date)


def manage_books_view(request):
    context = {
        "books": manage_books(),
    }
    context.update(get_user_context(request))
    return render(request, "main/book_manage.html", context)

# users
def users(request):
    context = {
        "users": get_users(),
    }
    context.update(get_user_context(request))
    return render(request, "main/users.html", context)


def readers(request):
    context = {
        "readers": get_readers(),
    }
    context.update(get_user_context(request))
    return render(request, "main/readers.html", context)


def reader_detail(request, reader_guid):
    context = get_reader_context(reader_guid)
    context.update(get_user_context(request))

    return render(request, "main/reader_detail.html", context)


@require_POST
def return_book_view(loan_id):
    with transaction.atomic():
        loan = Loan.objects.select_for_update().filter(pk=loan_id).first()

        if loan is None:
            return redirect("issue_book")

        if loan.date_returned is None:
            book = loan.book

            loan.date_returned = timezone.localdate()
            loan.save(update_fields=["date_returned", "updated_at"])

            book.availability = True
            book.save(update_fields=["availability", "updated_at"])

    return redirect("issue_book")