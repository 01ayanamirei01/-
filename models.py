from django.db import models
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone


class AuthorQuerySet(models.QuerySet):
    def with_books_count(self):
        return self.annotate(books_count=models.Count("books"))

    def top_by_total_pages(self):
        return self.annotate(
            total_pages=models.Sum("books__pages"),
        ).order_by("-total_pages")


class Author(models.Model):
    name = models.CharField(
        max_length=255,
        verbose_name="Имя автора",
        db_index=True,
    )
    country = models.CharField(
        max_length=120,
        verbose_name="Страна",
        db_index=True,
    )
    birth_date = models.DateField(
        verbose_name="Дата рождения",
    )

    objects = AuthorQuerySet.as_manager()

    class Meta:
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.country})"


class BookQuerySet(models.QuerySet):
    def published_after_2010_and_big(self):
        return self.filter(publication_year__gt=2010, pages__gt=300)

    def with_availability_status(self):
        today = timezone.localdate()

        active_loans = BookLoan.objects.filter(
            book=OuterRef("pk"),
            actual_return_date__isnull=True,
        )

        overdue_loans = active_loans.filter(planned_return_date__lt=today)

        return self.annotate(
            has_active_loan=Exists(active_loans),
            has_overdue_loan=Exists(overdue_loans),
        ).annotate(
            availability_status=models.Case(
                models.When(has_overdue_loan=True, then=models.Value("просрочена")),
                models.When(has_active_loan=True, then=models.Value("выдана")),
                default=models.Value("в наличии"),
                output_field=models.CharField(),
            ),
        )

    def available(self):
        return self.with_availability_status().filter(availability_status="в наличии")


class Book(models.Model):
    class Genre(models.TextChoices):
        FICTION = "fiction", "Художественная литература"
        SCIENCE = "science", "Наука"
        HISTORY = "history", "История"
        FANTASY = "fantasy", "Фэнтези"
        BIOGRAPHY = "biography", "Биография"

    title = models.CharField(
        max_length=255,
        verbose_name="Название",
        db_index=True,
    )
    isbn = models.CharField(
        max_length=13,
        unique=True,
        verbose_name="ISBN",
    )
    publication_year = models.PositiveIntegerField(
        verbose_name="Год издания",
        db_index=True,
    )
    pages = models.PositiveIntegerField(
        verbose_name="Количество страниц",
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="books",
        verbose_name="Автор",
    )
    genre = models.CharField(
        max_length=20,
        choices=Genre.choices,
        verbose_name="Жанр",
        db_index=True,
    )

    objects = BookQuerySet.as_manager()

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ["title"]
        indexes = [
            models.Index(fields=["publication_year", "pages"]),
        ]

    def __str__(self):
        return f"{self.title} — {self.author.name}"


class Reader(models.Model):
    name = models.CharField(
        max_length=255,
        verbose_name="Имя читателя",
        db_index=True,
    )
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
    )
    registration_date = models.DateField(
        verbose_name="Дата регистрации",
        default=timezone.localdate,
    )

    class Meta:
        verbose_name = "Читатель"
        verbose_name_plural = "Читатели"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} <{self.email}>"


class BookLoan(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="loans",
        verbose_name="Книга",
    )
    reader = models.ForeignKey(
        Reader,
        on_delete=models.CASCADE,
        related_name="loans",
        verbose_name="Читатель",
    )
    issue_date = models.DateField(
        verbose_name="Дата выдачи",
        default=timezone.localdate,
        db_index=True,
    )
    planned_return_date = models.DateField(
        verbose_name="Планируемая дата возврата",
        db_index=True,
    )
    actual_return_date = models.DateField(
        verbose_name="Фактическая дата возврата",
        null=True,
        blank=True,
        db_index=True,
    )

    class Meta:
        verbose_name = "Выдача книги"
        verbose_name_plural = "Выдачи книг"
        ordering = ["-issue_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["book"],
                condition=Q(actual_return_date__isnull=True),
                name="unique_active_book_loan",
            ),
        ]

    def __str__(self):
        return f"{self.book.title} -> {self.reader.name}"
