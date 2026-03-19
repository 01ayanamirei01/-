from django.utils import timezone
from rest_framework import serializers

from library.models import BookLoan


class BookLoanSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    reader_name = serializers.CharField(source="reader.name", read_only=True)

    class Meta:
        model = BookLoan
        fields = [
            "id",
            "book",
            "book_title",
            "reader",
            "reader_name",
            "issue_date",
            "planned_return_date",
            "actual_return_date",
        ]

    def validate(self, attrs):
        instance = getattr(self, "instance", None)

        book = attrs.get("book") or getattr(instance, "book", None)
        planned_return_date = attrs.get("planned_return_date")
        issue_date = attrs.get("issue_date", timezone.localdate())

        if planned_return_date and planned_return_date < issue_date:
            raise serializers.ValidationError(
                {"planned_return_date": "Дата возврата не может быть раньше даты выдачи."}
            )

        if instance is None and book is not None:
            has_active_loan = BookLoan.objects.filter(
                book=book,
                actual_return_date__isnull=True,
            ).exists()
            if has_active_loan:
                raise serializers.ValidationError(
                    {"book": "Эта книга уже выдана и ещё не возвращена."}
                )

        if instance is not None and "actual_return_date" in attrs:
            if instance.actual_return_date is not None:
                raise serializers.ValidationError(
                    {"actual_return_date": "Книга уже была возвращена."}
                )

        return attrs

    def update(self, instance, validated_data):
        if instance.actual_return_date is None and "actual_return_date" not in validated_data:
            validated_data["actual_return_date"] = timezone.localdate()
        return super().update(instance, validated_data)
