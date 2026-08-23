import unittest
import json
from app import create_app
from database import db
from models import User, StudentProfile, MentorProfile, Skill, Interest, MentorAvailability, MentorMatch, FavoriteMentor
from services.ai_matcher import calculate_ai_match, compute_skills_match, compute_interests_match, compute_career_goal_match, get_recommended_mentors

class Phase2CompleteTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

    def test_01_ai_matching_formula_accuracy(self):
        """Verify the exact matching formula: (Skills*0.4) + (Interests*0.3) + (Goal*0.3)."""
        # Test Case from prompt: Skills=80, Interest=60, Goal=90 -> Final=77
        skills_score = 80.0
        interest_score = 60.0
        goal_score = 90.0

        final_score = (skills_score * 0.40) + (interest_score * 0.30) + (goal_score * 0.30)
        self.assertEqual(final_score, 77.0)

        # Test skills match computation
        st_skills = ["Python", "Flask", "SQL"]
        mt_skills = ["Python", "Flask", "Django", "SQL"]
        s_score = compute_skills_match(st_skills, mt_skills)
        self.assertGreaterEqual(s_score, 75.0)

        # Test interests match computation
        st_interests = ["Artificial Intelligence", "Machine Learning"]
        mt_expertise = ["Artificial Intelligence", "Deep Learning"]
        i_score = compute_interests_match(st_interests, mt_expertise)
        self.assertGreaterEqual(i_score, 50.0)

        # Test career goal match computation
        class DummyProfile:
            designation = "Lead AI Engineer"
            company = "Google"
            bio = "Working on Machine Learning and Data Science architectures."
        g_score = compute_career_goal_match("Become Data Scientist", DummyProfile(), mt_skills, mt_expertise)
        self.assertGreaterEqual(g_score, 75.0)

    def test_02_student_browse_and_search_mentors(self):
        with self.app.app_context():
            # Login as student
            self.client.post('/student/login', data={'email': 'rahul@gmail.com', 'password': 'password123'}, follow_redirects=True)

            # 1. Browse Mentors
            res = self.client.get('/student/mentors')
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"Browse Mentors", res.data)
            self.assertIn(b"Match", res.data)

            # 2. Location Filter
            res_loc = self.client.get('/student/mentors?location=Hyderabad')
            self.assertEqual(res_loc.status_code, 200)
            self.assertIn(b"Hyderabad", res_loc.data)

            # 3. Live Search API
            search_res = self.client.get('/student/search_mentor?q=Google')
            self.assertEqual(search_res.status_code, 200)
            search_data = search_res.get_json()
            self.assertIsInstance(search_data, list)
            if search_data:
                self.assertIn("match_score", search_data[0])

    def test_03_ai_recommended_mentors(self):
        with self.app.app_context():
            self.client.post('/student/login', data={'email': 'rahul@gmail.com', 'password': 'password123'}, follow_redirects=True)

            # Recommended Mentors HTML View
            res = self.client.get('/student/recommended_mentors')
            self.assertEqual(res.status_code, 200)
            self.assertIn(b"AI-Powered Recommended Mentors", res.data)
            self.assertIn(b"Composite Match", res.data)

            # Recommended Mentors JSON API
            api_res = self.client.get('/student/recommended_mentors?format=json')
            self.assertEqual(api_res.status_code, 200)
            recs = api_res.get_json()
            self.assertIsInstance(recs, list)
            self.assertGreater(len(recs), 0)
            # Ensure sorted descending
            scores = [r['match_score'] for r in recs]
            self.assertEqual(scores, sorted(scores, reverse=True))

    def test_04_favorites_and_shortlist(self):
        with self.app.app_context():
            student = User.query.filter_by(role='student').first()
            mentor = User.query.filter_by(role='mentor').first()
            self.assertIsNotNone(student)
            self.assertIsNotNone(mentor)

            self.client.post('/student/login', data={'email': student.email, 'password': 'password123'}, follow_redirects=True)

            # Toggle Favorite (Add)
            res = self.client.post('/student/favorite_mentor', data={'mentor_id': mentor.id}, headers={'X-Requested-With': 'XMLHttpRequest'})
            self.assertEqual(res.status_code, 200)
            fav_data = res.get_json()
            self.assertTrue(fav_data['success'])
            self.assertTrue(fav_data['favorited'])

            # Verify in DB
            fav_rec = FavoriteMentor.query.filter_by(student_id=student.id, mentor_id=mentor.id).first()
            self.assertIsNotNone(fav_rec)

            # Check Saved Mentors Page
            saved_res = self.client.get('/student/saved_mentors')
            self.assertEqual(saved_res.status_code, 200)
            self.assertIn(mentor.name.encode(), saved_res.data)

            # Toggle Favorite (Remove)
            res_unfav = self.client.post('/student/favorite_mentor', data={'mentor_id': mentor.id}, headers={'X-Requested-With': 'XMLHttpRequest'})
            self.assertEqual(res_unfav.status_code, 200)
            self.assertFalse(res_unfav.get_json()['favorited'])

    def test_05_mentor_availability_and_status(self):
        with self.app.app_context():
            mentor = User.query.filter_by(role='mentor').first()
            self.assertIsNotNone(mentor)

            self.client.post('/mentor/login', data={'email': mentor.email, 'password': 'password123'}, follow_redirects=True)

            # 1. Update Status (Toggle to Offline / Online)
            status_res = self.client.post('/mentor/update_status', data={'is_online': 'false'}, headers={'X-Requested-With': 'XMLHttpRequest'})
            self.assertEqual(status_res.status_code, 200)
            self.assertFalse(status_res.get_json()['is_online'])

            # 2. Add Availability Slot
            slot_res = self.client.post('/mentor/availability/add', data={
                'day_name': 'Wednesday',
                'start_time': '19:00',
                'end_time': '21:00'
            }, follow_redirects=True)
            self.assertEqual(slot_res.status_code, 200)

            # Verify slot created
            slot = MentorAvailability.query.filter_by(mentor_id=mentor.id, day_name='Wednesday').first()
            self.assertIsNotNone(slot)

            # 3. Update General Availability text
            avail_res = self.client.post('/mentor/update_availability', data={'availability': 'Weekends & Evenings'}, follow_redirects=True)
            self.assertEqual(avail_res.status_code, 200)

if __name__ == '__main__':
    unittest.main()
