import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def test_live():
    session = requests.Session()
    ts = int(time.time())

    print("1. Testing GET / (Landing page)...")
    res = session.get(f"{BASE_URL}/")
    assert res.status_code == 200
    print("   [PASS] Landing page loaded.")

    print("\n2. Testing GET /api/skills & /api/interests...")
    res = session.get(f"{BASE_URL}/api/skills")
    assert res.status_code == 200
    skills = res.json()
    print(f"   [PASS] Fetched {len(skills)} skills.")

    res = session.get(f"{BASE_URL}/api/interests")
    assert res.status_code == 200
    interests = res.json()
    print(f"   [PASS] Fetched {len(interests)} interests.")

    print("\n3. Testing Student Registration (Rahul)...")
    student_email = f"rahul_student_{ts}@gmail.com"
    student_payload = {
        'full_name': 'Rahul',
        'email': student_email,
        'password': 'password123',
        'confirm_password': 'password123',
        'phone_number': '+91 9876543210',
        'location': 'Hyderabad',
        'college': 'IIT Hyderabad',
        'degree': 'B.Tech CS',
        'current_year': '3',
        'career_goal': 'Become Data Scientist',
        'skills': 'Python, Flask, SQL',
        'interests': 'AI, Machine Learning',
        'bio': 'Passionate student aiming for AI engineering',
        'linkedin_url': 'https://linkedin.com/in/rahul',
        'github_url': 'https://github.com/rahul'
    }
    res = session.post(f"{BASE_URL}/student/register", data=student_payload, allow_redirects=True)
    assert res.status_code == 200
    assert "Student Dashboard" in res.text or "dashboard" in res.url
    print(f"   [PASS] Student Rahul registered with {student_email} and logged in.")

    print("\n4. Testing Student Profile API...")
    res = session.get(f"{BASE_URL}/student/api/profile")
    assert res.status_code == 200
    profile_data = res.json()
    print("   Student JSON Output:\n", json.dumps(profile_data, indent=2))
    assert profile_data["name"] == "Rahul"
    assert profile_data["email"] == student_email
    assert "Python" in profile_data["skills"]
    assert "SQL" in profile_data["skills"]
    assert "Flask" in profile_data["skills"]
    assert "AI" in profile_data["interests"]
    assert profile_data["career_goal"] == "Become Data Scientist"
    assert profile_data["location"] == "Hyderabad"
    print("   [PASS] Student JSON matches exact specification.")

    print("\n5. Testing Logout...")
    res = session.get(f"{BASE_URL}/logout", allow_redirects=True)
    assert res.status_code == 200
    print("   [PASS] Logged out.")

    print("\n6. Testing Mentor Registration (Rahul from Google)...")
    mentor_email = f"rahul_mentor_{ts}@google.com"
    mentor_payload = {
        'full_name': 'Rahul',
        'email': mentor_email,
        'password': 'password123',
        'confirm_password': 'password123',
        'phone_number': '+91 9876543211',
        'location': 'Hyderabad',
        'current_company': 'Google',
        'designation': 'Senior Software Engineer',
        'experience': '8',
        'availability': 'Weekends',
        'expertise': 'Backend Development',
        'skills': 'Python, Flask, SQL, System Design',
        'bio': 'Senior Software Engineer with 8 years building scalable systems.',
        'linkedin_url': 'https://linkedin.com/in/rahulmentor',
        'portfolio_url': 'https://rahul.dev'
    }
    res = session.post(f"{BASE_URL}/mentor/register", data=mentor_payload, allow_redirects=True)
    assert res.status_code == 200
    assert "Mentor Dashboard" in res.text or "dashboard" in res.url
    print(f"   [PASS] Mentor Rahul registered with {mentor_email} and logged in.")

    print("\n7. Testing Mentor Profile API...")
    res = session.get(f"{BASE_URL}/mentor/api/profile")
    assert res.status_code == 200
    mentor_profile_data = res.json()
    print("   Mentor JSON Output:\n", json.dumps(mentor_profile_data, indent=2))
    assert mentor_profile_data["name"] == "Rahul"
    assert mentor_profile_data["email"] == mentor_email
    assert mentor_profile_data["company"] == "Google"
    assert mentor_profile_data["designation"] == "Senior Software Engineer"
    assert mentor_profile_data["experience"] == 8
    assert "Backend Development" in mentor_profile_data["expertise"]
    assert "Python" in mentor_profile_data["skills"]
    assert "SQL" in mentor_profile_data["skills"]
    assert "Flask" in mentor_profile_data["skills"]
    assert "System Design" in mentor_profile_data["skills"]
    assert mentor_profile_data["availability"] == "Weekends"
    print("   [PASS] Mentor JSON matches exact specification.")

    print("\n=======================================================")
    print("ALL TESTS PASSED WITH EXACT SCHEMA MATCH!")
    print("=======================================================")

if __name__ == "__main__":
    test_live()
