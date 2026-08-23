import os
import uuid
from datetime import datetime, timezone
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from database import db
from database.seed import get_or_create_skill, get_or_create_interest
from models import User, StudentProfile, MentorProfile, Skill, Interest, UserSkill, UserInterest, MentorExpertise

auth_bp = Blueprint('auth', __name__)

def allowed_file(filename):
    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'webp', 'gif'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def save_profile_picture(file):
    if file and file.filename != '' and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_name = f"{uuid.uuid4().hex[:10]}_{filename}"
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        file.save(os.path.join(upload_folder, unique_name))
        return unique_name
    return None

def parse_tag_list(raw_input):
    """Parses list of strings from form input (comma-separated or list)."""
    if not raw_input:
        return []
    if isinstance(raw_input, list):
        items = []
        for item in raw_input:
            items.extend([t.strip() for t in item.split(',') if t.strip()])
        return items
    return [t.strip() for t in raw_input.split(',') if t.strip()]


# --- LANDING PAGE ---
@auth_bp.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'mentor':
            return redirect(url_for('mentor.dashboard'))
    return render_template('index.html')


# --- STUDENT AUTHENTICATION ---
@auth_bp.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if current_user.is_authenticated:
        return redirect(url_for('student.dashboard') if current_user.is_student else url_for('mentor.dashboard'))
    
    if request.method == 'POST':
        # 1. Base User Fields
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone_number', '').strip()
        location = request.form.get('location', '').strip()
        bio = request.form.get('bio', '').strip()
        linkedin_url = request.form.get('linkedin_url', '').strip()

        # 2. Student-Specific Fields
        college = request.form.get('college', '').strip()
        degree = request.form.get('degree', '').strip()
        current_year_str = request.form.get('current_year', '1').strip()
        career_goal = request.form.get('career_goal', '').strip()
        github_url = request.form.get('github_url', '').strip()

        # 3. Skills and Interests
        skills_raw = request.form.getlist('skills') or request.form.get('skills_input', '')
        interests_raw = request.form.getlist('interests') or request.form.get('interests_input', '')
        
        skill_names = parse_tag_list(skills_raw)
        interest_names = parse_tag_list(interests_raw)

        # Basic Validation
        if not full_name or not email or not password or not phone or not college or not degree or not location or not career_goal:
            flash("Please fill in all mandatory fields.", "danger")
            return render_template('student_register.html', form_data=request.form)

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('student_register.html', form_data=request.form)

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template('student_register.html', form_data=request.form)

        if not skill_names:
            flash("Please select or enter at least one skill.", "warning")
            return render_template('student_register.html', form_data=request.form)

        if not interest_names:
            flash("Please select or enter at least one interest area.", "warning")
            return render_template('student_register.html', form_data=request.form)

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash(f"An account with email {email} already exists as {existing_user.role}. Please log in.", "warning")
            return redirect(url_for('auth.student_login'))

        # Handle Profile Picture Upload
        profile_pic_file = request.files.get('profile_pic')
        saved_pic_name = save_profile_picture(profile_pic_file)

        try:
            current_year = int(current_year_str)
        except ValueError:
            current_year = 1

        try:
            # 1. Insert into users
            user = User(
                role='student',
                name=full_name,
                email=email,
                phone=phone,
                profile_picture=saved_pic_name
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()  # Populates user.id

            # 2. Insert into student_profiles
            student_profile = StudentProfile(
                user_id=user.id,
                college=college,
                degree=degree,
                current_year=current_year,
                location=location,
                career_goal=career_goal,
                linkedin_url=linkedin_url,
                github_url=github_url,
                bio=bio
            )
            db.session.add(student_profile)

            # 3. Insert skills into user_skills
            for name in skill_names:
                skill_obj = get_or_create_skill(name)
                if skill_obj:
                    user_skill = UserSkill(user_id=user.id, skill_id=skill_obj.id)
                    db.session.add(user_skill)

            # 4. Insert interests into user_interests
            for name in interest_names:
                interest_obj = get_or_create_interest(name)
                if interest_obj:
                    user_interest = UserInterest(user_id=user.id, interest_id=interest_obj.id)
                    db.session.add(user_interest)

            db.session.commit()

            flash("Student registration successful! Welcome to Mentor Match AI.", "success")
            login_user(user)
            return redirect(url_for('student.dashboard'))

        except Exception as e:
            db.session.rollback()
            flash(f"An error occurred during registration: {str(e)}", "danger")
            return render_template('student_register.html', form_data=request.form)

    skills_list = Skill.query.order_by(Skill.skill_name).all()
    return render_template('student_register.html', available_skills=skills_list)


@auth_bp.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if current_user.is_authenticated:
        return redirect(url_for('student.dashboard') if current_user.is_student else url_for('mentor.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return render_template('student_login.html', email=email)

        if user.role != 'student':
            flash(f"This email is registered as a {user.role.capitalize()}. Please use Mentor Login.", "info")
            return redirect(url_for('auth.mentor_login'))

        login_user(user)
        flash(f"Welcome back, {user.name}!", "success")
        next_page = request.args.get('next')
        return redirect(next_page or url_for('student.dashboard'))

    return render_template('student_login.html')


# --- MENTOR AUTHENTICATION ---
@auth_bp.route('/mentor/register', methods=['GET', 'POST'])
def mentor_register():
    if current_user.is_authenticated:
        return redirect(url_for('mentor.dashboard') if current_user.is_mentor else url_for('student.dashboard'))

    if request.method == 'POST':
        # 1. Base User Fields
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone_number', '').strip()
        location = request.form.get('location', '').strip()
        bio = request.form.get('bio', '').strip()
        linkedin_url = request.form.get('linkedin_url', '').strip()

        # 2. Mentor-Specific Fields
        company = request.form.get('current_company', '').strip()
        designation = request.form.get('designation', '').strip()
        experience_str = request.form.get('experience', '1').strip()
        availability = request.form.get('availability', 'Weekends').strip()
        portfolio_url = request.form.get('portfolio_url', '').strip()

        # 3. Multi-Selects (Skills, Expertise)
        skills_raw = request.form.getlist('skills') or request.form.get('skills_input', '')
        expertise_raw = request.form.getlist('expertise') or request.form.get('expertise_input', '')

        skill_names = parse_tag_list(skills_raw)
        expertise_names = parse_tag_list(expertise_raw)

        # Mandatory Field Validations
        if not full_name or not email or not password or not phone or not company or not designation or not location or not bio:
            flash("Please fill in all mandatory fields including Bio.", "danger")
            return render_template('mentor_register.html', form_data=request.form)

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('mentor_register.html', form_data=request.form)

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template('mentor_register.html', form_data=request.form)

        if not skill_names:
            flash("Please provide at least one technical skill.", "warning")
            return render_template('mentor_register.html', form_data=request.form)

        if not expertise_names:
            flash("Please provide at least one area of expertise.", "warning")
            return render_template('mentor_register.html', form_data=request.form)

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash(f"An account with email {email} already exists as {existing_user.role}. Please log in.", "warning")
            return redirect(url_for('auth.mentor_login'))

        # Handle Profile Picture
        profile_pic_file = request.files.get('profile_pic')
        saved_pic_name = save_profile_picture(profile_pic_file)

        try:
            experience_years = int(float(experience_str))
        except ValueError:
            experience_years = 1

        try:
            # 1. Insert into users
            user = User(
                role='mentor',
                name=full_name,
                email=email,
                phone=phone,
                profile_picture=saved_pic_name
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()

            # 2. Insert into mentor_profiles
            mentor_profile = MentorProfile(
                user_id=user.id,
                company=company,
                designation=designation,
                experience_years=experience_years,
                availability=availability,
                location=location,
                linkedin_url=linkedin_url,
                portfolio_url=portfolio_url,
                bio=bio
            )
            db.session.add(mentor_profile)

            # 3. Insert into mentor_expertise
            for exp in expertise_names:
                if exp.strip():
                    expertise_entry = MentorExpertise(mentor_id=user.id, expertise_area=exp.strip())
                    db.session.add(expertise_entry)

            # 4. Insert into user_skills
            for name in skill_names:
                skill_obj = get_or_create_skill(name)
                if skill_obj:
                    user_skill = UserSkill(user_id=user.id, skill_id=skill_obj.id)
                    db.session.add(user_skill)

            db.session.commit()

            flash("Mentor registration successful! Thank you for sharing your expertise.", "success")
            login_user(user)
            return redirect(url_for('mentor.dashboard'))

        except Exception as e:
            db.session.rollback()
            flash(f"An error occurred during registration: {str(e)}", "danger")
            return render_template('mentor_register.html', form_data=request.form)

    skills_list = Skill.query.order_by(Skill.skill_name).all()
    return render_template('mentor_register.html', available_skills=skills_list)


@auth_bp.route('/mentor/login', methods=['GET', 'POST'])
def mentor_login():
    if current_user.is_authenticated:
        return redirect(url_for('mentor.dashboard') if current_user.is_mentor else url_for('student.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return render_template('mentor_login.html', email=email)

        if user.role != 'mentor':
            flash(f"This email is registered as a {user.role.capitalize()}. Please use Student Login.", "info")
            return redirect(url_for('auth.student_login'))

        user.is_online = True
        user.last_active = datetime.now(timezone.utc)
        db.session.commit()

        login_user(user)
        flash(f"Welcome back, {user.name}!", "success")
        next_page = request.args.get('next')
        return redirect(next_page or url_for('mentor.dashboard'))

    return render_template('mentor_login.html')


# --- SHARED LOGOUT ---
@auth_bp.route('/logout')
@login_required
def logout():
    if current_user.is_authenticated:
        current_user.is_online = False
        current_user.last_active = datetime.now(timezone.utc)
        db.session.commit()
    logout_user()
    flash("You have been successfully logged out.", "info")
    return redirect(url_for('auth.index'))


# --- SKILLS & INTERESTS API ---
@auth_bp.route('/api/skills')
def api_skills():
    query = request.args.get('q', '').strip()
    skills_query = Skill.query
    if query:
        skills_query = skills_query.filter(Skill.skill_name.ilike(f"%{query}%"))
    results = [s.to_dict() for s in skills_query.limit(50).all()]
    return jsonify(results)

@auth_bp.route('/api/interests')
def api_interests():
    query = request.args.get('q', '').strip()
    int_query = Interest.query
    if query:
        int_query = int_query.filter(Interest.interest_name.ilike(f"%{query}%"))
    results = [i.to_dict() for i in int_query.limit(50).all()]
    return jsonify(results)
