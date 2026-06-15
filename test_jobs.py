from app.backend.job_fetcher import fetch_jobs

jobs = fetch_jobs("python")

print("Jobs Found:", len(jobs))

for j in jobs[:3]:
    print(j["title"], "-", j["company"])
