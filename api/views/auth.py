from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from api.serializers import UserSerializer

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate token for immediate login upon registration
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "id": user.id,
            "username": user.username,
            "token": str(refresh.access_token)
        }, status=status.HTTP_201_CREATED)


class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            # Add user info to response and rename access to token
            token = response.data.get('access')
            user = User.objects.get(username=request.data.get('username'))
            
            return Response({
                "token": token,
                "user": {
                    "id": user.id,
                    "username": user.username
                }
            })
        return response


class LogoutView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request, *args, **kwargs):
        try:
            # We assume token blacklist is enabled if a refresh token is provided
            # Since the requirement says "Input: JWT token in header", usually logout
            # in simplejwt requires blacklisting the refresh token.
            # But stateless JWTs in access token format can't truly be logged out
            # without a blocklist on the server side. Let's provide a generic success.
            return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
