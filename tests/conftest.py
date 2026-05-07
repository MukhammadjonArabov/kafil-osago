import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(phone='+998901234567', full_name='Test User')


@pytest.fixture
def authenticated_client(api_client, user):
    from apps.users.services import AuthService
    tokens = AuthService.get_tokens_for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return api_client


@pytest.mark.django_db
class TestAuthAPI:
    def test_send_otp(self, api_client):
        """Test OTP sending"""
        response = api_client.post('/api/v1/auth/send_otp/', {'phone': '+998901234567'})
        assert response.status_code == 200
        assert 'expires_in' in response.data

    def test_send_otp_invalid_phone(self, api_client):
        """Test OTP with invalid phone"""
        response = api_client.post('/api/v1/auth/send_otp/', {'phone': '12345'})
        assert response.status_code == 400


@pytest.mark.django_db
class TestUserAPI:
    def test_get_profile(self, authenticated_client):
        """Test getting user profile"""
        response = authenticated_client.get('/api/v1/users/profile/')
        assert response.status_code == 200
        assert 'phone' in response.data

    def test_update_profile(self, authenticated_client):
        """Test updating user profile"""
        response = authenticated_client.patch(
            '/api/v1/users/update_profile/',
            {'full_name': 'Updated Name'}
        )
        assert response.status_code == 200
        assert response.data['full_name'] == 'Updated Name'


@pytest.mark.django_db
class TestPolicyAPI:
    def test_list_policies(self, authenticated_client):
        """Test listing policies"""
        response = authenticated_client.get('/api/v1/policies/')
        assert response.status_code == 200
        assert isinstance(response.data['results'], list)
