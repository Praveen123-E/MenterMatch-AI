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


def seed_sample_mentors():
    """Seed initial sample mentors for realistic browsing experience."""
    import datetime
    from models.user import User
    from models.mentor import MentorProfile, MentorAvailability
    from models.skill import UserSkill, MentorExpertise

    sample_mentors = [
        {
            "name": "Rahul Sharma",
            "email": "rahul.sharma@google.com",
            "company": "Google",
            "designation": "Senior Software Engineer",
            "experience": 8,
            "availability": "Weekends",
            "location": "Hyderabad, India",
            "skills": ["Python", "Flask", "AI", "System Design", "SQL"],
            "expertise": ["Backend Development", "System Design"],
            "bio": "Senior Software Engineer at Google with 8+ years building high-scale distributed backend systems and AI tools. Eager to help students transition into product engineering.",
            "linkedin_url": "https://linkedin.com/in/rahulsharma",
            "portfolio_url": "https://rahulsharma.dev",
            "is_online": True,
            "availability_slots": [
                ("Saturday", datetime.time(14, 0), datetime.time(17, 0)),
                ("Sunday", datetime.time(10, 0), datetime.time(13, 0))
            ]
        },
        {
            "name": "Priya Patel",
            "email": "priya.patel@microsoft.com",
            "company": "Microsoft",
            "designation": "AI Research Scientist",
            "experience": 6,
            "availability": "Weekday Evenings",
            "location": "Bangalore, India",
            "skills": ["Python", "PyTorch", "Machine Learning", "Deep Learning", "Data Science"],
            "expertise": ["Machine Learning", "Artificial Intelligence"],
            "bio": "AI Researcher at Microsoft working on foundation models and Computer Vision. Passionate about mentoring aspiring data scientists and ML engineers.",
            "linkedin_url": "https://linkedin.com/in/priyapatel",
            "portfolio_url": "https://priyapatel.ai",
            "is_online": True,
            "availability_slots": [
                ("Tuesday", datetime.time(18, 30), datetime.time(20, 30)),
                ("Thursday", datetime.time(18, 30), datetime.time(20, 30))
            ]
        },
        {
            "name": "Ananya Verma",
            "email": "ananya.verma@amazon.com",
            "company": "Amazon",
            "designation": "Lead Full Stack Engineer",
            "experience": 10,
            "availability": "Flexible / By Appointment",
            "location": "Remote / Hyderabad",
            "skills": ["React", "Node.js", "AWS", "Docker", "JavaScript", "TypeScript"],
            "expertise": ["Full Stack Development", "Cloud Architecture"],
            "bio": "10 years in tech leading cloud and web modernization at Amazon. Expert in full-stack architecture, AWS deployments, and career coaching for campus graduates.",
            "linkedin_url": "https://linkedin.com/in/ananyaverma",
            "portfolio_url": "https://ananya.tech",
            "is_online": True,
            "availability_slots": [
                ("Monday", datetime.time(17, 0), datetime.time(19, 0)),
                ("Friday", datetime.time(16, 0), datetime.time(18, 0))
            ]
        },
        {
            "name": "Vikram Singh",
            "email": "vikram.singh@netflix.com",
            "company": "Netflix",
            "designation": "Data Engineering Manager",
            "experience": 7,
            "availability": "Weekends",
            "location": "Bangalore, India",
            "skills": ["Python", "SQL", "Data Science", "DevOps", "Cloud Computing"],
            "expertise": ["Data Engineering", "Big Data Architecture"],
            "bio": "Leading real-time data pipelines and streaming analytics at Netflix. Passionate about helping engineers master SQL, distributed processing, and system architecture.",
            "linkedin_url": "https://linkedin.com/in/vikramsingh",
            "portfolio_url": "https://vikramdata.io",
            "is_online": False,
            "availability_slots": [
                ("Saturday", datetime.time(11, 0), datetime.time(13, 0))
            ]
        }
    ]

    for mentor_data in sample_mentors:
        user = User.query.filter_by(email=mentor_data["email"]).first()
        if not user:
            user = User(
                role='mentor',
                name=mentor_data["name"],
                email=mentor_data["email"],
                phone="+91 9876543210",
                is_online=mentor_data.get("is_online", True)
            )
            user.set_password("password123")
            db.session.add(user)
            db.session.flush()

            profile = MentorProfile(
                user_id=user.id,
                company=mentor_data["company"],
                designation=mentor_data["designation"],
                experience_years=mentor_data["experience"],
                availability=mentor_data["availability"],
                location=mentor_data["location"],
                linkedin_url=mentor_data["linkedin_url"],
                portfolio_url=mentor_data["portfolio_url"],
                bio=mentor_data["bio"]
            )
            db.session.add(profile)

            for sk_name in mentor_data["skills"]:
                sk_obj = get_or_create_skill(sk_name)
                if sk_obj:
                    db.session.add(UserSkill(user_id=user.id, skill_id=sk_obj.id))

            for exp_name in mentor_data["expertise"]:
                db.session.add(MentorExpertise(mentor_id=user.id, expertise_area=exp_name))

            for day, start_t, end_t in mentor_data.get("availability_slots", []):
                db.session.add(MentorAvailability(mentor_id=user.id, day_name=day, start_time=start_t, end_time=end_t))

            db.session.commit()
            print(f"Seeded sample mentor: {mentor_data['name']} ({mentor_data['company']})")
        else:
            # Update company/name in case they changed
            user.name = mentor_data["name"]
            if user.mentor_profile:
                user.mentor_profile.company = mentor_data["company"]
            # Seed availability slots if user exists but has none
            if not user.availability_slots and "availability_slots" in mentor_data:
                for day, start_t, end_t in mentor_data["availability_slots"]:
                    db.session.add(MentorAvailability(mentor_id=user.id, day_name=day, start_time=start_t, end_time=end_t))
            db.session.commit()

