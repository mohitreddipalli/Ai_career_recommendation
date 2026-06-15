"""
Configuration Loader Module
Loads all dynamic configurations from JSON files
"""

import json
from pathlib import Path
from functools import lru_cache


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


class ConfigLoader:
    """Centralized configuration loader"""
    
    def __init__(self):
        self._app_config = None
        self._skills_config = None
        self._domains_config = None
        self._skill_graph_config = None
        self._loaded_files = set()
    
    def load_json(self, filename):
        """Load JSON configuration file"""
        filepath = CONFIG_DIR / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Configuration file not found: {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
            self._loaded_files.add(filename)
            return data
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {filename}: {str(e)}")
    
    @property
    def app_config(self):
        """Get application configuration"""
        if self._app_config is None:
            self._app_config = self.load_json("app_config.json")
        return self._app_config
    
    @property
    def skills_config(self):
        """Get skills configuration"""
        if self._skills_config is None:
            self._skills_config = self.load_json("skills.json")
        return self._skills_config
    
    @property
    def domains_config(self):
        """Get domains configuration"""
        if self._domains_config is None:
            self._domains_config = self.load_json("domains.json")
        return self._domains_config
    
    @property
    def skill_graph_config(self):
        """Get skill graph configuration"""
        if self._skill_graph_config is None:
            self._skill_graph_config = self.load_json("skill_graph.json")
        return self._skill_graph_config
    
    def get_skill_categories(self):
        """Get all skill categories"""
        return self.skills_config.get("categories", {})
    
    def get_all_skills(self):
        """Get all skills flattened"""
        all_skills = []
        for category in self.get_skill_categories().values():
            all_skills.extend(category.get("skills", []))
        return sorted(list(set(all_skills)))
    
    def get_domains(self):
        """Get all career domains"""
        return self.domains_config.get("domains", {})
    
    def get_specializations(self):
        """Get specialization mappings"""
        return self.domains_config.get("specialization_mapping", {})
    
    def get_internship_keywords(self):
        """Get internship detection keywords"""
        return self.domains_config.get("internship_keywords", [])
    
    def get_skill_graph(self):
        """Get skill dependency graph"""
        return self.skill_graph_config.get("skill_graph", {})
    
    def get_confidence_weights(self):
        """Get confidence score weights"""
        return self.app_config.get("scoring", {}).get("confidence_score", {})
    
    def get_match_thresholds(self):
        """Get match score thresholds"""
        return self.app_config.get("scoring", {}).get("match_thresholds", {})
    
    def get_constraint(self, key, default=None):
        """Get a specific constraint"""
        return self.app_config.get("constraints", {}).get(key, default)
    
    def get_ui_config(self):
        """Get UI configuration"""
        return self.app_config.get("ui_config", {})
    
    def get_api_config(self, service):
        """Get API configuration for a service"""
        return self.app_config.get("api_config", {}).get(service, {})
    
    def get_text_processing_config(self, section):
        """Get text processing configuration"""
        return self.app_config.get("text_processing", {}).get(section, {})
    
    def reload(self):
        """Reload all configurations (useful for dynamic updates)"""
        self._app_config = None
        self._skills_config = None
        self._domains_config = None
        self._skill_graph_config = None
        self._loaded_files.clear()
    
    def get_loaded_files(self):
        """Get list of loaded configuration files"""
        return list(self._loaded_files)


@lru_cache(maxsize=1)
def get_config_loader():
    """Get singleton instance of config loader"""
    return ConfigLoader()


# Convenience functions
def get_all_skills():
    """Get all skills"""
    return get_config_loader().get_all_skills()


def get_all_domains():
    """Get all domains"""
    return get_config_loader().get_domains()


def get_skill_categories():
    """Get skill categories"""
    return get_config_loader().get_skill_categories()


def get_specialization_mapping():
    """Get specialization mapping"""
    return get_config_loader().get_specializations()


def get_internship_keywords():
    """Get internship keywords"""
    return get_config_loader().get_internship_keywords()


def get_skill_graph():
    """Get skill graph"""
    return get_config_loader().get_skill_graph()


def get_confidence_weights():
    """Get confidence score weights"""
    return get_config_loader().get_confidence_weights()


def get_constraint(key, default=None):
    """Get a constraint value"""
    return get_config_loader().get_constraint(key, default)


def get_api_config(service):
    """Get API configuration for a service"""
    return get_config_loader().get_api_config(service)


def categorize_job_by_domain(job):
    """Categorize a job by domain"""
    if not job:
        return None
    
    job_domain = str(job.get("domain", "")).lower()
    domains = get_all_domains()
    
    # Try exact match first
    if job_domain in {d.lower() for d in domains.keys()}:
        return job_domain
    
    # Try to find by keywords
    job_title = str(job.get("title", "")).lower()
    job_desc = str(job.get("description", "")).lower()
    combined = f"{job_title} {job_desc}"
    
    for domain, config in domains.items():
        keywords = config.get("keywords", [])
        if any(kw.lower() in combined for kw in keywords):
            return domain
    
    return job_domain or "Other"


def is_internship(job):
    """Check if a job is an internship"""
    if not job:
        return False
    
    internship_keywords = get_internship_keywords()
    
    title = str(job.get("title", "")).lower()
    description = str(job.get("description", "")).lower()
    record_type = str(job.get("record_type", "")).lower()
    
    combined = f"{title} {description} {record_type}"
    
    return (
        any(kw.lower() in combined for kw in internship_keywords)
        or record_type == "internship"
    )
