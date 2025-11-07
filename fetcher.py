import requests
import feedparser
import mysql.connector
from datetime import datetime, timezone
import json
from skills_extractor import is_it_job

# ---------------------------
# DB CONNECTION
# ---------------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="apsar000",
    database="job_match"
)
cur = db.cursor()
# ---------------------------
# SAVE RAW JOB
# ---------------------------
def save_raw_job(source, source_job_id, raw_data):
    try:
        cur.execute(
            """
            INSERT IGNORE INTO jobs_raw (source, source_job_id, raw_json, fetched_at)
            VALUES (%s, %s, %s, %s)
            """,
            (source, source_job_id, json.dumps(raw_data), datetime.now(timezone.utc)),
        )
        db.commit()
    except mysql.connector.Error as e:
        print(f"⚠️ RAW job skipped ({source}-{source_job_id}): {e}")


# ---------------------------
# SAVE PROCESSED JOB
# ---------------------------
def save_processed_job(processed_job):
    try:
        cur.execute(
            """
            INSERT IGNORE INTO jobs 
            (title, company, location, apply_link, description, skills, source, source_job_id, fetched_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                processed_job["title"],
                processed_job["company"],
                processed_job["location"],
                processed_job["url"],
                processed_job["description"],
                ",".join(processed_job["skills"]),
                processed_job["source"],
                processed_job["source_job_id"],
                datetime.now(timezone.utc),
            ),
        )
        db.commit()
    except mysql.connector.Error as e:
        print(f"⚠️ Processed job skipped ({processed_job['source']}-{processed_job['source_job_id']}): {e}")

# ---------------------------
# FETCH FROM RSS
# ---------------------------
def fetch_from_rss(source_name, url):
    print(f"📡 Fetching RSS: {url}")
    feed = feedparser.parse(url)
    count = 0
    for entry in feed.entries:
        job_id = entry.get("id", entry.get("link"))
        raw_job = {
            "title": entry.get("title"),
            "company": entry.get("author", ""),
            "url": entry.get("link"),
            "description": entry.get("summary", ""),
            "published": entry.get("published", ""),
        }
        save_raw_job(source_name, job_id, raw_job)

        is_it, skills = is_it_job(raw_job["title"], raw_job["description"])
        if not is_it:
            continue  # skip non-IT jobs

        processed = {
            "title": raw_job["title"],
            "company": raw_job["company"],
            "location": "",
            "url": raw_job["url"],
            "description": raw_job["description"],
            "skills": skills,
            "source": source_name,
            "source_job_id": job_id,
        }
        save_processed_job(processed)
        count += 1
    print(f"✅ {count} IT jobs fetched from {source_name}")
    return count

# ---------------------------
# FETCH FROM API (JSON)
# ---------------------------
def fetch_from_api(source_name, url):
    print(f"📡 Fetching API: {url}")
    resp = requests.get(url, timeout=10)
    jobs = resp.json()
    count = 0
    for job in jobs:
        job_id = str(job.get("id") or job.get("url"))
        save_raw_job(source_name, job_id, job)

        is_it, skills = is_it_job(job.get("title", ""), job.get("description", ""))
        if not is_it:
            continue  # skip non-IT jobs

        processed = {
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "location": job.get("location", ""),
            "url": job.get("url", ""),
            "description": job.get("description", ""),
            "skills": skills,
            "source": source_name,
            "source_job_id": job_id,
        }
        save_processed_job(processed)
        count += 1
    print(f"✅ {count} IT jobs fetched from {source_name}")
    return count

# ---------------------------
# CONFIG: SOURCES
# ---------------------------
SOURCES = [
    {"type": "rss", "name": "weworkremotely", "url": "https://weworkremotely.com/categories/remote-programming-jobs.rss"},
    {"type": "rss", "name": "remoteok_rss", "url": "https://remoteok.com/remote-jobs.rss"},
    {"type": "rss", "name": "himalayas", "url": "https://himalayas.app/jobs/rss"},
    {"type": "rss", "name": "realworkanywhere", "url": "https://www.realworkfromanywhere.com/rss.xml"},
    {"type": "api", "name": "remoteok_api", "url": "https://remoteok.com/api"},
]

# ---------------------------
# MAIN
# ---------------------------
if __name__ == "__main__":
    total = 0
    for src in SOURCES:
        if src["type"] == "rss":
            total += fetch_from_rss(src["name"], src["url"])
        elif src["type"] == "api":
            total += fetch_from_api(src["name"], src["url"])
    print(f"🎯 Total IT jobs fetched from all sources: {total}")






