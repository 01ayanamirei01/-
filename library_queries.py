from django.db.models import Count, Q, Sum
from django.utils import timezone

from library.models import Author, Book, Reader


def get_books_published_after_2010_with_pages_gt_300():
    return Book.objects.published_after_2010_and_big()


def get_authors_with_books_count():
    return Author.objects.annotate(books_count=Count("books"))


def get_top_5_popular_authors_by_total_pages():
    return Author.objects.annotate(
        total_pages=Sum("books__pages"),
    ).order_by("-total_pages")[:5]


def get_readers_with_overdue_books():
    today = timezone.localdate()
    return Reader.objects.filter(
        Q(loans__actual_return_date__isnull=True)
        & Q(loans__planned_return_date__lt=today)
    ).distinct()


def get_books_with_availability_status():
    return Book.objects.with_availability_status()
