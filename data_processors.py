from functools import reduce

from library.services.library_queries import (
    get_authors_with_books_count,
    get_books_published_after_2010_with_pages_gt_300,
    get_books_with_availability_status,
    get_readers_with_overdue_books,
    get_top_5_popular_authors_by_total_pages,
)


def calculate_reading_time(book_list, pages_per_hour=50):
    return list(
        map(
            lambda book: (book.title, round(book.pages / pages_per_hour, 2)),
            book_list,
        )
    )


def get_report_data():
    big_books = get_books_published_after_2010_with_pages_gt_300()
    authors = get_authors_with_books_count()
    top_authors = get_top_5_popular_authors_by_total_pages()
    overdue_readers = get_readers_with_overdue_books()
    availability = get_books_with_availability_status()

    availability_summary = reduce(
        lambda acc, book: {
            **acc,
            book.availability_status: acc.get(book.availability_status, 0) + 1,
        },
        availability,
        {},
    )

    return {
        "big_books": [
            {
                "title": book.title,
                "author": book.author.name,
                "pages": book.pages,
                "publication_year": book.publication_year,
            }
            for book in big_books.select_related("author")
        ],
        "authors_book_counts": {
            author.name: author.books_count for author in authors
        },
        "top_authors": [
            {
                "name": author.name,
                "total_pages": author.total_pages or 0,
            }
            for author in top_authors
        ],
        "overdue_readers": [
            {
                "name": reader.name,
                "email": reader.email,
            }
            for reader in overdue_readers
        ],
        "availability_summary": availability_summary,
    }
