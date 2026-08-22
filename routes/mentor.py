from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from routes import mentor_required
from models import MentorProfile

mentor_bp = Blueprint('mentor', __name__, url_prefix='/mentor')

@mentor_bp.route('/dashboard')
@login_required
@mentor_required
def dashboard():
    profile = current_user.mentor_profile
    return render_template('mentor_dashboard.html', user=current_user, profile=profile)

@mentor_bp.route('/api/profile')
@login_required
@mentor_required
def api_profile():
    profile = current_user.mentor_profile
    if profile:
        return jsonify(profile.to_dict())
    return jsonify({"error": "Profile not found"}), 404
