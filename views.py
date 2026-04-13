from rest_framework import status, viewsets
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import login, logout
from django.shortcuts import get_object_or_404
from django.db.models import Sum
import random
import string
from django.contrib.auth.models import User
from .models import UserProfile, MenuItem, Order, OrderItem, Reservation
from .serializers import (
    UserSerializer, UserRegistrationSerializer, LoginSerializer,
    MenuItemSerializer, OrderSerializer, ReservationSerializer
)

class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.filter(available=True)
    serializer_class = MenuItemSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = MenuItem.objects.filter(available=True)
        category = self.request.query_params.get('category', None)
        if category and category != 'all':
            queryset = queryset.filter(category=category)
        return queryset

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
    
    def create(self, request):
        # Generate order number
        order_number = 'ORD' + ''.join(random.choices(string.digits, k=6))
        
        # Calculate total amount
        items_data = request.data.get('items', [])
        total_amount = 0
        order_items = []
        
        for item_data in items_data:
            menu_item = get_object_or_404(MenuItem, id=item_data['id'])
            quantity = item_data['quantity']
            item_total = menu_item.price * quantity
            total_amount += item_total
            
            order_items.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'price': menu_item.price
            })
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            order_number=order_number,
            total_amount=total_amount,
            delivery_address=request.data.get('delivery_address', ''),
            special_instructions=request.data.get('special_instructions', ''),
            transaction_id=request.data.get('transaction_id', '')
        )
        
        # Create order items
        for item_data in order_items:
            OrderItem.objects.create(
                order=order,
                menu_item=item_data['menu_item'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
        
        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Reservation.objects.filter(user=self.request.user)
        return Reservation.objects.none()
    
    def get_permissions(self):
        if self.action in ['create']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def create(self, request):
        # Generate reservation number
        reservation_number = 'RSV' + ''.join(random.choices(string.digits, k=6))
        
        reservation_data = request.data.copy()
        reservation_data['reservation_number'] = reservation_number
        
        if request.user.is_authenticated:
            reservation_data['user'] = request.user.id
        
        serializer = self.get_serializer(data=reservation_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def register(request):
    if request.method == 'POST':
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            login(request, user)
            return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def user_login(request):
    if request.method == 'POST':
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            return Response(UserSerializer(user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def user_logout(request):
    logout(request)
    return Response({'message': 'Successfully logged out'})

@api_view(['GET'])
def current_user(request):
    if request.user.is_authenticated:
        return Response(UserSerializer(request.user).data)
    return Response({'detail': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['GET'])
def user_stats(request):
    if not request.user.is_authenticated:
        return Response({'detail': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
    
    total_orders = Order.objects.filter(user=request.user).count()
    pending_orders = Order.objects.filter(
        user=request.user, 
        status__in=['pending', 'confirmed', 'preparing', 'ready']
    ).count()
    amount_spent = Order.objects.filter(
        user=request.user, 
        payment_status='paid'
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    return Response({
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'amount_spent': float(amount_spent)
    })