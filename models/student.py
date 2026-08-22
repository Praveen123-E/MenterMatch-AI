from database import db

class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    college = db.Column(db.String(150), nullable=True)
    degree = db.Column(db.String(100), nullable=True)
    current_year = db.Column(db.Integer, nullable=True)
    location = db.Column(db.String(100), nullable=True)
    career_goal = db.Column(db.Text, nullable=True)
    linkedin_url = db.Column(db.String(255), nullable=True)
    github_url = db.Column(db.String(255), nullable=True)
    bio = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<StudentProfile user_id={self.user_id} college={self.college}>"

    def to_dict(self):
        skills_list = [us.skill.skill_name for us in self.user.user_skills if us.skill]
        interests_list = [ui.interest.interest_name for ui in self.user.user_interests if ui.interest]
        return {
            "name": self.user.name,
            "email": self.user.email,
            "phone": self.user.phone,
            "college": self.college,
            "degree": self.degree,
            "current_year": self.current_year,
            "location": self.location,
            "skills": skills_list,
            "interests": interests_list,
            "career_goal": self.career_goal,
            "linkedin_url": self.linkedin_url,
            "github_url": self.github_url,
            "bio": self.bio,
            "profile_pic": self.user.profile_picture
        }
