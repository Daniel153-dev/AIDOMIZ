from django.urls import path
from . import views

urlpatterns = [
    # Enregistrement de token
    path('register/', views.register_device_token, name='register_device_token'),

    # Gestion des notifications
    path('list/', views.get_notifications, name='get_notifications'),
    path('mark-read/', views.mark_as_read, name='mark_as_read'),
    path('mark-all-read/', views.mark_all_as_read, name='mark_all_as_read'),

    # Envoi de notifications
    path('send/', views.send_push_notification, name='send_push_notification'),

    # Préférences
    path('preferences/', views.get_notification_preferences, name='get_notification_preferences'),
    path('preferences/update/', views.update_notification_preferences, name='update_notification_preferences'),
]