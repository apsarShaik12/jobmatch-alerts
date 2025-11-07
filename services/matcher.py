import mysql.connector
from config import DB_CONFIG, MATCH_THRESHOLD
from services.mailer import send_email

def get_users():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    return users
 
def get_jobs():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM jobs")
    jobs = cursor.fetchall()
    conn.close()
    return jobs

def match_skills(user_skills, job_skills):
    # Handle None/NULL gracefully
    user_skills = user_skills or ""
    job_skills = job_skills or ""

    user_set = set([s.strip().lower() for s in user_skills.split(',') if s.strip()])
    job_set = set([s.strip().lower() for s in job_skills.split(',') if s.strip()])

    matched = user_set.intersection(job_set)

    if not job_set:   # No required skills → avoid division by zero
        return 0, matched

    percent = len(matched) / len(job_set)
    return percent, matched

def match_and_notify():
    users = get_users()
    jobs = get_jobs()

    for job in jobs:
        for user in users:
            # Special case → skip matching logic
            if MATCH_THRESHOLD == 0:
                percent, matched_skills = 1, []
            else:
                percent, matched_skills = match_skills(
                    user.get('skills'),
                    job.get('skills')
                )

            print(f"🔎 Checking {user['username']} for {job['title']} at {job['company']} → {percent*100:.0f}% match")

            if percent >= MATCH_THRESHOLD:
                subject = f"[{job['title']}] - {job['company']}"
                body = f"""
                <p>Hi <b>{user['username']}</b>,</p>

                <p>Based on your <b>profile</b> and <b>resume skills</b>, 
                we found a new job opportunity that matches your background.</p>

                <p><b>Job Title:</b> {job['title']}<br>
                <b>Company:</b> {job['company']}<br>
                <b>Location:</b> {job['location']}<br>
                <b>Skills Required:</b> {job['skills'] or "Not specified"}</p>

                <p><b>Job Description:</b><br>
                {job['description'].replace('.', '.<br>') if job.get('description') else "No description provided."}</p>

                <p><b>Apply Link:</b> <a href="{job['apply_link']}">Click here to apply</a></p>

                <p><b>Matched Skills:</b> <b>{', '.join(matched_skills) if matched_skills else "None"}</b></p>

                <p>We recommend applying soon. Wishing you the best of luck!</p>
                <br>
                <p>Best regards,<br>Delta Cubes</p>
                """
                send_email(user["email"], subject, body)
