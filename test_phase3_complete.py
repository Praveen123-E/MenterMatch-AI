import unittest
import json
import datetime
from app import create_app
from database import db
from models import User, Booking, SessionNote, MentorProfile, StudentProfile

class Phase3CompleteTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        with self.app.app_context():
            # Clean up test session notes and bookings to ensure idempotent testing
            SessionNote.query.delete()
            Booking.query.delete()
            db.session.commit()

    def test_01_complete_phase3_booking_workflow(self):
        with self.app.app_context():
            student = User.query.filter_by(role='student').first()
            mentor = User.query.filter_by(role='mentor').first()
            self.assertIsNotNone(student)
            self.assertIsNotNone(mentor)

            # --- Step 1: Student Log In & Book Session (Module 1) ---
            self.client.post('/student/login', data={'email': student.email, 'password': 'password123'}, follow_redirects=True)

            target_date_str = (datetime.date.today() + datetime.timedelta(days=2)).strftime('%Y-%m-%d')
            
            book_res = self.client.post('/student/book_session', json={
                'mentor_id': mentor.id,
                'booking_date': target_date_str,
                'start_time': '19:00',
                'duration': '60',
                'topic': 'Flask Project Guidance & Code Review'
            })

            self.assertEqual(book_res.status_code, 200)
            book_data = book_res.get_json()
            self.assertTrue(book_data['success'])
            booking_id = book_data['booking']['id']

            # Verify in DB
            b = db.session.get(Booking, booking_id)
            self.assertIsNotNone(b)
            self.assertEqual(b.status, 'pending')
            self.assertEqual(b.topic, 'Flask Project Guidance & Code Review')

            # --- Step 2: Conflict Detection (Module 7) ---
            # Attempt to book the exact same overlapping slot (19:00 to 20:00)
            conflict_res = self.client.post('/student/book_session', json={
                'mentor_id': mentor.id,
                'booking_date': target_date_str,
                'start_time': '19:30',
                'duration': '30',
                'topic': 'Overlapping Request Test'
            })

            self.assertEqual(conflict_res.status_code, 400)
            self.assertIn("Time slot unavailable", conflict_res.get_json()['error'])

            # --- Step 3: Student Booking Dashboard (Module 5) ---
            student_dash = self.client.get('/student/my_bookings')
            self.assertEqual(student_dash.status_code, 200)
            self.assertIn(b"Flask Project Guidance", student_dash.data)

            # --- Step 4: Mentor Log In & Review Request (Module 2) ---
            self.client.get('/logout', follow_redirects=True)
            self.client.post('/mentor/login', data={'email': mentor.email, 'password': 'password123'}, follow_redirects=True)

            requests_view = self.client.get('/mentor/booking_requests')
            self.assertEqual(requests_view.status_code, 200)
            self.assertIn(b"Mentorship Booking Requests", requests_view.data)

            # --- Step 5: Mentor Accepts Booking (Module 3 & 4 Email 2) ---
            accept_res = self.client.post('/mentor/accept_booking', json={'booking_id': booking_id})
            self.assertEqual(accept_res.status_code, 200)
            self.assertTrue(accept_res.get_json()['success'])

            # Verify DB updated to accepted
            b_updated = db.session.get(Booking, booking_id)
            self.assertEqual(b_updated.status, 'accepted')

            # --- Step 6: Session Notes (Module 8) ---
            note_res = self.client.post('/mentor/session_notes', json={
                'booking_id': booking_id,
                'notes': 'Student has solid Python basics. Recommended learning Flask RESTful endpoints.'
            })

            self.assertEqual(note_res.status_code, 200)
            self.assertTrue(note_res.get_json()['success'])

            # Verify Note saved
            note = SessionNote.query.filter_by(booking_id=booking_id).first()
            self.assertIsNotNone(note)
            self.assertIn("Flask RESTful", note.notes)

            # --- Step 7: Mark Completed (Module 9) ---
            complete_res = self.client.post('/mentor/mark_completed', json={'booking_id': booking_id})
            self.assertEqual(complete_res.status_code, 200)

            b_completed = db.session.get(Booking, booking_id)
            self.assertEqual(b_completed.status, 'completed')

            # --- Step 8: Admin Monitoring Dashboard (Module 10) ---
            admin_res = self.client.get('/admin/dashboard?format=json')
            self.assertEqual(admin_res.status_code, 200)
            admin_data = admin_res.get_json()
            self.assertIn("stats", admin_data)
            self.assertGreater(admin_data["stats"]["total_bookings"], 0)
            self.assertGreaterEqual(admin_data["stats"]["completed_sessions"], 1)

    def test_02_mentor_rejection_workflow(self):
        with self.app.app_context():
            student = User.query.filter_by(role='student').first()
            mentor = User.query.filter_by(role='mentor').first()

            target_date_str = (datetime.date.today() + datetime.timedelta(days=5)).strftime('%Y-%m-%d')
            
            self.client.post('/student/login', data={'email': student.email, 'password': 'password123'}, follow_redirects=True)
            book_res = self.client.post('/student/book_session', json={
                'mentor_id': mentor.id,
                'booking_date': target_date_str,
                'start_time': '18:00',
                'duration': '45',
                'topic': 'Career Advice'
            })

            self.assertEqual(book_res.status_code, 200)
            booking_id = book_res.get_json()['booking']['id']

            # Mentor Rejects
            self.client.get('/logout', follow_redirects=True)
            self.client.post('/mentor/login', data={'email': mentor.email, 'password': 'password123'}, follow_redirects=True)
            reject_res = self.client.post('/mentor/reject_booking', json={
                'booking_id': booking_id,
                'reason': 'Already booked for conference'
            })

            self.assertEqual(reject_res.status_code, 200)
            b = db.session.get(Booking, booking_id)
            self.assertEqual(b.status, 'rejected')
            self.assertEqual(b.rejection_reason, 'Already booked for conference')

if __name__ == '__main__':
    unittest.main()
