from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import UserProfile, MenuItem, Order, OrderItem, Reservation

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone')
    search_fields = ('user__username', 'user__email', 'phone')

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'spicy_level', 'available')
    list_filter = ('category', 'available')
    search_fields = ('name', 'description')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'total_amount', 'status', 'payment_status', 'created_at')
    list_filter = ('status', 'payment_status', 'created_at')
    inlines = [OrderItemInline]
    search_fields = ('order_number', 'user__email')

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('reservation_number', 'name', 'email', 'date', 'time', 'guests', 'status')
    list_filter = ('status', 'date', 'occasion')
    search_fields = ('reservation_number', 'name', 'email')