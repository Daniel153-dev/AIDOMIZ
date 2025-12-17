from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('me/', views.ProfileView.as_view(), name='current-user'),  # Alias pour /api/auth/me/
    path('profile/location/', views.update_location, name='update-location'),
    path('profile/categories/', views.update_categories, name='update-categories'),
    path('profile/photo/', views.update_photo, name='update-photo'),
    path('prestataire/profile/', views.PrestataireProfileView.as_view(), name='prestataire-profile'),
    path('prestataires/', views.PrestataireListView.as_view(), name='prestataire-list'),
    path('prestataires/by-category/', views.get_prestataires_by_category, name='prestataires-by-category'),

    # Messaging
    path('conversations/', views.conversations_list, name='conversations-list'),
    path('conversations/<int:conversation_id>/messages/', views.conversation_messages, name='conversation-messages'),
    path('conversations/with-user/<int:user_id>/', views.conversation_with_user, name='conversation-with-user'),

    # Admin
    path('admin/users-with-conversations/', views.admin_users_with_conversations, name='admin-users-conversations'),
    path('admin/user/<int:user_id>/conversations/', views.admin_user_conversations, name='admin-user-conversations'),
    path('admin/conversation/<int:conversation_id>/messages/', views.admin_conversation_messages, name='admin-conversation-messages'),

    # Products
    path('products/', views.list_products, name='list-products'),
    path('products/create/', views.create_product, name='create-product'),
    path('products/my/', views.my_products, name='my-products'),
    path('products/<int:product_id>/', views.product_detail, name='product-detail'),
    path('products/<int:product_id>/delete/', views.delete_product, name='delete-product'),

    # Bookings (Réservations)
    path('bookings/', views.list_bookings, name='list-bookings'),
    path('bookings/create/', views.create_booking, name='create-booking'),
    path('bookings/<int:booking_id>/', views.booking_detail, name='booking-detail'),
    path('bookings/<int:booking_id>/status/', views.update_booking_status, name='update-booking-status'),
    path('bookings/<int:booking_id>/cancel/', views.cancel_booking, name='cancel-booking'),
    
    # Stripe Payment & Boutique Access
    path('boutique/check-access/', views.check_boutique_access, name='check-boutique-access'),
    path('payment/create-intent/', views.create_payment_intent, name='create-payment-intent'),
    path('payment/verify/', views.verify_payment, name='verify-payment'),
    
    # Donations
    path('payment/create-donation-intent/', views.create_donation_intent, name='create-donation-intent'),
    path('payment/verify-donation/', views.verify_donation, name='verify-donation'),
    
    # SMS Authentication (simple comme Uber, Airbnb)
    path('send-sms-code/', views.send_sms_code, name='send-sms-code'),
    path('verify-sms-code/', views.verify_sms_code, name='verify-sms-code'),

    # Online Status & Typing Indicator
    path('status/online/', views.update_online_status, name='update-online-status'),
    path('status/user/<int:user_id>/', views.get_user_status, name='get-user-status'),
    path('status/typing/', views.set_typing_status, name='set-typing-status'),
    path('status/typing/<int:conversation_id>/', views.get_typing_status, name='get-typing-status'),
]