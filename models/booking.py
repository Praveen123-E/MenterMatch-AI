import datetime
from datetime import timezone
from database import db

class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mentor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    duration = db.Column(db.Integer, nullable=False, default=60)  # In minutes (30, 45, 60)
    topic = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Enum('pending', 'accepted', 'rejected', 'completed', 'cancelled', name='booking_status_enum'), default='pending', nullable=False)
    rejection_reason = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.datetime.now(timezone.utc))

    student = db.relationship('User', foreign_keys=[student_id], backref=db.backref('bookings_as_student', cascade='all, delete-orphan'))
    mentor = db.relationship('User', foreign_keys=[mentor_id], backref=db.backref('bookings_as_mentor', cascade='all, delete-orphan'))
    notes = db.relationship('SessionNote', backref='booking', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Booking {self.id} Student={self.student_id} Mentor={self.mentor_id} Status={self.status}>"

    @property
    def end_time(self):
        """Calculates end time based on start_time + duration minutes."""
        dt = datetime.datetime.combine(datetime.date.today(), self.start_time)
        end_dt = dt + datetime.timedelta(minutes=self.duration)
        return end_dt.time()

    @property
    def formatted_date(self):
        return self.booking_date.strftime('%d-%b-%Y') if self.booking_date else ""

    @property
    def formatted_start_time(self):
        if not self.start_time:
            return ""
        return self.start_time.strftime('%I:%M %p').lstrip('0')

    @property
    def formatted_time_slot(self):
        if not self.start_time:
            return ""
        st = self.start_time.strftime('%I:%M %p').lstrip('0')
        et = self.end_time.strftime('%I:%M %p').lstrip('0')
        return f"{st} - {et} ({self.duration} Mins)"

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_name": self.student.name if self.student else "",
            "mentor_id": self.mentor_id,
            "mentor_name": self.mentor.name if self.mentor else "",
            "booking_date": str(self.booking_date),
            "start_time": str(self.start_time),
            "end_time": str(self.end_time),
            "duration": self.duration,
            "topic": self.topic,
            "status": self.status,
            "rejection_reason": self.rejection_reason,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class SessionNote(db.Model):
    __tablename__ = 'session_notes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id', ondelete='CASCADE'), nullable=False)
    mentor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    notes = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.datetime.now(timezone.utc))

    mentor = db.relationship('User', foreign_keys=[mentor_id], backref=db.backref('session_notes_written', cascade='all, delete-orphan'))

    def __repr__(self):
        return f"<SessionNote booking_id={self.booking_id} mentor_id={self.mentor_id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "booking_id": self.booking_id,
            "mentor_id": self.mentor_id,
            "notes": self.notes,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
