import re
from datetime import datetime, timezone
from database import db
from models import User, StudentProfile, MentorProfile, MentorMatch

# Common keyword synonyms and related tech mappings for intelligent matching
TECH_SYNONYMS = {
    'ai': {'artificial intelligence', 'machine learning', 'deep learning', 'data science', 'generative ai', 'llm'},
    'artificial intelligence': {'ai', 'machine learning', 'deep learning'},
    'machine learning': {'ml', 'ai', 'deep learning', 'data science', 'analytics'},
    'data science': {'data scientist', 'machine learning', 'analytics', 'data analysis', 'ai', 'python', 'sql'},
    'data scientist': {'data science', 'machine learning', 'ai', 'analytics'},
    'backend': {'backend development', 'backend engineering', 'server', 'python', 'flask', 'django', 'fastapi', 'node.js', 'sql'},
    'frontend': {'frontend development', 'react', 'javascript', 'typescript', 'vue', 'html', 'css', 'ui/ux'},
    'full stack': {'full stack development', 'react', 'node.js', 'javascript', 'python', 'web development'},
    'cloud': {'cloud computing', 'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'devops'},
    'system design': {'system architecture', 'distributed systems', 'microservices', 'high scale'},
}

def normalize_text(text):
    if not text:
        return ""
    # Lowercase and clean non-alphanumeric chars
    return re.sub(r'[^a-zA-Z0-9\s]', ' ', text.lower()).strip()

def get_tokens(text):
    clean = normalize_text(text)
    # Filter out common stop words
    stop_words = {'become', 'a', 'an', 'the', 'in', 'to', 'for', 'and', 'or', 'of', 'with', 'at', 'is', 'be', 'aspiring', 'career', 'goal', 'engineer', 'developer'}
    tokens = [w for w in clean.split() if w and w not in stop_words and len(w) > 1]
    return set(tokens)

def compute_skills_match(student_skills, mentor_skills):
    """
    Skills Match (40% weight):
    Calculates overlap between student skills and mentor skills.
    """
    if not student_skills:
        return 70.0  # Base score if student hasn't listed skills yet
    if not mentor_skills:
        return 50.0

    st_skills_clean = [s.lower().strip() for s in student_skills if s]
    mt_skills_clean = [s.lower().strip() for s in mentor_skills if s]

    matched_count = 0
    for s_skill in st_skills_clean:
        matched = False
        for m_skill in mt_skills_clean:
            if s_skill == m_skill or s_skill in m_skill or m_skill in s_skill:
                matched = True
                break
            # Check synonym mapping
            syns = TECH_SYNONYMS.get(s_skill, set())
            if any(syn in m_skill for syn in syns):
                matched = True
                break
        if matched:
            matched_count += 1

    # Ratio of student's skills that mentor can teach
    raw_ratio = (matched_count / len(st_skills_clean)) * 100.0
    
    # Scale slightly if mentor has extensive skills
    bonus = min(len(mt_skills_clean) * 1.5, 10.0)
    score = min(raw_ratio + (bonus if matched_count > 0 else 0), 100.0)
    return round(score, 2)

def compute_interests_match(student_interests, mentor_expertise):
    """
    Interest Match (30% weight):
    Compares student interests against mentor expertise domains.
    """
    if not student_interests:
        return 65.0
    if not mentor_expertise:
        return 50.0

    st_ints_clean = [i.lower().strip() for i in student_interests if i]
    mt_exp_clean = [e.lower().strip() for e in mentor_expertise if e]

    matched_count = 0
    for s_int in st_ints_clean:
        matched = False
        for m_exp in mt_exp_clean:
            if s_int in m_exp or m_exp in s_int:
                matched = True
                break
            syns = TECH_SYNONYMS.get(s_int, set())
            if any(syn in m_exp for syn in syns):
                matched = True
                break
        if matched:
            matched_count += 1

    raw_score = (matched_count / len(st_ints_clean)) * 100.0
    return round(min(raw_score, 100.0), 2)

def compute_career_goal_match(student_goal, mentor_profile, mentor_skills, mentor_expertise):
    """
    Career Goal Match (30% weight):
    Matches student career goal against mentor designation, expertise, skills, and bio.
    """
    if not student_goal:
        return 70.0

    goal_tokens = get_tokens(student_goal)
    if not goal_tokens:
        return 75.0

    mentor_corpus = " ".join([
        mentor_profile.designation or "",
        mentor_profile.company or "",
        mentor_profile.bio or "",
        " ".join(mentor_expertise or []),
        " ".join(mentor_skills or [])
    ]).lower()

    # Check full phrase direct match
    clean_goal = normalize_text(student_goal)
    if "data scientist" in clean_goal and ("data science" in mentor_corpus or "data scientist" in mentor_corpus):
        return 90.0

    matched_tokens = 0
    for token in goal_tokens:
        if token in mentor_corpus:
            matched_tokens += 1
        elif token == 'scientist' and 'science' in mentor_corpus:
            matched_tokens += 1
        elif token == 'science' and 'scientist' in mentor_corpus:
            matched_tokens += 1
        elif token == 'developer' and 'development' in mentor_corpus:
            matched_tokens += 1
        elif token == 'development' and 'developer' in mentor_corpus:
            matched_tokens += 1
        else:
            # Check synonyms
            syns = TECH_SYNONYMS.get(token, set())
            if any(syn in mentor_corpus for syn in syns):
                matched_tokens += 1

    token_match_ratio = (matched_tokens / len(goal_tokens)) * 100.0 if goal_tokens else 50.0
    
    # Scale to match standard grading
    if token_match_ratio >= 100.0:
        final_goal_score = 90.0
    elif token_match_ratio >= 50.0:
        final_goal_score = min(token_match_ratio + 30.0, 95.0)
    elif token_match_ratio > 0:
        final_goal_score = max(token_match_ratio + 30.0, 65.0)
    else:
        final_goal_score = 55.0

    return round(final_goal_score, 2)

def calculate_ai_match(student_user, mentor_user):
    """
    Composite Matching Formula:
    Match Score = 40% Skills + 30% Interests + 30% Career Goal
    """
    st_profile = student_user.student_profile
    mt_profile = mentor_user.mentor_profile

    if not mt_profile:
        return {
            "final_score": 50.0,
            "skills_score": 50.0,
            "interests_score": 50.0,
            "goal_score": 50.0,
            "breakdown": "Incomplete mentor profile"
        }

    # Extract student data
    student_skills = [us.skill.skill_name for us in student_user.user_skills if us.skill]
    student_interests = [ui.interest.interest_name for ui in student_user.user_interests if ui.interest]
    career_goal = st_profile.career_goal if st_profile else ""

    # Extract mentor data
    mentor_skills = [us.skill.skill_name for us in mentor_user.user_skills if us.skill]
    mentor_expertise = [me.expertise_area for me in mentor_user.mentor_expertise]

    # Calculate individual weights
    skills_score = compute_skills_match(student_skills, mentor_skills)
    interests_score = compute_interests_match(student_interests, mentor_expertise)
    goal_score = compute_career_goal_match(career_goal, mt_profile, mentor_skills, mentor_expertise)

    # 40% Skills + 30% Interests + 30% Goal
    final_score = (skills_score * 0.40) + (interests_score * 0.30) + (goal_score * 0.30)
    final_score = round(min(max(final_score, 10.0), 99.0), 1)

    return {
        "final_score": final_score,
        "skills_score": skills_score,
        "interests_score": interests_score,
        "goal_score": goal_score,
        "student_skills": student_skills,
        "student_interests": student_interests,
        "career_goal": career_goal
    }

def get_recommended_mentors(student_user, limit=10):
    """
    Generates AI recommended mentors for a student, persists scores in mentor_matches,
    and returns mentors sorted by Match Score descending.
    """
    mentors = User.query.filter_by(role='mentor').join(MentorProfile).all()
    recommendations = []

    for mentor in mentors:
        match_info = calculate_ai_match(student_user, mentor)
        final_score = match_info["final_score"]

        # Cache or update score in database mentor_matches table
        try:
            match_record = MentorMatch.query.filter_by(
                student_id=student_user.id,
                mentor_id=mentor.id
            ).first()

            if not match_record:
                match_record = MentorMatch(
                    student_id=student_user.id,
                    mentor_id=mentor.id,
                    match_score=final_score
                )
                db.session.add(match_record)
            else:
                match_record.match_score = final_score
            db.session.commit()
        except Exception:
            db.session.rollback()

        is_favorited = student_user.is_mentor_favorited(mentor.id)

        recommendations.append({
            "mentor": mentor,
            "profile": mentor.mentor_profile,
            "match_score": int(round(final_score)),
            "match_score_raw": final_score,
            "skills_score": int(round(match_info["skills_score"])),
            "interests_score": int(round(match_info["interests_score"])),
            "goal_score": int(round(match_info["goal_score"])),
            "is_favorited": is_favorited
        })

    # Sort descending by match score
    recommendations.sort(key=lambda x: x["match_score_raw"], reverse=True)

    return recommendations[:limit] if limit else recommendations
