from django.contrib import admin

from library.models import Author, Book, BookLoan, Reader


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "birth_date")
    search_fields = ("name", "country")


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "publication_year", "pages", "genre")
    list_filter = ("genre", "publication_year")
    search_fields = ("title", "isbn", "author__name")


@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "registration_date")
    search_fields = ("name", "email")


@admin.register(BookLoan)
class BookLoanAdmin(admin.ModelAdmin):
    list_display = (
        "book",
        "reader",
        "issue_date",
        "planned_return_date",
        "actual_return_date",
    )
    list_filter = ("issue_date", "planned_return_date", "actual_return_date")
    search_fields = ("book__title", "reader__name", "reader__email")
