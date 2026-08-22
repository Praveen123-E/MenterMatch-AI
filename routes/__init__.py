from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.student_login'))
        if current_user.role != 'student':
            flash("Access denied. This page is restricted to students.", "danger")
            return redirect(url_for('mentor.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def mentor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.mentor_login'))
        if current_user.role != 'mentor':
            flash("Access denied. This page is restricted to mentors.", "danger")
            return redirect(url_for('student.dashboard'))
        return f(*args, **kwargs)
    return decorated_function
