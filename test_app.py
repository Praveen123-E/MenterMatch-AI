import unittest
import datetime
from app import create_app
from database import db
from models import User, StudentProfile, MentorProfile, Skill, Interest, UserSkill, UserInterest, MentorExpertise, MentorAvailability

class Phase2ModuleTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

    def test_sowmya_thummala_priority_and_browse(self):
        with self.app.app_context():
            # Login as student
            self.client.post('/student/login', data={'email': 'rahul@gmail.com', 'password': 'password123'}, follow_redirects=True)

            # Test Browse Mentors
            res = self.client.get('/student/mentors')
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"Sowmya Thummala", res.data)
            self.assertIn(b"Browse Mentors", res.data)

            # Test API returns Sowmya Thummala as the very first element
            api_res = self.client.get('/student/api/mentors')
            self.assertEqual(api_res.status_code, 200)
            mentors = api_res.get_json()
            self.assertGreater(len(mentors), 0)
            self.assertEqual(mentors[0]['name'], "Sowmya Thummala")
            print(f"Top Mentor Verified: {mentors[0]['name']} at {mentors[0]['company']}")

    def test_location_filter(self):
        with self.app.app_context():
            self.client.post('/student/login', data={'email': 'rahul@gmail.com', 'password': 'password123'}, follow_redirects=True)
            res = self.client.get('/student/mentors?location=Hyderabad')
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"Hyderabad", res.data)

    def test_availability_calendar_slots(self):
        with self.app.app_context():
            sowmya = User.query.filter(User.name.ilike('%Sowmya%')).first()
            self.assertIsNotNone(sowmya)
            slots = sowmya.availability_slots
            self.assertGreater(len(slots), 0)
            days = [s.day_name for s in slots]
            self.assertIn("Monday", days)
            self.assertIn("Wednesday", days)
            self.assertIn("Saturday", days)

            # Check profile detail view
            res = self.client.get(f'/student/mentors/{sowmya.id}')
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"Availability Calendar Slots", res.data)
            self.assertIn(b"Monday", res.data)

    def test_online_offline_tracking(self):
        with self.app.app_context():
            # Mentor Login sets is_online=True
            login_res = self.client.post('/mentor/login', data={
                'email': 'sowmya.thummala@google.com',
                'password': 'password123'
            }, follow_redirects=True)
            self.assertEqual(login_res.status_code, 200)

            sowmya = User.query.filter_by(email='sowmya.thummala@google.com').first()
            self.assertTrue(sowmya.is_online)
            self.assertIsNotNone(sowmya.last_active)
            formatted_time = sowmya.last_active_formatted
            self.assertIn("-", formatted_time)  # e.g. 23-Aug-2026

            # Mentor Logout sets is_online=False
            logout_res = self.client.get('/logout', follow_redirects=True)
            self.assertEqual(logout_res.status_code, 200)
            sowmya = User.query.filter_by(email='sowmya.thummala@google.com').first()
            self.assertFalse(sowmya.is_online)

if __name__ == '__main__':
    unittest.main()
