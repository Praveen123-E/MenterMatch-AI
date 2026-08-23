import logging
import smtplib
from email.message import EmailMessage
from flask import current_app

logger = logging.getLogger(__name__)

def send_booking_request_email(booking):
    """
    Module 4 - Email 1: Send notification email when a student requests a booking.
    Notifies the mentor (and admin/dump email praveenkumar45304@gmail.com).
    """
    mentor = booking.mentor
    student = booking.student
    
    subject = f"[Mentor Match AI] New Mentorship Request from {student.name}"
    body = (
        f"Hello {mentor.name},\n\n"
        f"You have received a new mentorship session booking request!\n\n"
        f"================ STUDENT DETAILS ================\n"
        f"Student Name:     {student.name}\n"
        f"Student Email:    {student.email}\n"
        f"Student Phone:    {student.phone or 'Not provided'}\n"
        f"================ SESSION DETAILS ================\n"
        f"Mentor:           {mentor.name}\n"
        f"Topic / Goal:     {booking.topic}\n"
        f"Booking Date:     {booking.formatted_date}\n"
        f"Start Time:       {booking.formatted_start_time} ({booking.duration} Minutes)\n"
        f"Status:           PENDING REVIEW\n"
        f"=================================================\n\n"
        f"Action Required:\n"
        f"Please log in to your Mentor Dashboard to Accept or Decline this request:\n"
        f"http://localhost:5000/mentor/booking_requests\n\n"
        f"Best regards,\n"
        f"Mentor Match AI Notification System"
    )
    
    # Send to mentor email and target dump
    _send_email_safe(to_email=mentor.email, subject=subject, body=body)


def send_booking_accepted_email(booking):
    """
    Module 4 - Email 2: Send notification email when mentor accepts the booking.
    Sends full confirmation email directly to the STUDENT (using student.email)
    and also to the mentor/dump (praveenkumar45304@gmail.com).
    """
    mentor = booking.mentor
    student = booking.student
    company_str = f" at {mentor.mentor_profile.company}" if mentor.mentor_profile and mentor.mentor_profile.company else ""
    designation_str = f" ({mentor.mentor_profile.designation})" if mentor.mentor_profile and mentor.mentor_profile.designation else ""

    # --- 1. Email to Student (Retrieved from student details: student.email) ---
    student_subject = f"[Mentor Match AI] Confirmed: {mentor.name} has ACCEPTED your mentorship booking!"
    student_body = (
        f"Hello {student.name},\n\n"
        f"Great news! Your mentorship session request has been ACCEPTED by your mentor.\n\n"
        f"================ MENTOR DETAILS ================\n"
        f"Mentor Name:      {mentor.name}\n"
        f"Designation:      {mentor.mentor_profile.designation if mentor.mentor_profile else 'Mentor'}{company_str}\n"
        f"Mentor Email:     {mentor.email}\n"
        f"Mentor Phone:     {mentor.phone or 'Available in dashboard'}\n"
        f"================ SESSION DETAILS ================\n"
        f"Topic / Focus:    {booking.topic}\n"
        f"Confirmed Date:   {booking.formatted_date}\n"
        f"Time Slot:        {booking.formatted_time_slot}\n"
        f"Duration:         {booking.duration} Minutes\n"
        f"Session Status:   CONFIRMED / SCHEDULED\n"
        f"=================================================\n\n"
        f"Next Steps:\n"
        f"1. Please prepare your questions, code, or resume in advance.\n"
        f"2. You can track this session anytime from your Student Dashboard:\n"
        f"   http://localhost:5000/student/my_bookings\n\n"
        f"Best regards,\n"
        f"Mentor Match AI Team"
    )

    # Dispatches directly to student's email from student details
    _send_email_safe(to_email=student.email, subject=student_subject, body=student_body)


def send_booking_rejected_email(booking, reason=None):
    """
    Module 4 - Email 3: Send notification email when mentor declines the request.
    Sends directly to student (student.email) and dump email.
    """
    mentor = booking.mentor
    student = booking.student

    subject = f"[Mentor Match AI] Update: Mentorship request to {mentor.name} was declined"
    reason_str = f"\nDecline Reason: {reason}" if reason else "\nDecline Reason: Schedule conflict / Unavailable"
    body = (
        f"Hello {student.name},\n\n"
        f"Your mentorship request for {booking.formatted_date} at {booking.formatted_start_time} was declined by {mentor.name}.{reason_str}\n\n"
        f"You can explore other available slots or discover alternative top-matched mentors from your Student Dashboard:\n"
        f"http://localhost:5000/student/dashboard\n\n"
        f"Best regards,\n"
        f"Mentor Match AI Team"
    )

    _send_email_safe(to_email=student.email, subject=subject, body=body)


def _send_email_safe(to_email, subject, body):
    """
    Dispatches email via Gmail SMTP (smtp.gmail.com:587) with TLS and App Password.
    Sends to to_email (e.g. student email / mentor email) and copies NOTIFICATION_DUMP_EMAIL.
    """
    try:
        mail_server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
        mail_port = current_app.config.get('MAIL_PORT', 587)
        mail_username = current_app.config.get('MAIL_USERNAME', 'praveenkumar45304@gmail.com').strip()
        mail_password = current_app.config.get('MAIL_PASSWORD', '').replace(' ', '').strip()
        dump_email = current_app.config.get('NOTIFICATION_DUMP_EMAIL', 'praveenkumar45304@gmail.com').strip()

        # Build recipient list: target recipient (e.g. student email) + dump email
        recipients = set()
        if to_email and '@' in to_email:
            recipients.add(to_email.strip().lower())
        if dump_email and '@' in dump_email:
            recipients.add(dump_email.strip().lower())

        # If App Password is provided, send real live email via Gmail SMTP
        if mail_password and mail_username:
            msg = EmailMessage()
            msg.set_content(body)
            msg['Subject'] = subject
            msg['From'] = mail_username
            msg['To'] = ", ".join(recipients)

            with smtplib.SMTP(mail_server, mail_port, timeout=12) as server:
                server.starttls()
                server.login(mail_username, mail_password)
                server.send_message(msg)

            print(f"\n[GMAIL SMTP LIVE EMAIL SENT] Successfully dispatched to {list(recipients)} | Subject: {subject}\n")
            return True
        else:
            print(f"\n=======================================================")
            print(f"[GMAIL NOTIFICATION (Awaiting App Password in .env)]")
            print(f"Recipients: {list(recipients)}")
            print(f"Subject:    {subject}")
            print(f"Body:\n{body}")
            print(f"=======================================================\n")
            return True

    except Exception as e:
        logger.error(f"Gmail SMTP Send Error: {e}")
        print(f"\n[GMAIL SMTP ERROR] Could not deliver email: {e}")
        print(f"Subject: {subject} | Target: {to_email}")
        return False
