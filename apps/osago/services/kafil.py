import logging
import os
import requests
from typing import Optional, Dict, Any, Tuple
from django.conf import settings
from django.core.cache import cache
from requests.exceptions import RequestException, Timeout, ConnectionError

logger = logging.getLogger(__name__)


class KafilAPIException(Exception):
    """Custom exception for KAFIL API errors"""
    pass


class KafilService:
    """Production-ready KAFIL API integration service"""
    
    BASE_URL = getattr(settings, 'KAFIL_API_URL', 'https://api.kafil.uz/api/v1')
    AUTH_TOKEN_CACHE_KEY = "kafil_auth_token"
    TIMEOUT = 30
    MAX_RETRIES = 3

    def __init__(self):
        self.api_token = getattr(settings, 'KAFIL_API_TOKEN', None)
        self.username = os.getenv("KAFIL_AUTH_USERNAME")
        self.password = os.getenv("KAFIL_AUTH_PASSWORD")
        self.token = self._get_token()

    def _get_token(self) -> Optional[str]:
        """Get cached token or authenticate"""
        token = cache.get(self.AUTH_TOKEN_CACHE_KEY)
        if not token:
            token = self.authenticate()
        return token

    def authenticate(self) -> Optional[str]:
        """Authenticate with KAFIL API"""
        if self.api_token:
            # If API token is provided directly, use it
            cache.set(self.AUTH_TOKEN_CACHE_KEY, self.api_token, 23 * 3600)
            logger.info("KAFIL API authenticated with token")
            return self.api_token
        
        if not self.username or not self.password:
            logger.error("KAFIL credentials not found")
            return None
        
        url = f"{self.BASE_URL}/auth/login"
        payload = {
            "username": self.username,
            "password": self.password
        }
        
        try:
            response = requests.post(url, json=payload, timeout=self.TIMEOUT)
            response.raise_for_status()
            data = response.json()
            token = data.get("access_token")
            # Cache token for 23 hours
            cache.set(self.AUTH_TOKEN_CACHE_KEY, token, 23 * 3600)
            logger.info("KAFIL API authentication successful")
            return token
        except Exception as e:
            logger.error(f"KAFIL authentication failed: {e}")
            return None

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authorization"""
        return {
            "Authorization": f"Bearer {self.token or self.api_token}",
            "Content-Type": "application/json",
            "User-Agent": "KAFIL-OSAGO-Platform/1.0"
        }

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Make HTTP request with retry logic
        
        Returns:
            Tuple of (response_data, error_message)
        """
        url = f"{self.BASE_URL}/{endpoint}"
        kwargs.setdefault('headers', self._get_headers())
        kwargs.setdefault('timeout', self.TIMEOUT)
        
        retries = 0
        last_error = None
        
        while retries < self.MAX_RETRIES:
            try:
                response = requests.request(method, url, **kwargs)
                response.raise_for_status()
                logger.info(f"KAFIL API success: {method} {endpoint}")
                return response.json(), None
                
            except Timeout as e:
                last_error = str(e)
                retries += 1
                logger.warning(f"KAFIL API timeout (retry {retries}/{self.MAX_RETRIES}): {endpoint}")
                
            except ConnectionError as e:
                last_error = str(e)
                retries += 1
                logger.warning(f"KAFIL API connection error (retry {retries}/{self.MAX_RETRIES}): {endpoint}")
                
            except RequestException as e:
                logger.error(f"KAFIL API request error: {endpoint} - {str(e)}")
                return None, str(e)
        
        error_msg = f"API request failed after {self.MAX_RETRIES} retries: {last_error}"
        logger.error(error_msg)
        return None, error_msg

    def calculate_policy(self, vehicle_data: Dict[str, Any]) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Calculate policy premium based on vehicle data.
        
        Args:
            vehicle_data: Vehicle information dictionary
            
        Returns:
            Tuple of (calculation_result, error_message)
        """
        return self._make_request('POST', 'osago/calculate', json=vehicle_data)

    def create_policy(self, policy_data: Dict[str, Any]) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Register a new policy.
        
        Args:
            policy_data: Policy information dictionary
            
        Returns:
            Tuple of (created_policy, error_message)
        """
        return self._make_request('POST', 'osago/create', json=policy_data)

    def get_policy_status(self, policy_id: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Check status of a policy.
        
        Args:
            policy_id: Policy identifier
            
        Returns:
            Tuple of (policy_status, error_message)
        """
        return self._make_request('GET', f'osago/status/{policy_id}')

    def download_policy_pdf(self, policy_id: str) -> Tuple[Optional[bytes], Optional[str]]:
        """
        Download PDF from Kafil API.
        
        Args:
            policy_id: Policy identifier
            
        Returns:
            Tuple of (pdf_bytes, error_message)
        """
        url = f"{self.BASE_URL}/osago/download-pdf/{policy_id}"
        
        retries = 0
        last_error = None
        
        while retries < self.MAX_RETRIES:
            try:
                response = requests.get(
                    url,
                    headers=self._get_headers(),
                    timeout=self.TIMEOUT
                )
                response.raise_for_status()
                logger.info(f"KAFIL PDF downloaded: {policy_id}")
                return response.content, None
                
            except (Timeout, ConnectionError) as e:
                last_error = str(e)
                retries += 1
                logger.warning(f"KAFIL PDF download retry {retries}/{self.MAX_RETRIES}")
                
            except RequestException as e:
                logger.error(f"KAFIL PDF download failed: {e}")
                return None, str(e)
        
        error_msg = f"PDF download failed after {self.MAX_RETRIES} retries: {last_error}"
        return None, error_msg

    def validate_vehicle(
        self,
        gov_number: str,
        tech_passport: str
    ) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Validate vehicle information
        
        Args:
            gov_number: Government vehicle registration number
            tech_passport: Technical passport number
            
        Returns:
            Tuple of (validation_result, error_message)
        """
        payload = {
            'gov_number': gov_number,
            'tech_passport': tech_passport,
        }
        return self._make_request('POST', 'vehicles/validate', json=payload)

