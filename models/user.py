from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from database import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    role = db.Column(db.Enum('student', 'mentor', name='user_roles'), nullable=False)
    name = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    profile_picture = db.Column(db.String(255), nullable=True)
    is_online = db.Column(db.Boolean, default=True)
    last_active = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    mentor_profile = db.relationship('MentorProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    user_skills = db.relationship('UserSkill', backref='user', cascade='all, delete-orphan')
    user_interests = db.relationship('UserInterest', backref='user', cascade='all, delete-orphan')
    mentor_expertise = db.relationship('MentorExpertise', backref='user', cascade='all, delete-orphan')
    availability_slots = db.relationship('MentorAvailability', backref='mentor_user', cascade='all, delete-orphan')

    @property
    def last_active_formatted(self):
        if self.last_active:
            return self.last_active.strftime('%d-%b-%Y %I:%M %p')
        return 'Recently'

    @property
    def full_name(self):
        return self.name or ''

    @property
    def profile_pic(self):
        return self.profile_picture

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def check_password(self, pwd):
        return check_password_hash(self.password, pwd)

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_mentor(self):
        return self.role == 'mentor'

    @property
    def favorite_mentor_ids(self):
        if not self.is_student:
            return set()
        return {fav.mentor_id for fav in self.favorites_saved}

    def is_mentor_favorited(self, mentor_id):
        return mentor_id in self.favorite_mentor_ids

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
