import requests
import os
import xml.etree.ElementTree as ET

TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")


def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID,
        "text": msg,
        "parse_mode": "Markdown"
    }
    requests.post(url, data=data)


# 🧠 Experience estimation
def estimate_experience(title):
    title = title.lower()

    if "senior" in title or "lead" in title:
        return "5+ yrs"
    elif "apm" in title or "associate" in title:
        return "0-2 yrs"
    elif "manager" in title:
        return "2-5 yrs"
    else:
        return "Not specified"


# 🎯 Scoring jobs (ranking)
def score_job(title):
    title = title.lower()
    score = 0

    if "apm" in title or "associate" in title:
        score += 5
    if "product manager" in title:
        score += 4
    if "project manager" in title:
        score += 3
    if "program manager" in title:
        score += 3
    if "product owner" in title:
        score += 3
    if "senior" in title:
        score -= 5

    return score


# 🌍 Location filter (expanded)
def is_relevant_location(location):
    if not location:
        return True  # allow if missing

    location = location.lower()

    return (
        "india" in location or
        "remote" in location or
        "anywhere" in location or
        "asia" in location or
        "global" in location
    )


# 🔹 Source 1: RemoteOK
def fetch_remoteok():
    url = "https://remoteok.com/api"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        response = requests.get(url, headers=headers)
        jobs = response.json()
    except:
        return []

    results = []

    for job in jobs[1:]:
        title = job.get("position", "")
        location = job.get("location", "")

        if not any(k in title.lower() for k in [
            "product manager", "apm", "associate product",
            "project manager", "program manager", "product owner"
        ]):
            continue

        if not is_relevant_location(location):
            continue

        results.append({
            "title": title,
            "company": job.get("company"),
            "location": location,
            "link": job.get("url")
        })

    return results


# 🔹 Source 2: Indeed RSS
def fetch_indeed():
    url = "https://rss.indeed.com/rss?q=product+manager&l=India"

    try:
        response = requests.get(url)
        root = ET.fromstring(response.content)
    except:
        return []

    results = []

    for item in root.findall(".//item"):
        title = item.find("title").text
        link = item.find("link").text

        if not any(k in title.lower() for k in [
            "product manager", "apm", "associate product",
            "project manager", "program manager", "product owner"
        ]):
            continue

        results.append({
            "title": title,
            "company": "Indeed Listing",
            "location": "India",
            "link": link
        })

    return results


# 🔁 Combine + deduplicate + rank
def get_final_jobs():
    jobs = fetch_remoteok() + fetch_indeed()

    seen = set()
    unique_jobs = []

    for job in jobs:
        key = f"{job['title']}_{job['company']}"
        if key in seen:
            continue
        seen.add(key)

        job["score"] = score_job(job["title"])
        job["experience"] = estimate_experience(job["title"])

        unique_jobs.append(job)

    unique_jobs.sort(key=lambda x: x["score"], reverse=True)

    return unique_jobs[:10]   # 🔥 increased to 10 jobs


# 📲 Format message
def format_message(jobs):
    if not jobs:
        return "❌ No relevant PM jobs found today"

    msg = "🚀 *Top PM Jobs (India / Remote)*\n\n"

    for i, job in enumerate(jobs, 1):
        msg += f"{i}. *{job['title']}*\n"
        msg += f"🏢 {job['company']}\n"
        msg += f"📍 {job['location']}\n"
        msg += f"🧠 Exp: {job['experience']}\n"
        msg += f"🔗 {job['link']}\n\n"

    return msg


# 🚀 Run
if __name__ == "__main__":
    jobs = get_final_jobs()
    message = format_message(jobs)
    send_telegram(message)
