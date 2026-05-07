from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.osago.views import PolicyViewSet

router = DefaultRouter()
router.register(r'policies', PolicyViewSet, basename='policy')

urlpatterns = [
    path('', include(router.urls)),
]
