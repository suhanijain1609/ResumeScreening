"""
Ranking Engine Module
Ranks candidates based on their evaluation scores and provides insights.
"""

import pandas as pd
from typing import List, Dict, Tuple
from collections import Counter

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TOP_CANDIDATES_COUNT


class RankingEngine:
    """Rank and analyze candidates based on evaluation scores."""
    
    def __init__(self):
        self.candidates = []
        self.ranked_candidates = []
    
    def rank_candidates(self, candidate_scores: List[Dict]) -> List[Dict]:
        """Rank candidates by their final score."""
        self.candidates = candidate_scores.copy()
        
        sorted_candidates = sorted(
            self.candidates,
            key=lambda x: x.get("final_score", 0),
            reverse=True
        )
        
        for i, candidate in enumerate(sorted_candidates):
            candidate["rank"] = i + 1
            candidate["percentile"] = round(
                (len(sorted_candidates) - i) / len(sorted_candidates) * 100, 1
            )
        
        self.ranked_candidates = sorted_candidates
        return sorted_candidates
    
    def get_top_candidates(self, n: int = TOP_CANDIDATES_COUNT) -> List[Dict]:
        """Get top N candidates."""
        if not self.ranked_candidates:
            return []
        return self.ranked_candidates[:n]
    
    def get_candidate_by_id(self, candidate_id: str) -> Dict:
        """Get candidate details by ID."""
        for candidate in self.ranked_candidates:
            if candidate.get("candidate_id") == candidate_id:
                return candidate
        return {}
    
    def get_score_distribution(self) -> Dict:
        """Get score distribution statistics."""
        if not self.ranked_candidates:
            return {}
        
        scores = [c.get("final_score", 0) for c in self.ranked_candidates]
        
        return {
            "min": min(scores),
            "max": max(scores),
            "mean": sum(scores) / len(scores),
            "median": sorted(scores)[len(scores) // 2],
            "std": self._calculate_std(scores),
            "ranges": {
                "excellent (80-100)": len([s for s in scores if s >= 80]),
                "good (60-79)": len([s for s in scores if 60 <= s < 80]),
                "average (40-59)": len([s for s in scores if 40 <= s < 60]),
                "below_average (0-39)": len([s for s in scores if s < 40])
            }
        }
    
    def _calculate_std(self, values: List[float]) -> float:
        """Calculate standard deviation."""
        if not values:
            return 0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5
    
    def get_skill_analysis(self) -> Dict:
        """Analyze skills across all candidates."""
        all_python_skills = []
        all_genai_skills = []
        all_key_skills = []
        
        for candidate in self.ranked_candidates:
            features = candidate.get("features", {})
            all_python_skills.extend(features.get("python_skills", []))
            all_genai_skills.extend(features.get("genai_skills", []))
            all_key_skills.extend(candidate.get("key_skills", []))
        
        python_counts = Counter(all_python_skills)
        genai_counts = Counter(all_genai_skills)
        key_skill_counts = Counter(all_key_skills)
        
        return {
            "top_python_skills": python_counts.most_common(10),
            "top_genai_skills": genai_counts.most_common(10),
            "top_overall_skills": key_skill_counts.most_common(15),
            "unique_python_skills": len(set(all_python_skills)),
            "unique_genai_skills": len(set(all_genai_skills)),
            "avg_python_skills_per_candidate": len(all_python_skills) / len(self.ranked_candidates) if self.ranked_candidates else 0,
            "avg_genai_skills_per_candidate": len(all_genai_skills) / len(self.ranked_candidates) if self.ranked_candidates else 0
        }
    
    def get_top_candidates_insights(self, n: int = TOP_CANDIDATES_COUNT) -> Dict:
        """Get insights specifically for top N candidates."""
        top_candidates = self.get_top_candidates(n)
        
        if not top_candidates:
            return {}
        
        python_skills_in_top = []
        genai_skills_in_top = []
        experience_years = []
        recommendations = []
        
        for candidate in top_candidates:
            features = candidate.get("features", {})
            python_skills_in_top.extend(features.get("python_skills", []))
            genai_skills_in_top.extend(features.get("genai_skills", []))
            experience_years.append(features.get("experience_years", 0))
            recommendations.append(candidate.get("recommendation", "Unknown"))
        
        return {
            "common_python_skills": Counter(python_skills_in_top).most_common(5),
            "common_genai_skills": Counter(genai_skills_in_top).most_common(5),
            "avg_experience_years": sum(experience_years) / len(experience_years) if experience_years else 0,
            "experience_range": f"{min(experience_years)}-{max(experience_years)} years" if experience_years else "N/A",
            "recommendations": dict(Counter(recommendations)),
            "score_range": f"{top_candidates[-1].get('final_score', 0):.1f} - {top_candidates[0].get('final_score', 0):.1f}"
        }
    
    def get_shortlisting_factors(self) -> List[Dict]:
        """Identify key factors that differentiate top candidates from others."""
        if len(self.ranked_candidates) < 10:
            return []
        
        top_10 = self.ranked_candidates[:10]
        bottom_half = self.ranked_candidates[len(self.ranked_candidates)//2:]
        
        factors = []
        
        top_genai_count = sum(
            len(c.get("features", {}).get("genai_skills", []))
            for c in top_10
        ) / len(top_10)
        
        bottom_genai_count = sum(
            len(c.get("features", {}).get("genai_skills", []))
            for c in bottom_half
        ) / len(bottom_half)
        
        factors.append({
            "factor": "GenAI Skills Count",
            "top_10_avg": round(top_genai_count, 1),
            "bottom_half_avg": round(bottom_genai_count, 1),
            "impact": "HIGH" if top_genai_count > bottom_genai_count * 1.5 else "MEDIUM"
        })
        
        top_python_count = sum(
            len(c.get("features", {}).get("python_skills", []))
            for c in top_10
        ) / len(top_10)
        
        bottom_python_count = sum(
            len(c.get("features", {}).get("python_skills", []))
            for c in bottom_half
        ) / len(bottom_half)
        
        factors.append({
            "factor": "Python Skills Count",
            "top_10_avg": round(top_python_count, 1),
            "bottom_half_avg": round(bottom_python_count, 1),
            "impact": "HIGH" if top_python_count > bottom_python_count * 1.3 else "MEDIUM"
        })
        
        top_exp = sum(
            c.get("features", {}).get("experience_years", 0)
            for c in top_10
        ) / len(top_10)
        
        bottom_exp = sum(
            c.get("features", {}).get("experience_years", 0)
            for c in bottom_half
        ) / len(bottom_half)
        
        factors.append({
            "factor": "Years of Experience",
            "top_10_avg": round(top_exp, 1),
            "bottom_half_avg": round(bottom_exp, 1),
            "impact": "MEDIUM"
        })
        
        return factors
    
    def export_to_dataframe(self) -> pd.DataFrame:
        """Export ranked candidates to a pandas DataFrame."""
        if not self.ranked_candidates:
            return pd.DataFrame()
        
        export_data = []
        for candidate in self.ranked_candidates:
            features = candidate.get("features", {})
            export_data.append({
                "Rank": candidate.get("rank"),
                "Candidate_ID": candidate.get("candidate_id"),
                "Final_Score": candidate.get("final_score"),
                "Python_Skills_Count": features.get("python_skill_count", 0),
                "GenAI_Skills_Count": features.get("genai_skill_count", 0),
                "Experience_Years": features.get("experience_years", 0),
                "Key_Skills": ", ".join(candidate.get("key_skills", [])[:5]),
                "Recommendation": candidate.get("recommendation", ""),
                "Percentile": candidate.get("percentile")
            })
        
        return pd.DataFrame(export_data)
    
    def export_to_csv(self, filepath: str) -> str:
        """Export ranked candidates to CSV file."""
        df = self.export_to_dataframe()
        df.to_csv(filepath, index=False)
        return filepath


def create_submission_file(ranked_candidates: List[Dict], output_path: str, candidate_name: str = "Candidate") -> str:
    """Create the submission CSV file as per requirements."""
    submission_data = []
    
    for candidate in ranked_candidates:
        submission_data.append({
            "Candidate_Identifier": candidate.get("candidate_id"),
            "Score_Probability": candidate.get("final_score") / 100,
            "Rank": candidate.get("rank")
        })
    
    df = pd.DataFrame(submission_data)
    
    filename = f"{candidate_name.replace(' ', '')}_Submission.csv"
    full_path = os.path.join(output_path, filename)
    df.to_csv(full_path, index=False)
    
    return full_path


if __name__ == "__main__":
    sample_candidates = [
        {"candidate_id": "CAND_001", "final_score": 85, "features": {"python_skill_count": 8, "genai_skill_count": 6, "experience_years": 5}},
        {"candidate_id": "CAND_002", "final_score": 72, "features": {"python_skill_count": 6, "genai_skill_count": 4, "experience_years": 3}},
        {"candidate_id": "CAND_003", "final_score": 91, "features": {"python_skill_count": 10, "genai_skill_count": 8, "experience_years": 7}},
    ]
    
    engine = RankingEngine()
    ranked = engine.rank_candidates(sample_candidates)
    
    print("Top candidates:")
    for c in engine.get_top_candidates(3):
        print(f"  Rank {c['rank']}: {c['candidate_id']} - Score: {c['final_score']}")
    
    print("\nScore Distribution:", engine.get_score_distribution())
