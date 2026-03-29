# urls.py
from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
urlpatterns = [
    
    # root endpoint
    path('', views.home_view),
    
    # authentication endpoints
    path('authentication/signup/', views.register_view),
    path('authentication/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('authentication/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # user profile endpoint
    path('user_profile/get_user_profile/', views.get_user_profile_view),
    
    # payment endpoints
    path('payment/create-checkout-session/', views.create_checkout_session_view),
    path('payment/success/', views.payment_success_view),
    path('payment/cancel/', views.payment_cancel_view),
    
    # Webhook endpoint
    path('payment/stripe/webhook/', views.stripe_webhook_view),
]
