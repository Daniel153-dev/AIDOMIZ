from django.urls import path
from . import views

urlpatterns = [
    path('', views.BookingListCreateView.as_view(), name='booking-list-create'),
    path('<int:pk>/', views.BookingDetailView.as_view(), name='booking-detail'),
    path('<int:booking_id>/accept/', views.accept_booking, name='booking-accept'),
    path('<int:booking_id>/reject/', views.reject_booking, name='booking-reject'),
    path('<int:booking_id>/messages/', views.BookingMessageListView.as_view(), name='booking-messages'),
]