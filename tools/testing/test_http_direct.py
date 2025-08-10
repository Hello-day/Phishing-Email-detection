#!/usr/bin/env python3
"""
Direct HTTP Test
Test different ways to connect to the API
"""

import requests
import json
from urllib.parse import urljoin

def test_different_hosts():
    """Test different host configurations"""
    
    print("🌐 Testing Different Host Configurations...")
    print("-" * 60)
    
    # Different host configurations to try
    hosts = [
        "http://localhost:8000",
        "http://127.0.0.1:8000", 
        "http://0.0.0.0:8000",
    ]
    
    endpoints = [
        "/",
        "/docs",
        "/api/v1/",
        "/api/v1/auth/login"
    ]
    
    for host in hosts:
        print(f"\n🔗 Testing host: {host}")
        
        for endpoint in endpoints:
            url = urljoin(host, endpoint)
            
            try:
                # Try different headers
                headers_configs = [
                    {},  # No special headers
                    {"Host": "localhost:8000"},  # Explicit host header
                    {"Host": "127.0.0.1:8000"},  # IP host header
                    {"User-Agent": "Python-Test-Client"},  # Different user agent
                ]
                
                for i, headers in enumerate(headers_configs):
                    try:
                        if endpoint == "/api/v1/auth/login":
                            # POST request for login
                            data = {
                                "username": "admin@security-center.com",
                                "password": "admin123"
                            }
                            response = requests.post(url, data=data, headers=headers, timeout=5)
                        else:
                            # GET request for others
                            response = requests.get(url, headers=headers, timeout=5)
                        
                        print(f"   {endpoint} (headers {i}): {response.status_code}")
                        
                        if response.status_code == 200:
                            print(f"   ✅ SUCCESS with {endpoint}")
                            if response.text:
                                print(f"   Response preview: {response.text[:100]}...")
                            return True
                        elif response.status_code != 400:
                            print(f"   ⚠️ Different status: {response.status_code}")
                            
                    except Exception as e:
                        print(f"   ❌ Error with headers {i}: {e}")
                        
            except Exception as e:
                print(f"   ❌ Connection error: {e}")
    
    return False

def test_with_session():
    """Test using requests session"""
    
    print(f"\n🔄 Testing with Requests Session...")
    print("-" * 60)
    
    session = requests.Session()
    
    # Set session headers
    session.headers.update({
        "User-Agent": "Python-Test-Client/1.0",
        "Accept": "application/json",
        "Content-Type": "application/json"
    })
    
    try:
        # Try root endpoint
        response = session.get("http://localhost:8000/", timeout=10)
        print(f"Session test - Status: {response.status_code}")
        print(f"Session test - Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("✅ Session test successful!")
            return True
        else:
            print(f"⚠️ Session test returned: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Session test error: {e}")
    
    return False

def test_raw_socket():
    """Test using raw socket connection"""
    
    print(f"\n🔌 Testing Raw Socket Connection...")
    print("-" * 60)
    
    import socket
    
    try:
        # Create socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        
        # Connect to server
        sock.connect(('127.0.0.1', 8000))
        
        # Send HTTP request
        request = (
            "GET / HTTP/1.1\r\n"
            "Host: 127.0.0.1:8000\r\n"
            "Connection: close\r\n"
            "\r\n"
        )
        
        sock.send(request.encode())
        
        # Receive response
        response = sock.recv(4096).decode()
        sock.close()
        
        print("Raw socket response:")
        print(response[:500] + "..." if len(response) > 500 else response)
        
        if "200 OK" in response:
            print("✅ Raw socket test successful!")
            return True
        else:
            print("⚠️ Raw socket test - unexpected response")
            
    except Exception as e:
        print(f"❌ Raw socket error: {e}")
    
    return False

def main():
    """Main test execution"""
    
    print("🚀 Direct HTTP Connection Test")
    print("=" * 70)
    print("Testing different methods to connect to the API server")
    print("=" * 70)
    
    tests = [
        ("Different Host Configurations", test_different_hosts),
        ("Requests Session", test_with_session),
        ("Raw Socket Connection", test_raw_socket),
    ]
    
    success_count = 0
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                success_count += 1
                print(f"✅ {test_name}: PASSED")
            else:
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
    
    print(f"\n{'='*70}")
    print(f"📊 FINAL RESULTS")
    print(f"{'='*70}")
    print(f"Tests passed: {success_count}/{len(tests)}")
    print(f"Success rate: {(success_count/len(tests))*100:.1f}%")
    
    if success_count > 0:
        print(f"🎉 At least one connection method worked!")
        print(f"💡 The server is responding, the issue might be with specific request formats.")
    else:
        print(f"❌ No connection methods worked.")
        print(f"🔧 This suggests a fundamental server configuration issue.")
    
    return success_count > 0

if __name__ == "__main__":
    try:
        result = main()
        exit(0 if result else 1)
    except Exception as e:
        print(f"❌ Test execution error: {e}")
        exit(1)
