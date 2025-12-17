from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import ServiceCategory, Service, PrestataireService
from .serializers import ServiceCategorySerializer, ServiceSerializer, PrestataireServiceSerializer


class ServiceCategoryListView(generics.ListAPIView):
    queryset = ServiceCategory.objects.filter(is_active=True)
    serializer_class = ServiceCategorySerializer
    permission_classes = []


class ServiceListView(generics.ListAPIView):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = []
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['category', 'pricing_type']
    search_fields = ['name', 'description']


class PrestataireServiceListView(generics.ListAPIView):
    queryset = PrestataireService.objects.filter(
        is_available=True,
        prestataire__verification_status='verified',
        prestataire__is_available=True
    )
    serializer_class = PrestataireServiceSerializer
    permission_classes = []
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['service__category', 'service', 'experience_level']
    search_fields = ['service__name', 'custom_description', 'prestataire__user__first_name']
    ordering_fields = ['custom_price', 'prestataire__rating']
    ordering = ['-prestataire__rating']