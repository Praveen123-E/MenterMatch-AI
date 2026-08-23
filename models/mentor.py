from database import db

class MentorProfile(db.Model):
    __tablename__ = 'mentor_profiles'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    company = db.Column(db.String(150), nullable=True)
    designation = db.Column(db.String(100), nullable=True)
    experience_years = db.Column(db.Integer, nullable=True)
    availability = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    linkedin_url = db.Column(db.String(255), nullable=True)
    portfolio_url = db.Column(db.String(255), nullable=True)
    bio = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<MentorProfile user_id={self.user_id} company={self.company} designation={self.designation}>"

    def to_dict(self):
        skills_list = [us.skill.skill_name for us in self.user.user_skills if us.skill]
        expertise_list = [me.expertise_area for me in self.user.mentor_expertise]
        availability_slots = [
            {
                "id": slot.id,
                "day_name": slot.day_name,
                "start_time": slot.start_time.strftime('%H:%M'),
                "end_time": slot.end_time.strftime('%H:%M'),
                "formatted": f"{slot.day_name} {slot.time_slot_formatted}"
            }
            for slot in self.user.availability_slots
        ]
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.user.name,
            "email": self.user.email,
            "phone": self.user.phone,
            "company": self.company,
            "designation": self.designation,
            "experience": self.experience_years,
            "expertise": expertise_list,
            "skills": skills_list,
            "availability": self.availability,
            "availability_slots": availability_slots,
            "location": self.location,
            "linkedin_url": self.linkedin_url,
            "portfolio_url": self.portfolio_url,
            "bio": self.bio,
            "profile_pic": self.user.profile_picture,
            "is_online": getattr(self.user, 'is_online', True),
            "last_active": self.user.last_active_formatted
        }


class MentorAvailability(db.Model):
    __tablename__ = 'mentor_availability'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    day_name = db.Column(db.String(20), nullable=False)  # e.g., 'Monday', 'Wednesday', 'Saturday'
    start_time = db.Column(db.Time, nullable=False)      # e.g., 18:00:00
    end_time = db.Column(db.Time, nullable=False)        # e.g., 20:00:00

    def __repr__(self):
        return f"<MentorAvailability mentor_id={self.mentor_id} {self.day_name} {self.start_time}-{self.end_time}>"

    @property
    def time_slot_formatted(self):
        try:
            st = self.start_time.strftime('%I %p').lstrip('0') if self.start_time.minute == 0 else self.start_time.strftime('%I:%M %p').lstrip('0')
            et = self.end_time.strftime('%I %p').lstrip('0') if self.end_time.minute == 0 else self.end_time.strftime('%I:%M %p').lstrip('0')
            return f"{st} - {et}"
        except Exception:
            return f"{self.start_time} - {self.end_time}"

