#!/usr/bin/env python
"""
Comprehensive test suite to verify the dynamic configuration system.
Tests all core modules for proper configuration loading and usage.
"""

import sys
import json
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent / "app"))

def test_config_loader():
    """Test ConfigLoader module and functionality."""
    print("\n" + "="*60)
    print("Testing ConfigLoader...")
    print("="*60)
    
    try:
        from backend.config_loader import (
            get_config_loader,
            get_skill_categories,
            get_all_skills,
            get_domains,
            get_specializations,
            get_confidence_weights,
            get_match_thresholds
        )
        
        loader = get_config_loader()
        
        # Test skill categories
        categories = get_skill_categories()
        print(f"✅ Skill Categories: {len(categories)} categories loaded")
        for cat_name in list(categories.keys())[:3]:
            skills = categories[cat_name]["skills"]
            print(f"   - {cat_name}: {len(skills)} skills")
        
        # Test all skills
        all_skills = get_all_skills()
        print(f"✅ Total Skills: {len(all_skills)} skills")
        print(f"   Sample: {', '.join(list(all_skills)[:5])}")
        
        # Test domains
        domains = get_domains()
        print(f"✅ Domains: {len(domains)} domains loaded")
        for domain in list(domains.keys())[:3]:
            print(f"   - {domain}")
        
        # Test specializations
        specs = get_specializations()
        print(f"✅ Specializations: {len(specs)} specialization types")
        
        # Test weights
        weights = get_confidence_weights()
        total_weight = sum(weights.values())
        print(f"✅ Confidence Weights: {weights}")
        print(f"   Total Weight: {total_weight} (should be 1.0)")
        assert total_weight == 1.0, "Weights don't sum to 1.0!"
        
        # Test thresholds
        thresholds = get_match_thresholds()
        print(f"✅ Match Thresholds: {thresholds}")
        
        print("\n✅ ConfigLoader: ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ ConfigLoader Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_skill_extractor():
    """Test SkillExtractor module."""
    print("\n" + "="*60)
    print("Testing SkillExtractor...")
    print("="*60)
    
    try:
        from backend.skill_extractor import (
            extract_skills,
            extract_skill_categories,
            infer_specialization,
            get_missing_skill_categories
        )
        
        # Test text with multiple skills
        test_text = """
        I have expertise in Python, JavaScript, and React.
        I'm proficient in Django and FastAPI.
        I have worked with PostgreSQL and MongoDB.
        Machine Learning with TensorFlow and PyTorch.
        DevOps with Docker and Kubernetes.
        """
        
        # Extract skills
        skills = extract_skills(test_text)
        print(f"✅ Extracted Skills: {len(skills)} skills found")
        print(f"   Found: {', '.join(skills[:5])}")
        
        # Extract skill categories
        categories = extract_skill_categories(skills)
        print(f"✅ Skill Categories: {len(categories)} categories")
        for cat, cat_skills in list(categories.items())[:3]:
            print(f"   - {cat}: {', '.join(cat_skills[:3])}")
        
        # Infer specialization
        specialization = infer_specialization(skills)
        print(f"✅ Inferred Specialization: {specialization}")
        
        # Missing skills
        required_skills = ["python", "django", "docker", "golang", "rust"]
        missing = get_missing_skill_categories(required_skills, skills)
        print(f"✅ Missing Skills Analysis: {len(missing)} gaps identified")
        for cat, cat_missing in list(missing.items())[:2]:
            print(f"   - {cat}: {', '.join(cat_missing[:2])}")
        
        print("\n✅ SkillExtractor: ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ SkillExtractor Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_job_recommender():
    """Test Job Recommender by Domain module."""
    print("\n" + "="*60)
    print("Testing JobRecommenderByDomain...")
    print("="*60)
    
    try:
        from backend.job_recommender_by_domain import (
            categorize_job_by_domain,
            is_internship,
            get_recommended_domains
        )
        
        # Test job categorization
        test_jobs = [
            {
                "title": "Machine Learning Engineer",
                "description": "TensorFlow, PyTorch, Deep Learning, NLP",
                "company": "TechCorp"
            },
            {
                "title": "Frontend Developer",
                "description": "React, JavaScript, CSS, Web Development",
                "company": "WebInc"
            },
            {
                "title": "Backend Engineer",
                "description": "Python, Django, REST APIs, Database Design",
                "company": "AppCorp"
            }
        ]
        
        for job in test_jobs:
            domain = categorize_job_by_domain(job)
            is_int = is_internship(job)
            print(f"✅ '{job['title']}' → Domain: {domain}, Internship: {is_int}")
        
        # Test recommended domains
        skills = ["python", "tensorflow", "pytorch", "machine learning"]
        domains = get_recommended_domains(skills)
        print(f"✅ Recommended Domains: {len(domains)} domains")
        for domain, score in domains[:3]:
            print(f"   - {domain}: {score:.1f}%")
        
        print("\n✅ JobRecommenderByDomain: ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ JobRecommenderByDomain Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_confidence_score():
    """Test Confidence Score module."""
    print("\n" + "="*60)
    print("Testing ConfidenceScore...")
    print("="*60)
    
    try:
        from backend.confidence_score import calculate_confidence
        
        # Test scenarios
        test_cases = [
            (90, 85, 80, 95, "Excellent Match"),
            (70, 60, 50, 40, "Good Match"),
            (50, 40, 30, 20, "Fair Match"),
            (30, 20, 10, 5, "Poor Match"),
        ]
        
        for skill_m, domain_m, goal_a, resource_s, label in test_cases:
            score = calculate_confidence(skill_m, domain_m, goal_a, resource_s)
            print(f"✅ {label}: Confidence = {score:.1f}/100")
            print(f"   (skill={skill_m}, domain={domain_m}, goal={goal_a}, resource={resource_s})")
        
        print("\n✅ ConfidenceScore: ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ ConfidenceScore Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_skill_graph():
    """Test SkillGraph module."""
    print("\n" + "="*60)
    print("Testing SkillGraph...")
    print("="*60)
    
    try:
        from backend.skill_graph import generate_learning_path
        
        # Test learning path generation
        missing_skills = ["golang", "rust", "webassembly"]
        
        path = generate_learning_path(missing_skills)
        print(f"✅ Learning Path Generated for {len(missing_skills)} skills")
        
        for skill, next_skills in list(path.items())[:3]:
            print(f"   - {skill} → {', '.join(next_skills[:3])}")
        
        print(f"✅ Total Skills in Path: {len(path)} skills")
        
        print("\n✅ SkillGraph: ALL TESTS PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ SkillGraph Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_live_job_api():
    """Test Live Job API module."""
    print("\n" + "="*60)
    print("Testing LiveJobAPI...")
    print("="*60)
    
    try:
        from backend.live_job_api import extract_skills as api_extract_skills
        
        # Test skill extraction from job description
        job_description = """
        We are looking for a Python developer with experience in:
        - Django and Flask
        - PostgreSQL and MongoDB
        - Docker and Kubernetes
        - AWS Cloud Services
        - REST API Design
        Strong knowledge of JavaScript and React is preferred.
        """
        
        skills = api_extract_skills(job_description)
        print(f"✅ Extracted Skills from Job: {len(skills)} skills")
        print(f"   Found: {', '.join(skills[:5])}")
        
        print("\n✅ LiveJobAPI: BASIC TESTS PASSED")
        print("   (Full API tests skipped - requires network and API keys)")
        return True
        
    except Exception as e:
        print(f"\n❌ LiveJobAPI Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_config_files():
    """Verify all configuration files are valid JSON."""
    print("\n" + "="*60)
    print("Verifying Configuration Files...")
    print("="*60)
    
    config_dir = Path(__file__).parent / "config"
    config_files = [
        "app_config.json",
        "skills.json",
        "domains.json",
        "skill_graph.json"
    ]
    
    all_valid = True
    
    for config_file in config_files:
        config_path = config_dir / config_file
        
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
            
            # Count items
            if config_file == "skills.json":
                total_skills = sum(len(cat.get("skills", [])) 
                                   for cat in data.get("categories", {}).values())
                print(f"✅ {config_file}: Valid JSON ({total_skills} skills)")
            elif config_file == "domains.json":
                domains_count = len(data.get("domains", {}))
                specs_count = len(data.get("specialization_mapping", {}))
                print(f"✅ {config_file}: Valid JSON ({domains_count} domains, {specs_count} specializations)")
            elif config_file == "skill_graph.json":
                skills_in_graph = len(data.get("skill_graph", {}))
                print(f"✅ {config_file}: Valid JSON ({skills_in_graph} skill paths)")
            else:
                print(f"✅ {config_file}: Valid JSON")
                
        except FileNotFoundError:
            print(f"❌ {config_file}: FILE NOT FOUND")
            all_valid = False
        except json.JSONDecodeError as e:
            print(f"❌ {config_file}: INVALID JSON - {e}")
            all_valid = False
        except Exception as e:
            print(f"❌ {config_file}: ERROR - {e}")
            all_valid = False
    
    if all_valid:
        print("\n✅ ConfigFiles: ALL FILES VALID")
    else:
        print("\n❌ ConfigFiles: SOME FILES INVALID")
    
    return all_valid


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("🚀 COMPREHENSIVE CONFIGURATION SYSTEM TEST SUITE")
    print("="*60)
    
    results = {
        "ConfigFiles": verify_config_files(),
        "ConfigLoader": test_config_loader(),
        "SkillExtractor": test_skill_extractor(),
        "JobRecommender": test_job_recommender(),
        "ConfidenceScore": test_confidence_score(),
        "SkillGraph": test_skill_graph(),
        "LiveJobAPI": test_live_job_api(),
    }
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - Configuration System is Fully Functional!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    exit(main())
