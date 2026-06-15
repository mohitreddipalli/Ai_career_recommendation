#!/usr/bin/env python
"""Smoke test for deprecated Groq job fetcher compatibility wrappers."""

import sys
sys.path.insert(0, 'app')

from backend.groq_job_fetcher import fetch_jobs_with_groq, fetch_internships_with_groq
print('Testing deprecated Groq job fetcher wrappers...')
jobs = fetch_jobs_with_groq('Python', 'Software Engineering', count=3)
internships = fetch_internships_with_groq('Python', count=3)

assert jobs == []
assert internships == []

print('Generated job and internship listings are disabled by design.')
print('All tests passed!')
