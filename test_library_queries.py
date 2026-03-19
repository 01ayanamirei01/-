import pytest
from datetime import timedelta
from django.utils import timezone

from library.models import Author, Book, BookLoan, Reader
from library.services.library_queries import (
    get_books_with_availability_status,
    get_readers_with_overdue_books,
)


@pytest.mark.django_db
def test_overdue_readers_query():
    author = Author.objects.create(
        name="Автор 1",
        country="RU",
        birth_date="1980-01-01",
    )
    book = Book.objects.create(
        title="Книга 1",
        isbn="1234567890123",
        publication_year=2020,
        pages=350,
        author=author,
        genre=Book.Genre.FICTION,
    )
    reader = Reader.objects.create(
        name="Читатель 1",
        email="reader@example.com",
    )

    BookLoan.objects.create(
        book=book,
        reader=reader,
        issue_date=timezone.localdate(),
        planned_return_date=timezone.localdate() - timedelta(days=3),
        actual_return_date=None,
    )

    readers = get_readers_with_overdue_books()
    assert reader in readers


@pytest.mark.django_db
def test_book_availability_status():
    author = Author.objects.create(
        name="Автор 2",
        country="RU",
        birth_date="1975-01-01",
    )
    book = Book.objects.create(
        title="Книга 2",
        isbn="1234567890999",
        publication_year=2021,
        pages=420,
        author=author,
        genre=Book.Genre.SCIENCE,
    )
    reader = Reader.objects.create(
        name="Читатель 2",
        email="reader2@example.com",
    )

    BookLoan.objects.create(
        book=book,
        reader=reader,
        issue_date=timezone.localdate(),
        planned_return_date=timezone.localdate() + timedelta(days=7),
        actual_return_date=None,
    )

    result = get_books_with_availability_status().get(pk=book.pk)
    assert result.availability_status == "выдана"
