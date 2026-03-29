# views.py
from django.shortcuts import render
import os
from django.conf import settings
import stripe
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.models import User
from rest_framework import status
from .models import UserProfile
from .serializers import RegisterSerializer, UserProfileSerializer, UserSerializer

stripe.api_key = settings.STRIPE_SECRET_KEY

# Create your views here.

@api_view(['GET'])
@permission_classes([AllowAny])
def home_view(request):
    data = {
        'message': 'Welcome to the server'
    }
    
    return JsonResponse(data=data)
from rest_framework.response import Response

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        user_data = UserSerializer(user).data
        return Response({'message':'User registered successfully', 'user': user_data}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile_view(request):
    profile = request.user.profile
    serializer = UserProfileSerializer(profile)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session_view(request):
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                    {
                    'price_data': {
                        'currency':'usd',
                        'product_data': {
                            'name': 'chatbot pro subscription',
                        },
                        'unit_amount': 2000,
                    },
                    'quantity': 1,
                },
            ],
            mode='payment',
            success_url='http://localhost:8000/api/payment/success/',
            cancel_url='http://localhost:8000/api/payment/cancel/',
            client_reference_id=request.user.id
        )
        return Response({
            'sessionId': checkout_session.id,
            'checkoutUrl': checkout_session.url
                         })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def payment_success_view(request):
    return Response({"message": "Payment successful! Your subscription is active."})

@api_view(['GET'])
@permission_classes([AllowAny])
def payment_cancel_view(request):
    return Response({'message': 'Payment cancelled'})

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook_view(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    if not sig_header:
        return Response({'error': 'Missing Stripe signature'}, status=400)
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET
    try:
        event = stripe.Webhook.construct_event(
            payload=payload, sig_header=sig_header, secret=endpoint_secret
        )
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        user_id = session.client_reference_id
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                profile = user.profile
                profile.is_subscribed = True
                profile.save()
                print(f"User {user.username} subscription status updated to True.")
            except User.DoesNotExist:
                print(f"ERROR: User with ID {user_id} not found.")
    return Response({'message': 'Webhook received'}, status=status.HTTP_200_OK)
             