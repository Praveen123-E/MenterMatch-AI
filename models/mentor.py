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
        return {
            "name": self.user.name,
            "email": self.user.email,
            "phone": self.user.phone,
            "company": self.company,
            "designation": self.designation,
            "experience": self.experience_years,
            "expertise": expertise_list,
            "skills": skills_list,
            "availability": self.availability,
            "location": self.location,
            "linkedin_url": self.linkedin_url,
            "portfolio_url": self.portfolio_url,
            "bio": self.bio,
            "profile_pic": self.user.profile_picture
        }
