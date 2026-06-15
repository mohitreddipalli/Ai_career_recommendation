"""
Job Recommender by Domain Module
Categorizes and recommends jobs/internships by career domain
"""

from collections import defaultdict
from .config_loader import (
    get_all_domains,
    get_internship_keywords,
    get_specialization_mapping,
    categorize_job_by_domain,
    is_internship,
)


def organize_jobs_by_domain(jobs):
    """Organize jobs into domains with internship/job separation."""
    domains = get_all_domains()
    organized = {}
    
    for domain in domains.keys():
        organized[domain] = {
            "jobs": [],
            "internships": [],
            "total_opportunities": 0
        }
    
    for job in jobs:
        domain = categorize_job_by_domain(job)
        is_intern = is_internship(job)
        
        if domain not in organized:
            organized[domain] = {"jobs": [], "internships": [], "total_opportunities": 0}
        
        if is_intern:
            organized[domain]["internships"].append(job)
        else:
            organized[domain]["jobs"].append(job)
        
        organized[domain]["total_opportunities"] += 1
    
    return organized


def get_domain_recommendations(recommendations, skills):
    """Get recommendations organized by domain with insights."""
    domain_recs = {}
    
    for rec in recommendations:
        job = rec.get("job", {})
        domain = categorize_job_by_domain(job)
        is_intern = is_internship(job)
        
        if domain not in domain_recs:
            domain_recs[domain] = {
                "jobs": [],
                "internships": [],
                "skills_to_learn": [],
                "top_score": 0,
                "avg_score": 0
            }
        
        item = {
            "title": job.get("title"),
            "company": job.get("company"),
            "location": job.get("location"),
            "url": job.get("url"),
            "score": rec.get("final_score", rec.get("confidence", 0)),
            "skill_match": rec.get("skill_match", 0),
            "similarity": rec.get("similarity", 0)
        }
        
        if is_intern:
            domain_recs[domain]["internships"].append(item)
        else:
            domain_recs[domain]["jobs"].append(item)
        
        # Track top score
        if item["score"] > domain_recs[domain]["top_score"]:
            domain_recs[domain]["top_score"] = item["score"]
    
    # Calculate average scores
    for domain in domain_recs:
        all_items = domain_recs[domain]["jobs"] + domain_recs[domain]["internships"]
        if all_items:
            domain_recs[domain]["avg_score"] = sum(item["score"] for item in all_items) / len(all_items)
    
    return domain_recs


def get_recommended_domains(skills):
    """Get top domains to pursue based on skills."""
    domains = get_all_domains()
    domain_scores = {}
    
    for domain, config in domains.items():
        domain_skills = config.get("required_skills", [])
        matched = sum(1 for skill in domain_skills if skill in [s.lower() for s in skills])
        score = (matched / len(domain_skills) * 100) if domain_skills else 0
        
        if score > 0:
            domain_scores[domain] = score
    
    # Sort by score
    return sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
