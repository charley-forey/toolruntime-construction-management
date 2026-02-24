# tools.py

import requests
import json
from requests.auth import HTTPBasicAuth
from typing import Any, Dict, Optional, Tuple

class ProcoreAPIError(Exception):
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class ProcoreAPIHandler:
    AUTH_URL = "https://api.procore.com/oauth/token"
    BASE_URL = "https://api.procore.com/vapid/"
    
    def __init__(self, client_id: str, client_secret: str, company_id: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.company_id = company_id
        self.token = self._fetch_access_token()

    def _fetch_access_token(self) -> str:
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }
        response = requests.post(self.AUTH_URL, data=payload)
        if response.status_code != 200:
            raise ProcoreAPIError("Failed to fetch access token", response.status_code)
        return response.json().get('access_token')

    def _get_headers(self) -> Dict[str, str]:
        return {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json',
            'Procore-Company-ID': self.company_id
        }
    
    def _make_request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = self.BASE_URL + endpoint
        try:
            if method == 'GET':
                response = requests.get(url, headers=self._get_headers(), params=params)
            elif method == 'POST':
                response = requests.post(url, headers=self._get_headers(), json=data)
            elif method == 'PUT':
                response = requests.put(url, headers=self._get_headers(), json=data)
            else:
                raise ProcoreAPIError("Invalid HTTP method")
            
            if response.status_code >= 400:
                raise ProcoreAPIError(response.json().get('message', 'Unknown error'), response.status_code)
            
            return response.json()
        
        except requests.RequestException as e:
            raise ProcoreAPIError(str(e))
    
    def retrieve_rfis(self, page: int = 1) -> Dict[str, Any]:
        try:
            endpoint = f"rfis?company_id={self.company_id}&page={page}"
            return self._make_request('GET', endpoint)
        except ProcoreAPIError as e:
            raise e
    
    def create_rfi(self, rfi_data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            endpoint = "rfis"
            return self._make_request('POST', endpoint, data=rfi_data)
        except ProcoreAPIError as e:
            raise e
    
    def update_rfi(self, rfi_id: int, rfi_data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            endpoint = f"rfis/{rfi_id}"
            return self._make_request('PUT', endpoint, data=rfi_data)
        except ProcoreAPIError as e:
            raise e

def handle_procore_api_request(input_data: Dict[str, Any]) -> Tuple[str, int]:
    operation_mapping = {
        'retrieve': 'retrieve_rfis',
        'create': 'create_rfi',
        'update': 'update_rfi'
    }
    
    try:
        operation = input_data.get('operation')
        client_id = input_data.get('client_id')
        client_secret = input_data.get('client_secret')
        company_id = input_data.get('company_id')
        rfi_data = input_data.get('rfiData', {})
        
        if not operation:
            return {'error': 'Operation must be specified'}, 400
        if operation not in operation_mapping:
            return {'error': 'Invalid operation type'}, 400
        
        handler = ProcoreAPIHandler(client_id, client_secret, company_id)
        method = getattr(handler, operation_mapping[operation])
        
        if operation == 'retrieve':
            page = rfi_data.get('page', 1)
            response = method(page=page)
        else:
            response = method(rfi_data)
        
        return response, 200

    except ProcoreAPIError as e:
        return {'error': e.message, 'status_code': e.status_code}, e.status_code or 500
    except Exception as e:
        return {'error': str(e)}, 500