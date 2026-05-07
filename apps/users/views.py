import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import get_object_or_404
from apps.users.models import User, OTP
from apps.users.serializers import (
    UserSerializer, OTPRequestSerializer, OTPVerifySerializer,
    LoginResponseSerializer, UserProfileSerializer
)
from apps.users.services import OTPService, AuthService

logger = logging.getLogger(__name__)


class AuthViewSet(viewsets.ViewSet):
    """Authentication endpoints"""
    
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def send_otp(self, request):
        """Send OTP to phone number"""
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        phone = serializer.validated_data['phone']
        
        try:
            otp, error = OTPService.generate_otp(phone)
            if error:
                return Response(
                    {'detail': error},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            return Response(
                {
                    'detail': 'OTP sent successfully',
                    'expires_in': OTPService.OTP_EXPIRY_MINUTES * 60  # seconds
                },
                status=status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f"Failed to send OTP: {e}")
            return Response(
                {'detail': 'Failed to send OTP'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def verify_otp(self, request):
        """Verify OTP and return tokens"""
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        tokens = AuthService.get_tokens_for_user(user)
        
        response_data = {
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user': UserSerializer(user).data
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def refresh(self, request):
        """Refresh JWT token"""
        try:
            refresh = request.data.get('refresh')
            if not refresh:
                return Response(
                    {'detail': 'Refresh token required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token = RefreshToken(refresh)
            return Response({
                'access': str(token.access_token),
                'refresh': str(token)
            }, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Token refresh failed: {e}")
            return Response(
                {'detail': 'Invalid refresh token'},
                status=status.HTTP_401_UNAUTHORIZED
            )


class UserViewSet(viewsets.ModelViewSet):
    """User endpoints"""
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'put', 'patch', 'head', 'options']
    
    def get_object(self):
        """Return current user"""
        return self.request.user
    
    def list(self, request, *args, **kwargs):
        """Return current user info"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """Get user profile with statistics"""
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['patch'])
    def update_profile(self, request):
        """Update user profile"""
        user = request.user
        serializer = UserSerializer(
            user,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    def get(self, request):
        return Response(UserSerializer(request.user).data)
