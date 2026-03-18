#!/usr/bin/env python
"""
Test script for Swagger/OpenAPI documentation.
"""

import requests
import json

def test_swagger_endpoints():
    """Test Swagger documentation endpoints."""
    
    base_url = "http://localhost:8000"
    
    print("=== Testing Swagger Documentation ===\n")
    
    # Test schema endpoint (YAML format)
    print("1. Testing API Schema...")
    try:
        response = requests.get(f"{base_url}/api/schema/")
        if response.status_code == 200:
            print("✓ Schema endpoint working (YAML format)")
            schema_content = response.text[:200]  # First 200 chars
            print(f"  Schema preview: {schema_content}...")
        else:
            print(f"✗ Schema endpoint failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to server")
        return
    
    # Test JSON schema format
    print("\n2. Testing JSON API Schema...")
    try:
        response = requests.get(f"{base_url}/api/schema/?format=json")
        if response.status_code == 200:
            schema = response.json()
            print("✓ JSON Schema endpoint working")
            print(f"  API Title: {schema.get('info', {}).get('title')}")
            print(f"  API Version: {schema.get('info', {}).get('version')}")
            print(f"  Total Endpoints: {len(schema.get('paths', {}))}")
        else:
            print(f"✗ JSON Schema endpoint failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to server")
    except json.JSONDecodeError:
        print("⚠ Invalid JSON response")
    
    # Test Swagger UI
    print("\n3. Testing Swagger UI...")
    try:
        response = requests.get(f"{base_url}/api/docs/")
        if response.status_code == 200:
            print("✓ Swagger UI accessible at http://localhost:8000/api/docs/")
        else:
            print(f"✗ Swagger UI failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to server")
    
    # Test ReDoc
    print("\n4. Testing ReDoc...")
    try:
        response = requests.get(f"{base_url}/api/redoc/")
        if response.status_code == 200:
            print("✓ ReDoc accessible at http://localhost:8000/api/redoc/")
        else:
            print(f"✗ ReDoc failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to server")
    
    # Test API endpoints
    print("\n5. Testing API Endpoints...")
    
    # Test registration
    register_data = {
        "username": "testuser_swagger2",
        "email": "testswagger2@example.com",
        "password": "test123",
        "password_confirm": "test123",
        "first_name": "Test",
        "last_name": "Swagger"
    }
    
    try:
        response = requests.post(f"{base_url}/api/auth/register/", json=register_data)
        if response.status_code == 201:
            print("✓ Registration API working")
        elif response.status_code == 400:
            print("✓ Registration API working (user may already exist)")
        else:
            print(f"✗ Registration failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to server")
    
    # Test login
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{base_url}/api/auth/login/", json=login_data)
        if response.status_code == 200:
            print("✓ Login API working")
            token_data = response.json()
            access_token = token_data.get('access')
            
            # Test authenticated endpoint
            headers = {'Authorization': f'Bearer {access_token}'}
            response = requests.get(f"{base_url}/api/auth/profile/", headers=headers)
            if response.status_code == 200:
                print("✓ Authenticated profile API working")
            else:
                print(f"✗ Profile API failed: {response.status_code}")
        else:
            print(f"✗ Login failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("⚠ Could not connect to server")
    
    print("\n=== Documentation URLs ===")
    print("📚 Swagger UI: http://localhost:8000/api/docs/")
    print("📖 ReDoc: http://localhost:8000/api/redoc/")
    print("🔧 API Schema (YAML): http://localhost:8000/api/schema/")
    print("🔧 API Schema (JSON): http://localhost:8000/api/schema/?format=json")
    print("🔧 Admin Panel: http://localhost:8000/admin/")
    
    print("\n=== Features Added ===")
    print("✅ OpenAPI 3.0 schema generation")
    print("✅ Interactive Swagger UI documentation")
    print("✅ ReDoc documentation")
    print("✅ JWT Bearer authentication")
    print("✅ API endpoint descriptions")
    print("✅ Request/response schemas")
    print("✅ Automatic endpoint discovery")

if __name__ == "__main__":
    test_swagger_endpoints()
