"""
Feature Extraction Module
Extracts relevant features from resume text for scoring and ranking.
"""

import re
from typing import Dict, List, Optional
from collections import Counter

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import PYTHON_SKILLS, GENAI_SKILLS


class FeatureExtractor:
    """Extract features from resume text for candidate evaluation."""
    
    def __init__(self):
        self.python_skills = [s.lower() for s in PYTHON_SKILLS]
        self.genai_skills = [s.lower() for s in GENAI_SKILLS]
    
    def extract_all_features(self, resume_text: str) -> Dict:
        """Extract all features from resume text."""
        text_lower = resume_text.lower()
        
        features = {
            "python_skills": self._extract_python_skills(text_lower),
            "genai_skills": self._extract_genai_skills(text_lower),
            "experience_years": self._extract_experience_years(resume_text),
            "education": self._extract_education(text_lower),
            "certifications": self._extract_certifications(text_lower),
            "projects_count": self._count_projects(text_lower),
            "word_count": len(resume_text.split()),
            "has_github": self._has_github(text_lower),
            "has_linkedin": self._has_linkedin(text_lower)
        }
        
        features["python_skill_count"] = len(features["python_skills"])
        features["genai_skill_count"] = len(features["genai_skills"])
        features["total_skills_count"] = features["python_skill_count"] + features["genai_skill_count"]
        
        return features
    
    def _extract_python_skills(self, text: str) -> List[str]:
        """Extract Python-related skills from text."""
        found_skills = []
        
        for skill in self.python_skills:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                found_skills.append(skill)
        
        return list(set(found_skills))
    
    def _extract_genai_skills(self, text: str) -> List[str]:
        """Extract GenAI/LLM related skills from text."""
        found_skills = []
        
        for skill in self.genai_skills:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                found_skills.append(skill)
        
        return list(set(found_skills))
    
    def _extract_experience_years(self, text: str) -> int:
        """Extract years of experience from resume text."""
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'experience\s*(?:of)?\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*(?:in|of)\s*(?:software|development|programming)',
            r'(?:total|overall)\s*(?:experience)?\s*(?:of)?\s*(\d+)\+?\s*years?'
        ]
        
        years_found = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            years_found.extend([int(m) for m in matches])
        
        if years_found:
            return max(years_found)
        
        job_patterns = [
            r'(\d{4})\s*[-–]\s*(?:present|current|now|\d{4})',
        ]
        
        for pattern in job_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                start_years = [int(y) for y in matches]
                if start_years:
                    earliest = min(start_years)
                    return 2024 - earliest
        
        return 0
    
    def _extract_education(self, text: str) -> Dict:
        """Extract education details from resume text."""
        education = {
            "degree": None,
            "has_masters": False,
            "has_bachelors": False,
            "has_phd": False,
            "cgpa": None
        }
        
        if any(term in text for term in ['phd', 'ph.d', 'doctorate', 'doctoral']):
            education["has_phd"] = True
            education["degree"] = "PhD"
        
        if any(term in text for term in ['master', 'm.tech', 'mtech', 'msc', 'm.sc', 'mba', 'mca']):
            education["has_masters"] = True
            if not education["degree"]:
                education["degree"] = "Masters"
        
        if any(term in text for term in ['bachelor', 'b.tech', 'btech', 'b.e', 'bsc', 'b.sc', 'bca']):
            education["has_bachelors"] = True
            if not education["degree"]:
                education["degree"] = "Bachelors"
        
        cgpa_patterns = [
            r'cgpa\s*[:\-]?\s*(\d+\.?\d*)',
            r'gpa\s*[:\-]?\s*(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*/\s*10',
            r'(\d+\.?\d*)\s*cgpa'
        ]
        
        for pattern in cgpa_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                cgpa = float(match.group(1))
                if 0 <= cgpa <= 10:
                    education["cgpa"] = cgpa
                    break
        
        return education
    
    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications from resume text."""
        cert_keywords = [
            'aws certified', 'google cloud', 'azure certified', 'microsoft certified',
            'tensorflow', 'pytorch', 'deep learning specialization', 'machine learning',
            'coursera', 'udacity', 'professional certificate', 'langchain',
            'prompt engineering', 'certified developer'
        ]
        
        found_certs = []
        for cert in cert_keywords:
            if cert in text:
                found_certs.append(cert)
        
        return found_certs
    
    def _count_projects(self, text: str) -> int:
        """Count number of projects mentioned in resume."""
        project_indicators = [
            r'project\s*[:\-]',
            r'•\s*(?:developed|built|created|implemented|designed)',
            r'key\s*projects?',
            r'personal\s*projects?'
        ]
        
        count = 0
        for pattern in project_indicators:
            matches = re.findall(pattern, text, re.IGNORECASE)
            count += len(matches)
        
        return min(count, 10)
    
    def _has_github(self, text: str) -> bool:
        """Check if resume has GitHub profile."""
        return 'github.com' in text or 'github' in text
    
    def _has_linkedin(self, text: str) -> bool:
        """Check if resume has LinkedIn profile."""
        return 'linkedin.com' in text or 'linkedin' in text


def calculate_feature_scores(features: Dict) -> Dict:
    """Calculate normalized scores for each feature category."""
    scores = {}
    
    python_count = features.get("python_skill_count", 0)
    if python_count >= 10:
        scores["python_score"] = 1.0
    elif python_count >= 7:
        scores["python_score"] = 0.85
    elif python_count >= 5:
        scores["python_score"] = 0.7
    elif python_count >= 3:
        scores["python_score"] = 0.5
    elif python_count >= 1:
        scores["python_score"] = 0.3
    else:
        scores["python_score"] = 0.0
    
    genai_count = features.get("genai_skill_count", 0)
    if genai_count >= 10:
        scores["genai_score"] = 1.0
    elif genai_count >= 7:
        scores["genai_score"] = 0.85
    elif genai_count >= 5:
        scores["genai_score"] = 0.7
    elif genai_count >= 3:
        scores["genai_score"] = 0.5
    elif genai_count >= 1:
        scores["genai_score"] = 0.3
    else:
        scores["genai_score"] = 0.0
    
    exp_years = features.get("experience_years", 0)
    if exp_years >= 5:
        scores["experience_score"] = 1.0
    elif exp_years >= 3:
        scores["experience_score"] = 0.8
    elif exp_years >= 2:
        scores["experience_score"] = 0.6
    elif exp_years >= 1:
        scores["experience_score"] = 0.4
    else:
        scores["experience_score"] = 0.2
    
    education = features.get("education", {})
    if education.get("has_phd"):
        scores["education_score"] = 1.0
    elif education.get("has_masters"):
        scores["education_score"] = 0.85
    elif education.get("has_bachelors"):
        scores["education_score"] = 0.7
    else:
        scores["education_score"] = 0.5
    
    if education.get("cgpa"):
        cgpa = education["cgpa"]
        if cgpa >= 8.5:
            scores["education_score"] = min(1.0, scores["education_score"] + 0.1)
        elif cgpa >= 7.5:
            scores["education_score"] = min(1.0, scores["education_score"] + 0.05)
    
    projects = features.get("projects_count", 0)
    certs = len(features.get("certifications", []))
    scores["projects_score"] = min(1.0, (projects * 0.1 + certs * 0.15))
    
    return scores


if __name__ == "__main__":
    sample_text = """
    Software Engineer with 5 years of experience in Python development.
    Skills: Python, Pandas, NumPy, LangChain, OpenAI, RAG, FastAPI, Docker
    Education: B.Tech in Computer Science, CGPA: 8.5
    Projects: Built RAG-based chatbot using LangChain and OpenAI
    Certifications: AWS Certified Developer, Deep Learning Specialization
    GitHub: github.com/sample
    """
    
    extractor = FeatureExtractor()
    features = extractor.extract_all_features(sample_text)
    scores = calculate_feature_scores(features)
    
    print("Features:", features)
    print("Scores:", scores)
