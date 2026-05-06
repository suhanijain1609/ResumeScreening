"""
LLM-based Resume Evaluator
Uses OpenAI or Azure OpenAI GPT models to intelligently evaluate and score resumes.
"""

import os
import json
from typing import Dict, List, Optional
from openai import OpenAI, AzureOpenAI

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    OPENAI_API_KEY, 
    AZURE_OPENAI_API_KEY, 
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT,
    AZURE_OPENAI_API_VERSION,
    USE_AZURE
)


class LLMEvaluator:
    """Evaluate resumes using LLM for intelligent scoring."""
    
    def __init__(self, api_key: str = None, use_azure: bool = None):
        self.use_azure = use_azure if use_azure is not None else USE_AZURE
        
        if self.use_azure:
            # Azure OpenAI configuration
            self.api_key = api_key or AZURE_OPENAI_API_KEY
            if not self.api_key or not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_DEPLOYMENT:
                raise ValueError("Azure OpenAI configuration incomplete. Check .env file.")
            
            self.client = AzureOpenAI(
                api_key=self.api_key,
                api_version=AZURE_OPENAI_API_VERSION,
                azure_endpoint=AZURE_OPENAI_ENDPOINT
            )
            self.model = AZURE_OPENAI_DEPLOYMENT
        else:
            # Standard OpenAI configuration
            self.api_key = api_key or OPENAI_API_KEY
            if not self.api_key:
                raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in .env file")
            
            self.client = OpenAI(api_key=self.api_key)
            self.model = "gpt-4o-mini"
    
    def evaluate_resume(self, resume_text: str, candidate_id: str = "") -> Dict:
        """Evaluate a single resume using LLM."""
        
        prompt = f"""You are an expert technical recruiter evaluating resumes for Python Developer and Generative AI Engineer positions.

Analyze the following resume and provide a detailed evaluation:

RESUME:
{resume_text[:4000]}

Evaluate the candidate on the following criteria and provide scores from 0-100:

1. **Python Fundamentals** (0-100): Assess knowledge of Python programming, including:
   - Core Python concepts (OOP, decorators, generators, comprehensions)
   - Data manipulation libraries (Pandas, NumPy)
   - Web frameworks (FastAPI, Flask, Django)
   - Testing and code quality
   - Async programming, multithreading

2. **Generative AI Skills** (0-100): Assess knowledge of:
   - LLM frameworks (LangChain, LlamaIndex)
   - OpenAI/Azure OpenAI API usage
   - RAG (Retrieval Augmented Generation) architecture
   - Vector databases and embeddings
   - Prompt engineering
   - Fine-tuning and model deployment
   - Multi-agent systems

3. **Overall Experience** (0-100): Consider:
   - Years of relevant experience
   - Quality and relevance of past projects
   - Industry exposure
   - Problem-solving demonstrated

4. **Project Relevance** (0-100): Evaluate:
   - Relevance of projects to Python/GenAI roles
   - Complexity and impact of projects
   - Innovation and technical depth

Respond ONLY with a valid JSON object in this exact format:
{{
    "python_score": <0-100>,
    "genai_score": <0-100>,
    "experience_score": <0-100>,
    "project_score": <0-100>,
    "key_strengths": ["strength1", "strength2", "strength3"],
    "key_skills": ["skill1", "skill2", "skill3", "skill4", "skill5"],
    "areas_of_concern": ["concern1"],
    "recommendation": "Strong Hire / Hire / Maybe / No Hire",
    "summary": "Brief 2-3 sentence evaluation summary"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert technical recruiter. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            content = response.choices[0].message.content.strip()
            
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            content = content.strip()
            
            evaluation = json.loads(content)
            
            evaluation["candidate_id"] = candidate_id
            evaluation["llm_evaluated"] = True
            
            total_score = (
                evaluation.get("python_score", 0) * 0.30 +
                evaluation.get("genai_score", 0) * 0.35 +
                evaluation.get("experience_score", 0) * 0.20 +
                evaluation.get("project_score", 0) * 0.15
            )
            evaluation["total_score"] = round(total_score, 2)
            
            return evaluation
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error for {candidate_id}: {e}")
            return self._default_evaluation(candidate_id)
        except Exception as e:
            print(f"LLM evaluation error for {candidate_id}: {e}")
            return self._default_evaluation(candidate_id)
    
    def _default_evaluation(self, candidate_id: str) -> Dict:
        """Return default evaluation when LLM fails."""
        return {
            "candidate_id": candidate_id,
            "python_score": 50,
            "genai_score": 50,
            "experience_score": 50,
            "project_score": 50,
            "total_score": 50,
            "key_strengths": ["Unable to evaluate"],
            "key_skills": [],
            "areas_of_concern": ["LLM evaluation failed"],
            "recommendation": "Manual Review Required",
            "summary": "Automatic evaluation was not possible. Manual review recommended.",
            "llm_evaluated": False
        }
    
    def batch_evaluate(self, resumes: List[Dict], progress_callback=None) -> List[Dict]:
        """Evaluate multiple resumes."""
        evaluations = []
        total = len(resumes)
        
        for i, resume in enumerate(resumes):
            candidate_id = resume.get("candidate_id", f"CAND_{i+1:03d}")
            resume_text = resume.get("raw_text", "")
            
            if progress_callback:
                progress_callback(i + 1, total, candidate_id)
            
            evaluation = self.evaluate_resume(resume_text, candidate_id)
            evaluation["filename"] = resume.get("filename", "")
            evaluations.append(evaluation)
        
        return evaluations
    
    def get_skill_insights(self, evaluations: List[Dict]) -> Dict:
        """Analyze skill patterns across all evaluated candidates."""
        all_skills = []
        all_strengths = []
        
        for eval_data in evaluations:
            all_skills.extend(eval_data.get("key_skills", []))
            all_strengths.extend(eval_data.get("key_strengths", []))
        
        from collections import Counter
        skill_counts = Counter(all_skills)
        strength_counts = Counter(all_strengths)
        
        avg_python = sum(e.get("python_score", 0) for e in evaluations) / len(evaluations)
        avg_genai = sum(e.get("genai_score", 0) for e in evaluations) / len(evaluations)
        avg_exp = sum(e.get("experience_score", 0) for e in evaluations) / len(evaluations)
        
        recommendations = Counter(e.get("recommendation", "Unknown") for e in evaluations)
        
        return {
            "top_skills": skill_counts.most_common(10),
            "top_strengths": strength_counts.most_common(5),
            "avg_python_score": round(avg_python, 2),
            "avg_genai_score": round(avg_genai, 2),
            "avg_experience_score": round(avg_exp, 2),
            "recommendations_distribution": dict(recommendations),
            "total_evaluated": len(evaluations)
        }


class HybridScorer:
    """Combine rule-based and LLM-based scoring."""
    
    def __init__(self, use_llm: bool = True, api_key: str = None):
        self.use_llm = use_llm
        self.llm_evaluator = None
        
        if use_llm:
            try:
                self.llm_evaluator = LLMEvaluator(api_key)
            except Exception as e:
                print(f"LLM initialization failed: {e}. Falling back to rule-based scoring.")
                self.use_llm = False
    
    def score_candidate(self, resume_data: Dict, features: Dict, feature_scores: Dict) -> Dict:
        """Score a candidate using hybrid approach."""
        
        rule_based_score = (
            feature_scores.get("python_score", 0) * 30 +
            feature_scores.get("genai_score", 0) * 35 +
            feature_scores.get("experience_score", 0) * 20 +
            feature_scores.get("education_score", 0) * 10 +
            feature_scores.get("projects_score", 0) * 5
        )
        
        result = {
            "candidate_id": resume_data.get("candidate_id", ""),
            "filename": resume_data.get("filename", ""),
            "rule_based_score": round(rule_based_score, 2),
            "features": features,
            "feature_scores": feature_scores
        }
        
        if self.use_llm and self.llm_evaluator:
            llm_eval = self.llm_evaluator.evaluate_resume(
                resume_data.get("raw_text", ""),
                resume_data.get("candidate_id", "")
            )
            
            result["llm_evaluation"] = llm_eval
            result["llm_score"] = llm_eval.get("total_score", 50)
            
            final_score = (rule_based_score * 0.3) + (llm_eval.get("total_score", 50) * 0.7)
            result["final_score"] = round(final_score, 2)
            result["key_skills"] = llm_eval.get("key_skills", [])
            result["key_strengths"] = llm_eval.get("key_strengths", [])
            result["recommendation"] = llm_eval.get("recommendation", "")
            result["summary"] = llm_eval.get("summary", "")
        else:
            result["final_score"] = rule_based_score
            result["key_skills"] = features.get("python_skills", [])[:5] + features.get("genai_skills", [])[:5]
            result["key_strengths"] = []
            result["recommendation"] = self._get_recommendation(rule_based_score)
            result["summary"] = f"Rule-based evaluation. Score: {rule_based_score:.1f}/100"
        
        return result
    
    def _get_recommendation(self, score: float) -> str:
        """Get recommendation based on score."""
        if score >= 75:
            return "Strong Hire"
        elif score >= 60:
            return "Hire"
        elif score >= 45:
            return "Maybe"
        else:
            return "No Hire"


if __name__ == "__main__":
    sample_resume = """
    John Doe
    Software Engineer with 5 years of experience
    
    Skills: Python, LangChain, OpenAI, FastAPI, RAG, Vector Databases, ChromaDB
    
    Experience:
    - Senior AI Engineer at TechCorp (2022-Present)
      Built RAG-based document QA system using LangChain and OpenAI
      Implemented multi-agent systems for automated workflows
    
    - Python Developer at DataCo (2019-2022)
      Developed REST APIs using FastAPI
      Built data pipelines with Pandas and NumPy
    
    Education: B.Tech Computer Science, IIT Delhi, CGPA: 8.5
    """
    
    try:
        evaluator = LLMEvaluator()
        result = evaluator.evaluate_resume(sample_resume, "TEST_001")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Test failed: {e}")
