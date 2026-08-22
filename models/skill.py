from database import db

class Skill(db.Model):
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    skill_name = db.Column(db.String(100), unique=True, nullable=False, index=True)

    def __repr__(self):
        return f"<Skill {self.skill_name}>"

    def to_dict(self):
        return {
            'id': self.id,
            'skill_name': self.skill_name
        }


class Interest(db.Model):
    __tablename__ = 'interests'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    interest_name = db.Column(db.String(100), unique=True, nullable=False, index=True)

    def __repr__(self):
        return f"<Interest {self.interest_name}>"

    def to_dict(self):
        return {
            'id': self.id,
            'interest_name': self.interest_name
        }


class UserSkill(db.Model):
    __tablename__ = 'user_skills'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)

    skill = db.relationship('Skill', backref=db.backref('user_skills', lazy='dynamic'))

    def __repr__(self):
        return f"<UserSkill user_id={self.user_id} skill_id={self.skill_id}>"


class UserInterest(db.Model):
    __tablename__ = 'user_interests'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    interest_id = db.Column(db.Integer, db.ForeignKey('interests.id', ondelete='CASCADE'), nullable=False)

    interest = db.relationship('Interest', backref=db.backref('user_interests', lazy='dynamic'))

    def __repr__(self):
        return f"<UserInterest user_id={self.user_id} interest_id={self.interest_id}>"


class MentorExpertise(db.Model):
    __tablename__ = 'mentor_expertise'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    expertise_area = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f"<MentorExpertise mentor_id={self.mentor_id} area={self.expertise_area}>"
