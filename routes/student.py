from flask import Blueprint, render_template, jsonify, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import case, or_, func
from database import db
from routes import student_required
import datetime
from models import User, StudentProfile, MentorProfile, Skill, UserSkill, MentorAvailability, MentorMatch, FavoriteMentor, Booking
from services.ai_matcher import calculate_ai_match, get_recommended_mentors
from services.booking_service import check_booking_conflict
from services.notifications import send_booking_request_email

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    profile = current_user.student_profile
    total_mentors = User.query.filter_by(role='mentor').count()
    online_mentors = User.query.filter_by(role='mentor', is_online=True).count()
    
    # Module 6: Top AI Recommendations for logged-in student
    recommended_mentors = get_recommended_mentors(current_user, limit=3)
    
    # Module 7: Saved Mentors count
    saved_count = len(current_user.favorites_saved)

    # Phase 3: Bookings summary stats
    all_my_bookings = Booking.query.filter_by(student_id=current_user.id).order_by(Booking.created_at.desc()).all()
    upcoming_bookings = [b for b in all_my_bookings if b.status in ['pending', 'accepted']]
    completed_bookings = [b for b in all_my_bookings if b.status == 'completed']

    return render_template(
        'student_dashboard.html',
        user=current_user,
        profile=profile,
        total_mentors=total_mentors,
        online_mentors=online_mentors,
        recommended_mentors=recommended_mentors,
        saved_count=saved_count,
        my_bookings=all_my_bookings,
        upcoming_bookings=upcoming_bookings,
        completed_bookings=completed_bookings
    )

@student_bp.route('/mentors')
@student_bp.route('/browse_mentors')
@login_required
@student_required
def browse_mentors():
    """Browse all available mentors with search, skill, availability, and location filters."""
    search_query = request.args.get('q', '').strip()
    skill_filter = request.args.get('skill', '').strip()
    availability_filter = request.args.get('availability', '').strip()
    location_filter = request.args.get('location', '').strip()
    status_filter = request.args.get('status', '').strip()

    query = User.query.filter_by(role='mentor').join(MentorProfile)

    if search_query:
        query = query.filter(db_search_filter(search_query))

    if location_filter and location_filter != 'all':
        query = query.filter(MentorProfile.location.ilike(f"%{location_filter}%"))

    if availability_filter and availability_filter != 'all':
        query = query.filter(MentorProfile.availability == availability_filter)

    if status_filter == 'online':
        query = query.filter(User.is_online == True)

    # Sowmya Thummala appears first, then by ID
    query = query.order_by(
        case((User.name.ilike('%Sowmya%'), 0), else_=1),
        User.id.asc()
    )

    mentors = query.all()

    if skill_filter and skill_filter != 'all':
        filtered_mentors = []
        for m in mentors:
            skill_names = [us.skill.skill_name.lower() for us in m.user_skills if us.skill]
            if skill_filter.lower() in skill_names:
                filtered_mentors.append(m)
        mentors = filtered_mentors

    all_skills = Skill.query.order_by(Skill.skill_name).all()

    raw_locations = db.session.query(MentorProfile.location).distinct().all()
    all_locations = sorted(list(set([loc[0].strip() for loc in raw_locations if loc[0] and loc[0].strip()])))

    # Compute dynamic AI match scores and favorite status for each mentor
    mentor_cards_data = []
    for m in mentors:
        match_info = calculate_ai_match(current_user, m)
        mentor_cards_data.append({
            "mentor": m,
            "profile": m.mentor_profile,
            "match_score": int(round(match_info["final_score"])),
            "skills_score": int(round(match_info["skills_score"])),
            "interests_score": int(round(match_info["interests_score"])),
            "goal_score": int(round(match_info["goal_score"])),
            "is_favorited": current_user.is_mentor_favorited(m.id)
        })

    return render_template(
        'browse_mentors.html',
        mentor_cards=mentor_cards_data,
        all_skills=all_skills,
        all_locations=all_locations,
        search_query=search_query,
        selected_skill=skill_filter,
        selected_availability=availability_filter,
        selected_location=location_filter,
        selected_status=status_filter,
        total_count=len(mentor_cards_data)
    )

def db_search_filter(search_term):
    term = f"%{search_term}%"
    return or_(
        User.name.ilike(term),
        MentorProfile.company.ilike(term),
        MentorProfile.designation.ilike(term),
        MentorProfile.location.ilike(term),
        MentorProfile.bio.ilike(term)
    )

@student_bp.route('/mentors/<int:mentor_id>')
@login_required
@student_required
def mentor_detail(mentor_id):
    """View full profile of a selected mentor with AI match breakdown and calendar."""
    mentor_user = User.query.filter_by(id=mentor_id, role='mentor').first_or_404()
    profile = mentor_user.mentor_profile
    slots = mentor_user.availability_slots
    
    match_info = calculate_ai_match(current_user, mentor_user)
    is_favorited = current_user.is_mentor_favorited(mentor_id)

    return render_template(
        'mentor_detail.html',
        mentor=mentor_user,
        profile=profile,
        slots=slots,
        match_info=match_info,
        is_favorited=is_favorited
    )

# --- MODULE 6: AI RECOMMENDED MENTORS ---
@student_bp.route('/recommended_mentors')
@login_required
@student_required
def recommended_mentors():
    """AI-powered recommendations page and JSON API."""
    recommendations = get_recommended_mentors(current_user, limit=20)
    
    if request.args.get('format') == 'json' or request.headers.get('Accept') == 'application/json':
        json_results = []
        for rec in recommendations:
            m = rec["mentor"]
            p = rec["profile"]
            json_results.append({
                "mentor_id": m.id,
                "name": m.name,
                "company": p.company if p else "",
                "designation": p.designation if p else "",
                "match_score": rec["match_score"],
                "skills_score": rec["skills_score"],
                "interests_score": rec["interests_score"],
                "goal_score": rec["goal_score"],
                "is_online": m.is_online,
                "is_favorited": rec["is_favorited"]
            })
        return jsonify(json_results)

    return render_template(
        'recommended_mentors.html',
        recommendations=recommendations,
        user=current_user
    )

# --- MODULE 7: FAVORITE / SHORTLIST MENTOR ---
@student_bp.route('/favorite_mentor', methods=['POST'])
@login_required
@student_required
def favorite_mentor():
    """Toggle favorite status for a mentor (AJAX or form POST)."""
    mentor_id = request.form.get('mentor_id') or (request.json.get('mentor_id') if request.is_json else None)
    
    if not mentor_id:
        if request.is_json:
            return jsonify({"error": "Mentor ID required"}), 400
        flash("Mentor ID required", "danger")
        return redirect(request.referrer or url_for('student.browse_mentors'))

    try:
        mentor_id = int(mentor_id)
        mentor_user = User.query.filter_by(id=mentor_id, role='mentor').first_or_404()
        
        fav = FavoriteMentor.query.filter_by(
            student_id=current_user.id,
            mentor_id=mentor_id
        ).first()

        if fav:
            # Unfavorite
            db.session.delete(fav)
            db.session.commit()
            favorited = False
            message = f"Removed {mentor_user.name} from your saved mentors."
        else:
            # Favorite
            new_fav = FavoriteMentor(student_id=current_user.id, mentor_id=mentor_id)
            db.session.add(new_fav)
            db.session.commit()
            favorited = True
            message = f"Saved {mentor_user.name} to your shortlist ❤"

        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                "success": True,
                "favorited": favorited,
                "message": message,
                "mentor_id": mentor_id
            })

        flash(message, "success")
        return redirect(request.referrer or url_for('student.browse_mentors'))

    except Exception as e:
        db.session.rollback()
        if request.is_json:
            return jsonify({"error": str(e)}), 500
        flash(f"Error saving mentor: {str(e)}", "danger")
        return redirect(request.referrer or url_for('student.browse_mentors'))

@student_bp.route('/saved_mentors')
@login_required
@student_required
def saved_mentors():
    """View all shortlisted / favorited mentors."""
    favorites = FavoriteMentor.query.filter_by(student_id=current_user.id).order_by(FavoriteMentor.created_at.desc()).all()
    
    saved_list = []
    for fav in favorites:
        m = fav.mentor
        if m and m.mentor_profile:
            match_info = calculate_ai_match(current_user, m)
            saved_list.append({
                "mentor": m,
                "profile": m.mentor_profile,
                "saved_at": fav.created_at.strftime('%d-%b-%Y') if fav.created_at else "",
                "match_score": int(round(match_info["final_score"])),
                "skills_score": int(round(match_info["skills_score"])),
                "interests_score": int(round(match_info["interests_score"])),
                "goal_score": int(round(match_info["goal_score"]))
            })

    return render_template(
        'saved_mentors.html',
        saved_mentors=saved_list,
        total_saved=len(saved_list)
    )

# --- REAL-TIME SEARCH API ---
@student_bp.route('/search_mentor')
@login_required
@student_required
def search_mentor():
    """Live search API returning mentors with real-time match scores."""
    q = request.args.get('q', '').strip()
    query = User.query.filter_by(role='mentor').join(MentorProfile)
    
    if q:
        query = query.filter(db_search_filter(q))

    mentors = query.all()
    results = []
    for m in mentors:
        match_info = calculate_ai_match(current_user, m)
        results.append({
            "id": m.id,
            "name": m.name,
            "company": m.mentor_profile.company if m.mentor_profile else "",
            "designation": m.mentor_profile.designation if m.mentor_profile else "",
            "location": m.mentor_profile.location if m.mentor_profile else "",
            "experience": m.mentor_profile.experience_years if m.mentor_profile else 0,
            "skills": [us.skill.skill_name for us in m.user_skills if us.skill],
            "match_score": int(round(match_info["final_score"])),
            "is_online": m.is_online,
            "is_favorited": current_user.is_mentor_favorited(m.id)
        })

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return jsonify(results)

@student_bp.route('/api/mentors')
@login_required
@student_required
def api_mentors():
    """JSON API for mentors list."""
    mentors = User.query.filter_by(role='mentor').join(MentorProfile).order_by(
        case((User.name.ilike('%Sowmya%'), 0), else_=1),
        User.id.asc()
    ).all()
    results = []
    for m in mentors:
        if m.mentor_profile:
            d = m.mentor_profile.to_dict()
            match_info = calculate_ai_match(current_user, m)
            d["match_score"] = int(round(match_info["final_score"]))
            d["is_favorited"] = current_user.is_mentor_favorited(m.id)
            results.append(d)
    return jsonify(results)

@student_bp.route('/api/profile')
@login_required
@student_required
def api_profile():
    profile = current_user.student_profile
    if profile:
        return jsonify(profile.to_dict())
    return jsonify({"error": "Profile not found"}), 404


# --- PHASE 3: MODULE 1 & 7 - BOOK SESSION ---
@student_bp.route('/book_session', methods=['POST'])
@login_required
@student_required
def book_session():
    """
    Module 1: Session Booking with Module 7 Conflict Detection & Module 4 Email 1.
    """
    req_data = request.get_json(silent=True) or request.form
    mentor_id = req_data.get('mentor_id')
    booking_date_str = req_data.get('booking_date')
    start_time_str = req_data.get('start_time')
    duration_str = req_data.get('duration', '60')
    topic = (req_data.get('topic') or '').strip()

    if not mentor_id or not booking_date_str or not start_time_str or not topic:
        err_msg = "Please fill in all required fields: Date, Start Time, Topic, and Duration."
        if request.is_json:
            return jsonify({"error": err_msg}), 400
        flash(err_msg, "danger")
        return redirect(request.referrer or url_for('student.browse_mentors'))

    try:
        mentor_id = int(mentor_id)
        duration = int(duration_str)
        
        # Parse Date & Time
        b_date = datetime.datetime.strptime(booking_date_str, '%Y-%m-%d').date()
        st_parts = [int(p) for p in start_time_str.split(':')]
        st_time = datetime.time(st_parts[0], st_parts[1])

        # Validate Date is not in past
        if b_date < datetime.date.today():
            err_msg = "Booking date cannot be in the past."
            if request.is_json:
                return jsonify({"error": err_msg}), 400
            flash(err_msg, "warning")
            return redirect(request.referrer or url_for('student.browse_mentors'))

        mentor_user = User.query.filter_by(id=mentor_id, role='mentor').first_or_404()

        # Module 7: Booking Conflict Detection
        has_conflict, conflict_msg = check_booking_conflict(mentor_id, b_date, st_time, duration)
        if has_conflict:
            if request.is_json:
                return jsonify({"error": conflict_msg}), 400
            flash(conflict_msg, "danger")
            return redirect(request.referrer or url_for('student.browse_mentors'))

        # Create Booking
        booking = Booking(
            student_id=current_user.id,
            mentor_id=mentor_id,
            booking_date=b_date,
            start_time=st_time,
            duration=duration,
            topic=topic,
            status='pending'
        )
        db.session.add(booking)
        db.session.commit()

        # Module 4 - Email 1: Send notification email to mentor
        try:
            send_booking_request_email(booking)
        except Exception as mail_err:
            print("Mail notify note:", mail_err)

        success_msg = f"Booking request sent to {mentor_user.name} for {booking.formatted_date} at {booking.formatted_start_time}!"
        
        if request.is_json:
            return jsonify({
                "success": True,
                "message": success_msg,
                "booking": booking.to_dict()
            })

        flash(success_msg, "success")
        return redirect(url_for('student.my_bookings'))

    except Exception as e:
        db.session.rollback()
        err = f"Error creating booking: {str(e)}"
        if request.is_json:
            return jsonify({"error": err}), 500
        flash(err, "danger")
        return redirect(request.referrer or url_for('student.browse_mentors'))


# --- PHASE 3: MODULE 5 - MY BOOKINGS DASHBOARD ---
@student_bp.route('/my_bookings')
@login_required
@student_required
def my_bookings():
    """Module 5: Student Booking Dashboard displaying pending, accepted, completed, and cancelled sessions."""
    status_filter = request.args.get('status', 'all').strip().lower()
    
    query = Booking.query.filter_by(student_id=current_user.id)
    if status_filter and status_filter != 'all':
        query = query.filter(Booking.status == status_filter)

    bookings = query.order_by(Booking.booking_date.desc(), Booking.start_time.desc()).all()
    
    # Counts for tab badges
    all_my_bookings = Booking.query.filter_by(student_id=current_user.id).all()
    counts = {
        "all": len(all_my_bookings),
        "pending": sum(1 for b in all_my_bookings if b.status == 'pending'),
        "accepted": sum(1 for b in all_my_bookings if b.status == 'accepted'),
        "completed": sum(1 for b in all_my_bookings if b.status == 'completed'),
        "cancelled": sum(1 for b in all_my_bookings if b.status == 'cancelled'),
        "rejected": sum(1 for b in all_my_bookings if b.status == 'rejected'),
    }

    if request.args.get('format') == 'json' or request.headers.get('Accept') == 'application/json':
        return jsonify([b.to_dict() for b in bookings])

    return render_template(
        'my_bookings.html',
        bookings=bookings,
        selected_status=status_filter,
        counts=counts
    )


# --- CANCEL BOOKING ---
@student_bp.route('/cancel_booking', methods=['POST'])
@login_required
@student_required
def cancel_booking():
    """Allows student to cancel their booking."""
    booking_id = request.form.get('booking_id') or (request.json.get('booking_id') if request.is_json else None)
    if not booking_id:
        if request.is_json:
            return jsonify({"error": "Booking ID required"}), 400
        flash("Booking ID required.", "warning")
        return redirect(url_for('student.my_bookings'))

    booking = Booking.query.filter_by(id=int(booking_id), student_id=current_user.id).first_or_404()
    
    if booking.status in ['completed', 'cancelled']:
        msg = f"Cannot cancel session with status '{booking.status}'."
        if request.is_json:
            return jsonify({"error": msg}), 400
        flash(msg, "warning")
        return redirect(url_for('student.my_bookings'))

    booking.status = 'cancelled'
    db.session.commit()

    msg = "Session booking cancelled successfully."
    if request.is_json:
        return jsonify({"success": True, "message": msg, "booking": booking.to_dict()})

    flash(msg, "info")
    return redirect(url_for('student.my_bookings'))

