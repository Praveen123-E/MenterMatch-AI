from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from routes import student_required
from models import StudentProfile

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    profile = current_user.student_profile
    return render_template('student_dashboard.html', user=current_user, profile=profile)

@student_bp.route('/api/profile')
@login_required
@student_required
def api_profile():
    profile = current_user.student_profile
    if profile:
        return jsonify(profile.to_dict())
    return jsonify({"error": "Profile not found"}), 404
