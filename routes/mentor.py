import datetime
from datetime import timezone
from flask import Blueprint, render_template, jsonify, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import db
from routes import mentor_required
from models import User, StudentProfile, MentorProfile, MentorAvailability, FavoriteMentor, MentorMatch, Booking, SessionNote
from services.ai_matcher import calculate_ai_match
from services.notifications import send_booking_accepted_email, send_booking_rejected_email

mentor_bp = Blueprint('mentor', __name__, url_prefix='/mentor')

@mentor_bp.route('/dashboard')
@login_required
@mentor_required
def dashboard():
    profile = current_user.mentor_profile
    slots = current_user.availability_slots
    
    # Calculate Profile Completion Percentage
    completion_score = 0
    checks = [
        bool(current_user.name),
        bool(current_user.email),
        bool(profile and profile.company),
        bool(profile and profile.designation),
        bool(profile and profile.experience_years),
        bool(profile and profile.bio),
        bool(current_user.user_skills),
        bool(current_user.mentor_expertise),
        bool(current_user.availability_slots or (profile and profile.availability)),
        bool(profile and profile.location),
    ]
    completion_score = int((sum(checks) / len(checks)) * 100)

    # Students who favorited / saved this mentor
    favorited_records = FavoriteMentor.query.filter_by(mentor_id=current_user.id).order_by(FavoriteMentor.created_at.desc()).all()
    interested_students = []
    
    favorited_student_ids = set()
    for fav in favorited_records:
        st_user = fav.student
        if st_user and st_user.student_profile:
            favorited_student_ids.add(st_user.id)
            match_info = calculate_ai_match(st_user, current_user)
            interested_students.append({
                "student": st_user,
                "profile": st_user.student_profile,
                "match_score": int(round(match_info["final_score"])),
                "is_favorited_by_student": True,
                "date": fav.created_at.strftime('%d-%b-%Y') if fav.created_at else "Recently"
            })

    # High match potential students (match score >= 75%)
    all_students = User.query.filter_by(role='student').all()
    for st_user in all_students:
        if st_user.id not in favorited_student_ids and st_user.student_profile:
            match_info = calculate_ai_match(st_user, current_user)
            if match_info["final_score"] >= 75.0:
                interested_students.append({
                    "student": st_user,
                    "profile": st_user.student_profile,
                    "match_score": int(round(match_info["final_score"])),
                    "is_favorited_by_student": False,
                    "date": "AI High Match"
                })

    # Sort interested students by match score
    interested_students.sort(key=lambda x: x["match_score"], reverse=True)

    return render_template(
        'mentor_dashboard.html',
        user=current_user,
        profile=profile,
        slots=slots,
        completion_score=completion_score,
        interested_students=interested_students,
        total_interested=len(interested_students)
    )

# --- POST /update_status ---
@mentor_bp.route('/update_status', methods=['POST'])
@login_required
@mentor_required
def update_status():
    """Toggle online/offline status for mentor."""
    status_val = request.form.get('is_online')
    if status_val is not None:
        current_user.is_online = (status_val.lower() in ['true', '1', 'on'])
    else:
        # Toggle
        current_user.is_online = not current_user.is_online

    current_user.last_active = datetime.datetime.now(timezone.utc)
    db.session.commit()

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            "success": True,
            "is_online": current_user.is_online,
            "status_text": "Online" if current_user.is_online else "Offline",
            "last_active": current_user.last_active_formatted
        })

    status_str = "🟢 Online" if current_user.is_online else "⚪ Offline"
    flash(f"Status updated to {status_str}", "info")
    return redirect(url_for('mentor.dashboard'))

# --- POST /update_availability ---
@mentor_bp.route('/update_availability', methods=['POST'])
@login_required
@mentor_required
def update_availability():
    """Update mentor general availability schedule."""
    availability = request.form.get('availability', '').strip()
    if availability and current_user.mentor_profile:
        current_user.mentor_profile.availability = availability
        db.session.commit()
        flash("General availability updated successfully.", "success")
    return redirect(url_for('mentor.dashboard'))

@mentor_bp.route('/availability/add', methods=['POST'])
@login_required
@mentor_required
def add_availability():
    """Add a new weekly availability time slot (Module 4: Availability Calendar)."""
    day_name = request.form.get('day_name', '').strip()
    start_time_str = request.form.get('start_time', '').strip()
    end_time_str = request.form.get('end_time', '').strip()

    if not day_name or not start_time_str or not end_time_str:
        flash("Please provide Day, Start Time, and End Time.", "warning")
        return redirect(url_for('mentor.dashboard'))

    try:
        st_parts = [int(p) for p in start_time_str.split(':')]
        et_parts = [int(p) for p in end_time_str.split(':')]
        st = datetime.time(st_parts[0], st_parts[1])
        et = datetime.time(et_parts[0], et_parts[1])

        if et <= st:
            flash("End time must be after start time.", "danger")
            return redirect(url_for('mentor.dashboard'))

        slot = MentorAvailability(
            mentor_id=current_user.id,
            day_name=day_name,
            start_time=st,
            end_time=et
        )
        db.session.add(slot)
        db.session.commit()
        flash(f"Added availability slot: {day_name} {slot.time_slot_formatted}", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error adding availability slot: {str(e)}", "danger")

    return redirect(url_for('mentor.dashboard'))

@mentor_bp.route('/availability/delete/<int:slot_id>', methods=['POST'])
@login_required
@mentor_required
def delete_availability(slot_id):
    """Delete an availability slot."""
    slot = MentorAvailability.query.filter_by(id=slot_id, mentor_id=current_user.id).first_or_404()
    db.session.delete(slot)
    db.session.commit()
    flash("Availability slot removed.", "info")
    return redirect(url_for('mentor.dashboard'))

@mentor_bp.route('/api/profile')
@login_required
@mentor_required
def api_profile():
    profile = current_user.mentor_profile
    if profile:
        return jsonify(profile.to_dict())
    return jsonify({"error": "Profile not found"}), 404


# --- PHASE 3: MODULE 2, 3, 6, 8, 9 - MENTOR BOOKING DASHBOARD & ACTIONS ---
@mentor_bp.route('/booking_requests')
@login_required
@mentor_required
def booking_requests():
    """
    Module 2 & 6: Mentor Booking Dashboard displaying pending requests, today's sessions, upcoming sessions, and completed sessions.
    """
    status_filter = request.args.get('status', 'all').strip().lower()
    
    query = Booking.query.filter_by(mentor_id=current_user.id)
    if status_filter and status_filter != 'all':
        query = query.filter(Booking.status == status_filter)

    bookings = query.order_by(Booking.booking_date.asc(), Booking.start_time.asc()).all()
    
    all_mentor_bookings = Booking.query.filter_by(mentor_id=current_user.id).all()
    today_date = datetime.date.today()
    
    pending_requests = [b for b in all_mentor_bookings if b.status == 'pending']
    today_sessions = [b for b in all_mentor_bookings if b.booking_date == today_date and b.status == 'accepted']
    upcoming_sessions = [b for b in all_mentor_bookings if b.booking_date > today_date and b.status == 'accepted']
    completed_sessions = [b for b in all_mentor_bookings if b.status == 'completed']

    counts = {
        "all": len(all_mentor_bookings),
        "pending": len(pending_requests),
        "today": len(today_sessions),
        "upcoming": len(upcoming_sessions),
        "accepted": sum(1 for b in all_mentor_bookings if b.status == 'accepted'),
        "completed": len(completed_sessions),
        "rejected": sum(1 for b in all_mentor_bookings if b.status == 'rejected'),
    }

    if request.args.get('format') == 'json' or request.headers.get('Accept') == 'application/json':
        return jsonify([b.to_dict() for b in bookings])

    return render_template(
        'mentor_requests.html',
        bookings=bookings,
        pending_requests=pending_requests,
        today_sessions=today_sessions,
        upcoming_sessions=upcoming_sessions,
        completed_sessions=completed_sessions,
        selected_status=status_filter,
        counts=counts
    )


@mentor_bp.route('/accept_booking', methods=['POST'])
@login_required
@mentor_required
def accept_booking():
    """Module 3: Mentor accepts booking -> UPDATE bookings SET status='accepted' WHERE id=X."""
    req_data = request.get_json(silent=True) or request.form
    booking_id = req_data.get('booking_id')
    if not booking_id:
        if request.is_json:
            return jsonify({"error": "Booking ID required"}), 400
        flash("Booking ID required.", "warning")
        return redirect(url_for('mentor.booking_requests'))

    booking = Booking.query.filter_by(id=int(booking_id), mentor_id=current_user.id).first_or_404()
    
    booking.status = 'accepted'
    db.session.commit()

    # Module 4 - Email 2: Send confirmation email to student
    try:
        send_booking_accepted_email(booking)
    except Exception as mail_err:
        print("Mail notify note:", mail_err)

    msg = f"Booking request from {booking.student.name} accepted!"
    if request.is_json:
        return jsonify({"success": True, "message": msg, "booking": booking.to_dict()})

    flash(msg, "success")
    return redirect(url_for('mentor.booking_requests'))


@mentor_bp.route('/reject_booking', methods=['POST'])
@login_required
@mentor_required
def reject_booking():
    """Module 3: Mentor rejects booking -> UPDATE bookings SET status='rejected' WHERE id=X."""
    req_data = request.get_json(silent=True) or request.form
    booking_id = req_data.get('booking_id')
    reason = (req_data.get('reason') or '').strip()

    if not booking_id:
        if request.is_json:
            return jsonify({"error": "Booking ID required"}), 400
        flash("Booking ID required.", "warning")
        return redirect(url_for('mentor.booking_requests'))

    booking = Booking.query.filter_by(id=int(booking_id), mentor_id=current_user.id).first_or_404()

    booking.status = 'rejected'
    booking.rejection_reason = reason if reason else "Schedule conflict / Unavailable"
    db.session.commit()

    # Module 4 - Email 3: Send rejection email to student
    try:
        send_booking_rejected_email(booking, reason=booking.rejection_reason)
    except Exception as mail_err:
        print("Mail notify note:", mail_err)

    msg = f"Booking request from {booking.student.name} declined."
    if request.is_json:
        return jsonify({"success": True, "message": msg, "booking": booking.to_dict()})

    flash(msg, "info")
    return redirect(url_for('mentor.booking_requests'))


@mentor_bp.route('/mark_completed', methods=['POST'])
@login_required
@mentor_required
def mark_completed():
    """Module 9: Session Completion -> Accepted -> Completed."""
    req_data = request.get_json(silent=True) or request.form
    booking_id = req_data.get('booking_id')
    if not booking_id:
        if request.is_json:
            return jsonify({"error": "Booking ID required"}), 400
        flash("Booking ID required.", "warning")
        return redirect(url_for('mentor.booking_requests'))

    booking = Booking.query.filter_by(id=int(booking_id), mentor_id=current_user.id).first_or_404()

    booking.status = 'completed'
    db.session.commit()

    msg = f"Mentorship session with {booking.student.name} marked as Completed!"
    if request.is_json:
        return jsonify({"success": True, "message": msg, "booking": booking.to_dict()})

    flash(msg, "success")
    return redirect(url_for('mentor.booking_requests'))


@mentor_bp.route('/session_notes', methods=['POST'])
@login_required
@mentor_required
def session_notes():
    """Module 8: Session Notes -> Saves/updates mentor notes in session_notes table."""
    req_data = request.get_json(silent=True) or request.form
    booking_id = req_data.get('booking_id')
    notes_text = (req_data.get('notes') or '').strip()

    if not booking_id or not notes_text:
        err = "Booking ID and notes content required."
        if request.is_json:
            return jsonify({"error": err}), 400
        flash(err, "warning")
        return redirect(url_for('mentor.booking_requests'))

    booking = Booking.query.filter_by(id=int(booking_id), mentor_id=current_user.id).first_or_404()

    # Check if note already exists
    existing_note = SessionNote.query.filter_by(booking_id=booking.id, mentor_id=current_user.id).first()
    if existing_note:
        existing_note.notes = notes_text
    else:
        new_note = SessionNote(
            booking_id=booking.id,
            mentor_id=current_user.id,
            notes=notes_text
        )
        db.session.add(new_note)

    db.session.commit()

    msg = "Session notes saved successfully."
    if request.is_json:
        return jsonify({"success": True, "message": msg})

    flash(msg, "success")
    return redirect(url_for('mentor.booking_requests'))

