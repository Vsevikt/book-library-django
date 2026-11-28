from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        abstract = True


class Book(TimeStampedModel):
    title = models.CharField("Title", max_length=200)
    author = models.CharField("Author", max_length=150)
    year_published = models.PositiveSmallIntegerField("Year published")
    genre = models.CharField("Genre", max_length=100)
    publisher = models.CharField("Publisher", max_length=150)
    description = models.TextField("Description", blank=True)
    availability = models.BooleanField("Available", default=True)

    @property
    def image(self):
        first_img = self.images.first()
        return first_img.image if first_img else None

    def __str__(self):
        return self.title


class BookImage(TimeStampedModel):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(
        "Image",
        upload_to="book_images/gallery/",
    )

    def __str__(self):
        return f"Image for {self.book.title}"


class Loan(TimeStampedModel):
    FINE_PER_DAY = Decimal("10.00")
    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name="Book",
    )
    reader_profile = models.ForeignKey(
        "accounts.ReaderProfile",
        on_delete=models.CASCADE,
        related_name="loans_v2",
        null=True,
        blank=True,
        verbose_name="Reader profile",
    )
    date_taken = models.DateField("Date borrowed", auto_now_add=True)
    due_date = models.DateField("Due date")
    date_returned = models.DateField(
        "Date returned",
        null=True,
        blank=True,
    )
    notes = models.TextField("Notes", blank=True)

    @property
    def overdue_days(self):
        end_date = self.date_returned or timezone.localdate()
        return max((end_date - self.due_date).days, 0)

    @property
    def fine_amount(self):
        return self.FINE_PER_DAY * self.overdue_days

    def __str__(self):
        return f"{self.book} — {self.reader_profile}"
