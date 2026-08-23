from flask import Blueprint, render_template, jsonify, request
from models import User, Booking

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
def dashboard():
    """
    Module 10: Admin Monitoring Dashboard.
    Tracks overall platform metrics: Total Students, Total Mentors, Bookings, Accepted, Rejected, Completed, Cancelled.
    """
    total_students = User.query.filter_by(role='student').count()
    total_mentors = User.query.filter_by(role='mentor').count()
    
    all_bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    
    stats = {
        "total_students": total_students,
        "total_mentors": total_mentors,
        "total_bookings": len(all_bookings),
        "pending_sessions": sum(1 for b in all_bookings if b.status == 'pending'),
        "accepted_sessions": sum(1 for b in all_bookings if b.status == 'accepted'),
        "rejected_sessions": sum(1 for b in all_bookings if b.status == 'rejected'),
        "completed_sessions": sum(1 for b in all_bookings if b.status == 'completed'),
        "cancelled_sessions": sum(1 for b in all_bookings if b.status == 'cancelled'),
    }

    if request.args.get('format') == 'json' or request.headers.get('Accept') == 'application/json':
        return jsonify({
            "stats": stats,
            "recent_bookings": [b.to_dict() for b in all_bookings[:20]]
        })

    return render_template(
        'admin_dashboard.html',
        stats=stats,
        recent_bookings=all_bookings[:20]
    )
