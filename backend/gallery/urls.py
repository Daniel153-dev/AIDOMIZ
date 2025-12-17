from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProviderGalleryViewSet

router = DefaultRouter()
router.register(r'', ProviderGalleryViewSet, basename='gallery')

urlpatterns = [
    path('', include(router.urls)),
]
