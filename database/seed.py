from database import db
from models.skill import Skill, Interest

DEFAULT_SKILLS = [
    "Python", "SQL", "Flask", "Java", "Data Science", "AI", "React", "AWS",
    "C++", "JavaScript", "TypeScript", "Django", "FastAPI", "Node.js", "Docker",
    "Kubernetes", "System Design", "Backend Development", "Full Stack Development",
    "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "DevOps",
    "Cyber Security", "Mobile Development", "UI/UX Design", "Cloud Computing"
]

DEFAULT_INTERESTS = [
    "Artificial Intelligence",
    "Machine Learning",
    "Web Development",
    "Cyber Security",
    "Data Science",
    "Cloud Computing",
    "DevOps",
    "Mobile Development",
    "System Architecture",
    "Open Source Contribution"
]

def seed_skills():
    """Seed default skills and interests into the database."""
    skill_count = 0
    for name in DEFAULT_SKILLS:
        clean = name.strip()
        existing = Skill.query.filter(db.func.lower(Skill.skill_name) == db.func.lower(clean)).first()
        if not existing:
            skill = Skill(skill_name=clean)
            db.session.add(skill)
            skill_count += 1

    interest_count = 0
    for name in DEFAULT_INTERESTS:
        clean = name.strip()
        existing = Interest.query.filter(db.func.lower(Interest.interest_name) == db.func.lower(clean)).first()
        if not existing:
            interest = Interest(interest_name=clean)
            db.session.add(interest)
            interest_count += 1

    if skill_count > 0 or interest_count > 0:
        db.session.commit()
        print(f"Successfully seeded {skill_count} skills and {interest_count} interests.")
    else:
        print("Skills and interests are already populated.")

def get_or_create_skill(name):
    """Retrieve an existing skill or insert a new one into skills table."""
    name_clean = name.strip()
    if not name_clean:
        return None
    skill = Skill.query.filter(db.func.lower(Skill.skill_name) == db.func.lower(name_clean)).first()
    if not skill:
        skill = Skill(skill_name=name_clean)
        db.session.add(skill)
        db.session.commit()
    return skill

def get_or_create_interest(name):
    """Retrieve an existing interest or insert a new one into interests table."""
    name_clean = name.strip()
    if not name_clean:
        return None
    interest = Interest.query.filter(db.func.lower(Interest.interest_name) == db.func.lower(name_clean)).first()
    if not interest:
        interest = Interest(interest_name=name_clean)
        db.session.add(interest)
        db.session.commit()
    return interest
