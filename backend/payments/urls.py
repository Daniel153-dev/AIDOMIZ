from django.urls import path
from . import views

urlpatterns = [
    # Paiements
    path('create-payment-intent/', views.create_payment_intent, name='create-payment-intent'),
    path('confirm-payment/', views.confirm_payment, name='confirm-payment'),
    path('payments/', views.get_payments, name='get-payments'),
    
    # Solde et retraits (ancien système)
    path('balance/', views.get_balance, name='get-balance'),
    path('request-payout/', views.request_payout, name='request-payout'),
    path('payouts/', views.get_payouts, name='get-payouts'),
    
    # Stripe Connect
    path('connect/create/', views.create_connect_account, name='create-connect-account'),
    path('connect/check/', views.check_connect_account, name='check-connect-account'),
    
    # Nouveau système de retrait (TikTok-style)
    path('add-card-info/', views.add_card_info, name='add-card-info'),
    path('request-withdrawal/', views.request_withdrawal, name='request-withdrawal'),
    path('withdrawal-history/', views.get_withdrawal_history, name='withdrawal-history'),
    path('pending-withdrawals/', views.get_pending_withdrawals, name='pending-withdrawals'),  # ADMIN
    path('approve-withdrawal/<int:payout_id>/', views.approve_withdrawal, name='approve-withdrawal'),  # ADMIN
    path('refuse-withdrawal/<int:payout_id>/', views.refuse_withdrawal, name='refuse-withdrawal'),  # ADMIN
]
