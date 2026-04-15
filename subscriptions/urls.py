from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('register/', views.register_view, name='register'),
    path('subscriptions/', views.subscriptions_page, name='subscriptions'),
    path('api/subscriptions/', views.api_subscriptions, name='api_subscriptions'),
    path('api/subscriptions/<int:pk>/', views.api_subscription_detail, name='api_subscription_detail'),
    path('api/subscriptions/<int:pk>/mark-used/', views.api_mark_used, name='api_mark_used'),
    path('api/cancellation-score/', views.api_cancellation_score, name='api_cancellation_score'),
    path('api/budget-health/', views.api_budget_health, name='api_budget_health'),
    path('api/savings-simulator/', views.api_savings_simulator, name='api_savings_simulator'),
    path('subscription-analysis/', views.subscription_analysis_api, name='subscription_analysis_api'),
]
