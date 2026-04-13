from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'menu', views.MenuItemViewSet, basename='menu')
router.register(r'orders', views.OrderViewSet, basename='orders')
router.register(r'reservations', views.ReservationViewSet, basename='reservations')

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/register/', views.register, name='register'),
    path('api/login/', views.user_login, name='login'),
    path('api/logout/', views.user_logout, name='logout'),
    path('api/current-user/', views.current_user, name='current_user'),
    path('api/user-stats/', views.user_stats, name='user_stats'),
]