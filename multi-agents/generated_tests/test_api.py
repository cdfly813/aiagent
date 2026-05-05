import pytest
import requests
from typing import Dict, Any

class TestUserManagementAPI:
    """Generated test cases for UserManagementAPI"""
    
    def setup_method(self):
        """Setup test environment"""
        self.base_url = "http://localhost:8000"
        self.headers = {'Content-Type': 'application/json'}
        
    def test_test_get__users_success(self):
        """Test: Test successful GET /users"""
                url = f"{self.base_url}/users"
        response = requests.get(url, headers=self.headers)
        assert response.status_code == 200


    def test_test_post__users_success(self):
        """Test: Test successful POST /users"""
                url = f"{self.base_url}/users"
        response = requests.post(url, headers=self.headers)
        assert response.status_code == 201


    def test_test_post__users_invalid_body(self):
        """Test: Test POST /users with invalid request body"""
                url = f"{self.base_url}/users"
        response = requests.post(url, headers=self.headers, json={'invalid': 'data'})
        assert response.status_code == 400


    def test_test_get__users_userId_success(self):
        """Test: Test successful GET /users/{userId}"""
                url = f"{self.base_url}/users/{userId}"
        response = requests.get(url, headers=self.headers)
        assert response.status_code == 200


    def test_test_put__users_userId_success(self):
        """Test: Test successful PUT /users/{userId}"""
                url = f"{self.base_url}/users/{userId}"
        response = requests.put(url, headers=self.headers)
        assert response.status_code == 200


    def test_test_put__users_userId_invalid_body(self):
        """Test: Test PUT /users/{userId} with invalid request body"""
                url = f"{self.base_url}/users/{userId}"
        response = requests.put(url, headers=self.headers, json={'invalid': 'data'})
        assert response.status_code == 400


    def test_test_delete__users_userId_success(self):
        """Test: Test successful DELETE /users/{userId}"""
                url = f"{self.base_url}/users/{userId}"
        response = requests.delete(url, headers=self.headers)
        assert response.status_code == 204
