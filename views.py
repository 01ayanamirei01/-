from rest_framework import mixins, viewsets

from library.models import BookLoan
from library.serializers import BookLoanSerializer


class BookLoanViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = BookLoan.objects.select_related("book", "reader")
    serializer_class = BookLoanSerializer
