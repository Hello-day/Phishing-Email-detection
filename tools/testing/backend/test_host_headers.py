#!/usr/bin/env python3
"""
Test Host Header Requirements
Test different host header configurations to understand the validation
"""

import requests
import socket
import time

def test_host_headers():
    """Test different host header configurations"""
    
    print("🔍 Testing Host Header Requirements")
    print("=" * 50)
    
    # Wait for server to be ready
    time.sleep(2)
    
    # Test cases with different host headers
    test_cases = [
        {
            "name": "No Host Header",
            "url": "http://localhost:8000/",
            "headers": {},
            "description": "Request without Host header"
        },
        {
            "name": "Correct Host Header",
            "url": "http://localhost:8000/",
            "headers": {"Host": "localhost:8000"},
            "description": "Request with correct Host header"
        },
        {
            "name": "IP Host Header",
            "url": "http://127.0.0.1:8000/",
            "headers": {"Host": "127.0.0.1:8000"},
            "description": "Request with IP Host header"
        },
        {
            "name": "Wildcard Host Header",
            "url": "http://localhost:8000/",
            "headers": {"Host": "0.0.0.0:8000"},
            "description": "Request with wildcard Host header"
        },
        {
            "name": "Different Port Host Header",
            "url": "http://localhost:8000/",
            "headers": {"Host": "localhost:3005"},
            "description": "Request with different port (proxy scenario)"
        },
        {
            "name": "Invalid Host Header",
            "url": "http://localhost:8000/",
            "headers": {"Host": "invalid-host:8000"},
            "description": "Request with invalid Host header"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🧪 {test_case['name']}")
        print(f"   {test_case['description']}")
        
        try:
            response = requests.get(
                test_case["url"],
                headers=test_case["headers"],
                timeout=5
            )
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"   ✅ SUCCESS")
                try:
                    data = response.json()
                    print(f"   Response: {data}")
                except:
                    print(f"   Response: {response.text[:100]}...")
            else:
                print(f"   ❌ FAILED")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {e}")

def test_raw_http():
    """Test with raw HTTP to understand the exact protocol behavior"""
    
    print(f"\n🔌 Testing Raw HTTP Protocol")
    print("=" * 50)
    
    test_requests = [
        {
            "name": "HTTP/1.1 with Host",
            "request": "GET / HTTP/1.1\r\nHost: localhost:8000\r\nConnection: close\r\n\r\n"
        },
        {
            "name": "HTTP/1.1 without Host",
            "request": "GET / HTTP/1.1\r\nConnection: close\r\n\r\n"
        },
        {
            "name": "HTTP/1.0 without Host",
            "request": "GET / HTTP/1.0\r\nConnection: close\r\n\r\n"
        },
        {
            "name": "HTTP/1.1 with IP Host",
            "request": "GET / HTTP/1.1\r\nHost: 127.0.0.1:8000\r\nConnection: close\r\n\r\n"
        }
    ]
    
    for test_req in test_requests:
        print(f"\n🧪 {test_req['name']}")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect(('127.0.0.1', 8000))
            
            sock.send(test_req["request"].encode())
            response = sock.recv(4096).decode()
            sock.close()
            
            lines = response.split('\n')
            status_line = lines[0] if lines else "No response"
            
            print(f"   Status: {status_line.strip()}")
            
            if "200 OK" in status_line:
                print(f"   ✅ SUCCESS")
            elif "400" in status_line:
                print(f"   ❌ BAD REQUEST")
                # Look for specific error message
                for line in lines:
                    if "Invalid host header" in line or "Missing mandatory Host" in line:
                        print(f"   Error: {line.strip()}")
            else:
                print(f"   ⚠️ UNEXPECTED: {status_line}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {e}")

def main():
    """Main test execution"""
    
    print("🔍 Host Header Validation Analysis")
    print("=" * 70)
    print("Testing to understand the exact source of 'Invalid host header' error")
    print("=" * 70)
    
    # Test with requests library
    test_host_headers()
    
    # Test with raw HTTP
    test_raw_http()
    
    print(f"\n" + "=" * 70)
    print(f"📊 ANALYSIS COMPLETE")
    print(f"=" * 70)
    print(f"🎯 Key findings:")
    print(f"   - If HTTP/1.1 without Host fails: Protocol-level validation")
    print(f"   - If specific Host values fail: Application-level validation")
    print(f"   - If all requests fail: Server configuration issue")

if __name__ == "__main__":
    main()
