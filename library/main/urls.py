from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("books", views.books, name="books"),
    path("register", views.register_view, name="register"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),

    path("books/manage/", views.manage_books_view, name="manage_books"),
    path("books/add/", views.add_book, name="add_book"),
    path("books/<int:id>/update", views.update_book_view, name="update-book"),
    path("books/<int:id>/delete", views.delete_book_view, name="delete-book"),

    path("books/<int:id>/delete", views.delete_book, name="delete_book"),
    path("books/<int:id>", views.get_book_view, name="book-detail"),

    path("users", views.users, name="users"),
    path("users/<int:user_id>", views.user_detail, name="user-detail"),

    path("readers", views.readers, name="readers"),
    path("readers/<uuid:reader_guid>", views.reader_detail, name="reader_detail"),

    path("loans", views.issue_book_view, name="issue_book"),
    path("loans/<int:loan_id>/return", views.return_book_view, name="return_book"),
]
