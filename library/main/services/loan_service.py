from django.core.paginator import Paginator
from django.shortcuts import render
from django.utils import timezone
from django.db import transaction

from forms import LoanCreateForm
from main.models import Book, Loan
from accounts.models import ReaderProfile


@transaction.atomic
def borrow_book_for_profile(book_id, reader_profile, due_date):
    book = Book.objects.select_for_update().get(id=book_id)

    if not book.availability:
        return None

    loan = Loan.objects.create(
        book=book,
        reader_profile=reader_profile,
        due_date=due_date,
    )

    book.availability = False
    book.save(update_fields=["availability"])

    return loan


def get_loans():
    return Loan.objects.select_related(
        "book",
        "reader_profile__user"
    ).all()


def get_loan(loan_id):
    return Loan.objects.select_related(
        "book",
        "reader_profile__user"
    ).get(id=loan_id)


@transaction.atomic
def borrow_book(book_id, reader_id, due_date):
    book = Book.objects.select_for_update().get(id=book_id)

    if not book.availability:
        return None

    profile = ReaderProfile.objects.get(id=reader_id)

    loan = Loan.objects.create(
        book_id=book_id,
        reader_profile=profile,
        due_date=due_date,
    )

    book.availability = False
    book.save(update_fields=["availability"])

    return loan


@transaction.atomic
def return_book(loan_id):
    loan = Loan.objects.select_for_update().get(id=loan_id)

    if loan.date_returned:
        return None

    loan.date_returned = timezone.localdate()
    loan.save(update_fields=["date_returned"])

    book = loan.book
    book.availability = True
    book.save(update_fields=["availability"])

    return loan


def issue_book(request, template_name):
    form = LoanCreateForm()
    success = None

    if request.method == "POST":
        form = LoanCreateForm(request.POST)

        if form.is_valid():
            loan = borrow_book_for_profile(
                book_id=form.cleaned_data["book"].id,
                reader_profile=form.cleaned_data["reader_profile"],
                due_date=form.cleaned_data["due_date"],
            )

            if loan:
                success = "Book successfully issued."
                form = LoanCreateForm()
            else:
                form.add_error("book", "This book is no longer available.")

    loans = (
        Loan.objects
        .filter(date_returned__isnull=True)
        .select_related("book", "reader_profile__user")
        .order_by("-date_taken")
    )

    paginator = Paginator(loans, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, template_name, {
        "form": form,
        "page_obj": page_obj,
        "success": success,
    })