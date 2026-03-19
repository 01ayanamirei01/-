from rest_framework.routers import DefaultRouter

from library.views import BookLoanViewSet

router = DefaultRouter()
router.register("book-loans", BookLoanViewSet, basename="book-loan")

urlpatterns = router.urls
