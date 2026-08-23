import datetime
from database import db
from models import Booking, User

def check_booking_conflict(mentor_id, booking_date, start_time, duration):
    """
    Module 7: Booking Conflict Detection
    Prevents double booking by checking overlapping time windows for a mentor on a specific date.
    Returns (True, message) if a conflict exists, or (False, None) if slot is available.
    """
    # Calculate proposed time range
    dummy_date = datetime.date.today()
    start_dt = datetime.datetime.combine(dummy_date, start_time)
    end_dt = start_dt + datetime.timedelta(minutes=duration)
    end_time = end_dt.time()

    # Query active bookings (pending or accepted) for this mentor on this date
    existing_bookings = Booking.query.filter(
        Booking.mentor_id == mentor_id,
        Booking.booking_date == booking_date,
        Booking.status.in_(['pending', 'accepted'])
    ).all()

    for b in existing_bookings:
        b_start_dt = datetime.datetime.combine(dummy_date, b.start_time)
        b_end_dt = b_start_dt + datetime.timedelta(minutes=b.duration)
        b_end_time = b_end_dt.time()

        # Check overlap: (StartA < EndB) and (EndA > StartB)
        if start_time < b_end_time and end_time > b.start_time:
            time_slot_str = f"{b.formatted_start_time} - {b_end_time.strftime('%I:%M %p').lstrip('0')}"
            return True, f"Time slot unavailable: Mentor already has a session scheduled ({time_slot_str}) at this time."

    return False, None
