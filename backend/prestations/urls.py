from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.ServiceCategoryListView.as_view(), name='service-categories'),
    path('', views.ServiceListView.as_view(), name='service-list'),
    path('prestataires/', views.PrestataireServiceListView.as_view(), name='prestataire-service-list'),
]