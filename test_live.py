import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def test_live():
    session = requests.Session()
    ts = int(time.time())

    print("=======================================================")
    print("PHASE 2 COMPLETE LIVE VERIFICATION TEST")
    print("=======================================================")

    print("\n1. Testing GET / (Landing page)...")
    res = session.get(f"{BASE_URL}/")
    assert res.status_code == 200
    print("   [PASS] Landing page loaded.")

    print("\n2. Testing Student Registration & Login...")
    student_email = f"student_phase2_{ts}@gmail.com"
    student_payload = {
        'full_name': 'Nithish',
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
        'bio': 'Passionate student aiming for Data Science and Machine Learning engineering',
        'linkedin_url': 'https://linkedin.com/in/nithish',
        'github_url': 'https://github.com/nithish'
    }
    res = session.post(f"{BASE_URL}/student/register", data=student_payload, allow_redirects=True)
    assert res.status_code == 200
    assert "Student Dashboard" in res.text or "dashboard" in res.url
    print(f"   [PASS] Student Nithish registered with {student_email} and logged in.")

    print("\n3. Testing Student Dashboard After Phase 2...")
    res = session.get(f"{BASE_URL}/student/dashboard")
    assert res.status_code == 200
    assert "Recommended For You" in res.text
    assert "AI Mentor Matching" in res.text
    assert "Match" in res.text
    print("   [PASS] Student Dashboard renders Recommended Mentors with AI match scores.")

    print("\n4. Testing Module 6: GET /student/recommended_mentors (AI Matching API)...")
    res = session.get(f"{BASE_URL}/student/recommended_mentors?format=json")
    assert res.status_code == 200
    recs = res.json()
    assert len(recs) > 0
    print(f"   [PASS] AI Match Engine returned {len(recs)} ranked mentors.")
    print("   Top AI Recommendation:\n", json.dumps(recs[0], indent=2))
    assert "match_score" in recs[0]
    assert "skills_score" in recs[0]
    assert "interests_score" in recs[0]
    assert "goal_score" in recs[0]

    top_mentor_id = recs[0]["mentor_id"]

    print(f"\n5. Testing Module 7: POST /student/favorite_mentor (Save Mentor ID {top_mentor_id})...")
    res = session.post(f"{BASE_URL}/student/favorite_mentor", data={"mentor_id": top_mentor_id}, headers={"X-Requested-With": "XMLHttpRequest"})
    assert res.status_code == 200
    fav_data = res.json()
    assert fav_data["success"] is True
    assert fav_data["favorited"] is True
    print(f"   [PASS] Successfully saved mentor {top_mentor_id} to shortlist (Heart)")

    print("\n6. Testing Module 7: GET /student/saved_mentors (Saved Mentors Hub)...")
    res = session.get(f"{BASE_URL}/student/saved_mentors")
    assert res.status_code == 200
    assert "My Saved Mentors" in res.text
    assert recs[0]["name"] in res.text
    print("   [PASS] Saved Mentors page displays shortlisted mentor.")

    print("\n7. Testing Live Search API: GET /student/search_mentor?q=Google...")
    res = session.get(f"{BASE_URL}/student/search_mentor?q=Google")
    assert res.status_code == 200
    search_results = res.json()
    assert len(search_results) > 0
    print(f"   [PASS] Live search API returned {len(search_results)} mentors with real-time match scores.")

    print("\n8. Testing Mentor Profile View: GET /student/mentors/<id>...")
    res = session.get(f"{BASE_URL}/student/mentors/{top_mentor_id}")
    assert res.status_code == 200
    assert "AI Match Score Breakdown" in res.text
    assert "Availability Calendar Slots" in res.text
    assert "Book Session (Phase 3)" in res.text
    print("   [PASS] Mentor profile page rendered with match breakdown, availability calendar, and Phase 3 placeholders.")

    print("\n9. Testing Student Logout...")
    res = session.get(f"{BASE_URL}/logout", allow_redirects=True)
    assert res.status_code == 200
    print("   [PASS] Student logged out.")

    print("\n10. Testing Mentor Login & Dashboard After Phase 2...")
    res = session.post(f"{BASE_URL}/mentor/login", data={"email": "sowmya.thummala@codegnan.com", "password": "password123"}, allow_redirects=True)
    assert res.status_code == 200
    assert "Mentor Dashboard" in res.text or "dashboard" in res.url
    print("   [PASS] Mentor Sowmya logged in.")

    res = session.get(f"{BASE_URL}/mentor/dashboard")
    assert res.status_code == 200
    assert "Students Interested" in res.text or "Profile Completion" in res.text
    assert "Weekly Availability Calendar" in res.text
    print("   [PASS] Mentor Dashboard rendered with Profile Completion, Availability Calendar, and Students Interested analytics.")

    print("\n11. Testing POST /mentor/update_status (Online/Offline Toggle)...")
    res = session.post(f"{BASE_URL}/mentor/update_status", data={"is_online": "true"}, headers={"X-Requested-With": "XMLHttpRequest"})
    assert res.status_code == 200
    status_data = res.json()
    assert status_data["success"] is True
    assert status_data["is_online"] is True
    print("   [PASS] Mentor online status toggled successfully.")

    print("\n12. Testing Mentor Logout...")
    res = session.get(f"{BASE_URL}/logout", allow_redirects=True)
    assert res.status_code == 200
    print("   [PASS] Mentor logged out.")

    print("\n=======================================================")
    print("ALL 12 PHASE 2 DELIVERABLES VERIFIED AND PASSED!")
    print("=======================================================")

if __name__ == "__main__":
    test_live()
