from datetime import datetime, timezone
from database import db

class MentorMatch(db.Model):
    __tablename__ = 'mentor_matches'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mentor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    match_score = db.Column(db.Numeric(5, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    student = db.relationship('User', foreign_keys=[student_id], backref=db.backref('matches_as_student', cascade='all, delete-orphan'))
    mentor = db.relationship('User', foreign_keys=[mentor_id], backref=db.backref('matches_as_mentor', cascade='all, delete-orphan'))

    def __repr__(self):
        return f"<MentorMatch student_id={self.student_id} mentor_id={self.mentor_id} score={self.match_score}>"

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "mentor_id": self.mentor_id,
            "match_score": float(self.match_score),
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class FavoriteMentor(db.Model):
    __tablename__ = 'favorite_mentors'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mentor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    student = db.relationship('User', foreign_keys=[student_id], backref=db.backref('favorites_saved', cascade='all, delete-orphan'))
    mentor = db.relationship('User', foreign_keys=[mentor_id], backref=db.backref('favorited_by', cascade='all, delete-orphan'))

    # Ensure unique student-mentor favorite pair
    __table_args__ = (
        db.UniqueConstraint('student_id', 'mentor_id', name='uq_student_mentor_favorite'),
    )

    def __repr__(self):
        return f"<FavoriteMentor student_id={self.student_id} mentor_id={self.mentor_id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "mentor_id": self.mentor_id,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
