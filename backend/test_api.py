"""
Sample API test file for testing Attendance System APIs
"""

import requests
import json
from datetime import date

BASE_URL = "http://localhost:8000/api"

# Test credentials
TEACHER_USERNAME = "teacher"
TEACHER_PASSWORD = "password123"
STUDENT_USERNAME = "student1"
STUDENT_PASSWORD = "password123"

def test_login():
    """Test user login"""
    print("\n=== Testing Login ===")
    response = requests.post(
        f"{BASE_URL}/auth/login/",
        json={"username": TEACHER_USERNAME, "password": TEACHER_PASSWORD}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Access Token: {data['access'][:50]}...")
    return data['access'], data['refresh']

def test_user_info(token):
    """Test getting user info"""
    print("\n=== Testing User Info ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/users/me/",
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"User: {json.dumps(response.json(), indent=2)}")

def test_list_classes(token):
    """Test listing classes"""
    print("\n=== Testing List Classes ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/classes/",
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"Classes: {json.dumps(response.json(), indent=2)}")
    
    # Return first class ID if available
    data = response.json()
    return data[0]['id'] if data else None

def test_list_students(token, class_id):
    """Test listing students in a class"""
    print("\n=== Testing List Students ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/student-classes/class_students/?class_id={class_id}",
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"Students: {json.dumps(response.json(), indent=2)}")
    
    # Return student IDs
    data = response.json()
    return [student['student'] for student in data]

def test_mark_attendance(token, class_id, student_ids):
    """Test marking attendance"""
    print("\n=== Testing Mark Attendance ===")
    headers = {"Authorization": f"Bearer {token}"}
    
    attendances = [
        {"student_id": student_ids[0], "status": "present"},
        {"student_id": student_ids[1], "status": "absent"},
    ]
    
    payload = {
        "class_id": class_id,
        "date": str(date.today()),
        "attendances": attendances
    }
    
    response = requests.post(
        f"{BASE_URL}/attendance/mark_bulk/",
        headers=headers,
        json=payload
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_daily_attendance(token, class_id):
    """Test getting daily attendance"""
    print("\n=== Testing Daily Attendance ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/attendance/daily/?date={date.today()}&class_id={class_id}",
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"Attendance: {json.dumps(response.json(), indent=2)}")

def test_attendance_report(token):
    """Test getting attendance report"""
    print("\n=== Testing Attendance Report ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/attendance/report/",
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"Report: {json.dumps(response.json(), indent=2)}")

def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("Attendance System API Tests")
    print("=" * 50)
    
    # Test login
    access_token, refresh_token = test_login()
    
    # Test user info
    test_user_info(access_token)
    
    # Test classes
    class_id = test_list_classes(access_token)
    
    if class_id:
        # Test students
        student_ids = test_list_students(access_token, class_id)
        
        if student_ids and len(student_ids) >= 2:
            # Test mark attendance
            test_mark_attendance(access_token, class_id, student_ids)
            
            # Test daily attendance
            test_daily_attendance(access_token, class_id)
    
    # Test attendance report
    test_attendance_report(access_token)
    
    print("\n" + "=" * 50)
    print("All tests completed!")
    print("=" * 50)

if __name__ == "__main__":
    run_all_tests()
