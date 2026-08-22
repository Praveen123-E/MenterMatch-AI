import unittest
from app import create_app
from database import db
from models import User, StudentProfile, MentorProfile, Skill, Interest, UserSkill, UserInterest, MentorExpertise

class Phase1TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

    def test_skills_and_interests_seeded(self):
        with self.app.app_context():
            skills = Skill.query.all()
            self.assertGreater(len(skills), 5, "Skills should be populated")
            skill_names = [s.skill_name for s in skills]
            self.assertIn("Python", skill_names)
            self.assertIn("SQL", skill_names)
            self.assertIn("Flask", skill_names)

            interests = Interest.query.all()
            self.assertGreater(len(interests), 3, "Interests should be populated")
            interest_names = [i.interest_name for i in interests]
            self.assertIn("Artificial Intelligence", interest_names)
            self.assertIn("Machine Learning", interest_names)

    def test_student_registration_and_login(self):
        with self.app.app_context():
            # Test Registration POST
            response = self.client.post('/student/register', data={
                'full_name': 'Rahul',
                'email': 'rahul@gmail.com',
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
                'bio': 'Passionate about AI and data science'
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)
            
            # Verify in DB
            user = User.query.filter_by(email='rahul@gmail.com').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.role, 'student')
            self.assertEqual(user.name, 'Rahul')
            self.assertIsNotNone(user.student_profile)
            
            # Verify Profile JSON matches user's exact specification
            profile_dict = user.student_profile.to_dict()
            self.assertEqual(profile_dict['name'], 'Rahul')
            self.assertEqual(profile_dict['email'], 'rahul@gmail.com')
            self.assertIn('Python', profile_dict['skills'])
            self.assertIn('Flask', profile_dict['skills'])
            self.assertIn('SQL', profile_dict['skills'])
            self.assertIn('AI', profile_dict['interests'])
            self.assertEqual(profile_dict['career_goal'], 'Become Data Scientist')
            self.assertEqual(profile_dict['location'], 'Hyderabad')

    def test_mentor_registration_and_login(self):
        with self.app.app_context():
            # Test Mentor Registration POST
            response = self.client.post('/mentor/register', data={
                'full_name': 'Rahul',
                'email': 'rahul_mentor@google.com',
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
                'bio': 'Experienced engineer helping students prepare for tech careers'
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)

            # Verify in DB
            user = User.query.filter_by(email='rahul_mentor@google.com').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.role, 'mentor')
            self.assertEqual(user.name, 'Rahul')
            self.assertIsNotNone(user.mentor_profile)

            # Verify Profile JSON matches user's exact specification
            profile_dict = user.mentor_profile.to_dict()
            self.assertEqual(profile_dict['name'], 'Rahul')
            self.assertEqual(profile_dict['company'], 'Google')
            self.assertEqual(profile_dict['designation'], 'Senior Software Engineer')
            self.assertEqual(profile_dict['experience'], 8)
            self.assertIn('Backend Development', profile_dict['expertise'])
            self.assertIn('Python', profile_dict['skills'])
            self.assertIn('Flask', profile_dict['skills'])
            self.assertIn('SQL', profile_dict['skills'])
            self.assertIn('System Design', profile_dict['skills'])
            self.assertEqual(profile_dict['availability'], 'Weekends')

if __name__ == '__main__':
    unittest.main()
