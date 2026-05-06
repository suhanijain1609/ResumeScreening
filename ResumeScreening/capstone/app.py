"""
AI-Powered Resume Screening System
Streamlit Application for identifying and ranking top candidates
"""

import os
import sys
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.resume_parser import ResumeParser
from src.feature_extractor import FeatureExtractor, calculate_feature_scores
from src.llm_evaluator import HybridScorer
from src.ranking_engine import RankingEngine, create_submission_file
from config import (
    TOP_CANDIDATES_COUNT, OPENAI_API_KEY,
    AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, 
    AZURE_OPENAI_DEPLOYMENT, AZURE_OPENAI_API_VERSION, USE_AZURE
)
from openai import OpenAI, AzureOpenAI

load_dotenv()


def validate_api_key() -> tuple[bool, str, bool]:
    """Validate OpenAI or Azure OpenAI API key. Returns (is_valid, message, use_azure)."""
    
    # Check Azure OpenAI first
    if AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_DEPLOYMENT:
        try:
            client = AzureOpenAI(
                api_key=AZURE_OPENAI_API_KEY,
                api_version=AZURE_OPENAI_API_VERSION,
                azure_endpoint=AZURE_OPENAI_ENDPOINT
            )
            # Test with a simple completion
            client.chat.completions.create(
                model=AZURE_OPENAI_DEPLOYMENT,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5
            )
            return True, "Azure OpenAI connected", True
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "invalid" in error_msg.lower():
                return False, "Azure: Invalid API key", True
            elif "404" in error_msg:
                return False, "Azure: Deployment not found", True
            elif "429" in error_msg:
                return True, "Azure OpenAI connected (rate limited)", True
            else:
                return False, f"Azure error: {error_msg[:40]}", True
    
    # Check standard OpenAI
    if OPENAI_API_KEY and OPENAI_API_KEY != "your_openai_api_key_here" and len(OPENAI_API_KEY) > 20:
        try:
            client = OpenAI(api_key=OPENAI_API_KEY)
            client.models.list()
            return True, "OpenAI connected", False
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "invalid_api_key" in error_msg:
                return False, "OpenAI: Invalid API key", False
            elif "429" in error_msg:
                return True, "OpenAI connected (rate limited)", False
            else:
                return False, f"OpenAI error: {error_msg[:40]}", False
    
    return False, "No API key configured", False

st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .candidate-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1E88E5;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .skill-tag {
        display: inline-block;
        background-color: #E3F2FD;
        color: #1565C0;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        margin: 0.1rem;
        font-size: 0.85rem;
    }
    .genai-tag {
        background-color: #F3E5F5;
        color: #7B1FA2;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'resumes_loaded' not in st.session_state:
        st.session_state.resumes_loaded = False
    if 'parsed_resumes' not in st.session_state:
        st.session_state.parsed_resumes = []
    if 'ranked_candidates' not in st.session_state:
        st.session_state.ranked_candidates = []
    if 'evaluation_complete' not in st.session_state:
        st.session_state.evaluation_complete = False
    if 'insights' not in st.session_state:
        st.session_state.insights = {}


def load_and_parse_resumes(resume_dir: str):
    """Load and parse resumes from directory."""
    parser = ResumeParser()
    parsed = parser.parse_directory(resume_dir)
    return parsed, parser.get_statistics()


def evaluate_candidates(parsed_resumes: list, use_llm: bool = True, api_key: str = None):
    """Evaluate all candidates and return scored results."""
    feature_extractor = FeatureExtractor()
    scorer = HybridScorer(use_llm=use_llm, api_key=api_key)
    ranking_engine = RankingEngine()
    
    candidate_scores = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    total = len(parsed_resumes)
    
    for i, resume in enumerate(parsed_resumes):
        status_text.text(f"Evaluating candidate {i+1}/{total}: {resume.get('candidate_id', 'Unknown')}")
        progress_bar.progress((i + 1) / total)
        
        features = feature_extractor.extract_all_features(resume.get("raw_text", ""))
        feature_scores = calculate_feature_scores(features)
        
        scored_candidate = scorer.score_candidate(resume, features, feature_scores)
        candidate_scores.append(scored_candidate)
    
    ranked = ranking_engine.rank_candidates(candidate_scores)
    
    insights = {
        "score_distribution": ranking_engine.get_score_distribution(),
        "skill_analysis": ranking_engine.get_skill_analysis(),
        "top_insights": ranking_engine.get_top_candidates_insights(),
        "shortlisting_factors": ranking_engine.get_shortlisting_factors()
    }
    
    progress_bar.empty()
    status_text.empty()
    
    return ranked, insights, ranking_engine


def render_sidebar():
    """Render sidebar with controls."""
    st.sidebar.title("⚙️ Settings")
    
    default_path = os.path.join(os.path.dirname(__file__), "data", "resumes")
    resume_dir = st.sidebar.text_input(
        "Resume Directory",
        value=default_path,
        help="Path to directory containing resume files"
    )
    
    # Cache validation result to avoid repeated API calls
    cache_key = f"{AZURE_OPENAI_API_KEY}_{AZURE_OPENAI_ENDPOINT}_{OPENAI_API_KEY}"
    if 'api_key_validated' not in st.session_state or st.session_state.get('cached_key_hash') != cache_key:
        with st.sidebar.status("Validating API key...", expanded=False):
            is_valid, message, use_azure = validate_api_key()
        st.session_state.api_key_validated = is_valid
        st.session_state.api_key_message = message
        st.session_state.use_azure = use_azure
        st.session_state.cached_key_hash = cache_key
    
    is_valid = st.session_state.api_key_validated
    message = st.session_state.api_key_message
    use_azure = st.session_state.get('use_azure', False)
    
    if is_valid:
        st.sidebar.success(f"✅ {message}")
        use_llm = st.sidebar.checkbox(
            "Use LLM Evaluation",
            value=True,
            help="Enable GPT-based intelligent evaluation"
        )
    else:
        st.sidebar.error(f"❌ {message}")
        st.sidebar.caption("Configure API keys in .env file")
        use_llm = False
    
    top_n = st.sidebar.slider(
        "Number of Top Candidates",
        min_value=5,
        max_value=20,
        value=TOP_CANDIDATES_COUNT,
        help="Number of top candidates to display"
    )
    
    st.sidebar.markdown("---")
    
    # Show evaluation mode
    if use_llm and is_valid:
        provider = "Azure OpenAI" if use_azure else "OpenAI"
        st.sidebar.info(f"🤖 Mode: LLM ({provider}) + Rule-based")
    else:
        st.sidebar.info("📋 Mode: Rule-based only")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Quick Stats")
    
    if st.session_state.evaluation_complete:
        st.sidebar.metric("Total Resumes", len(st.session_state.parsed_resumes))
        st.sidebar.metric("Evaluated", len(st.session_state.ranked_candidates))
        if st.session_state.ranked_candidates:
            top_score = st.session_state.ranked_candidates[0].get("final_score", 0)
            st.sidebar.metric("Top Score", f"{top_score:.1f}")
    
    api_key = AZURE_OPENAI_API_KEY if use_azure else OPENAI_API_KEY
    return resume_dir, use_llm and is_valid, api_key, top_n


def render_top_candidates(top_candidates: list):
    """Render top candidates section."""
    st.markdown("## 🏆 Top 10 Shortlisted Candidates")
    
    for i, candidate in enumerate(top_candidates):
        with st.expander(
            f"**#{candidate['rank']} - {candidate['candidate_id']}** | Score: {candidate['final_score']:.1f}/100",
            expanded=(i < 3)
        ):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.markdown("**📈 Scores**")
                features = candidate.get("features", {})
                
                if "llm_evaluation" in candidate:
                    llm = candidate["llm_evaluation"]
                    st.write(f"- Python Skills: {llm.get('python_score', 'N/A')}/100")
                    st.write(f"- GenAI Skills: {llm.get('genai_score', 'N/A')}/100")
                    st.write(f"- Experience: {llm.get('experience_score', 'N/A')}/100")
                    st.write(f"- Projects: {llm.get('project_score', 'N/A')}/100")
                else:
                    st.write(f"- Python Skills: {features.get('python_skill_count', 0)} found")
                    st.write(f"- GenAI Skills: {features.get('genai_skill_count', 0)} found")
                    st.write(f"- Experience: {features.get('experience_years', 0)} years")
            
            with col2:
                st.markdown("**🔑 Key Skills**")
                skills = candidate.get("key_skills", [])
                if skills:
                    skills_html = " ".join([f'<span class="skill-tag">{s}</span>' for s in skills[:8]])
                    st.markdown(skills_html, unsafe_allow_html=True)
                else:
                    st.write("No key skills extracted")
            
            with col3:
                st.markdown("**✅ Recommendation**")
                rec = candidate.get("recommendation", "N/A")
                if rec == "Strong Hire":
                    st.success(rec)
                elif rec == "Hire":
                    st.info(rec)
                elif rec == "Maybe":
                    st.warning(rec)
                else:
                    st.error(rec)
            
            if candidate.get("summary"):
                st.markdown("**📝 Summary**")
                st.write(candidate["summary"])
            
            if candidate.get("key_strengths"):
                st.markdown("**💪 Key Strengths**")
                st.write(", ".join(candidate["key_strengths"]))


def render_insights(insights: dict):
    """Render insights and analytics section."""
    st.markdown("## 📊 Insights & Analytics")
    
    tab1, tab2, tab3 = st.tabs(["Score Distribution", "Skill Patterns", "Shortlisting Factors"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            dist = insights.get("score_distribution", {})
            if dist:
                st.markdown("### Score Statistics")
                metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
                with metrics_col1:
                    st.metric("Mean Score", f"{dist.get('mean', 0):.1f}")
                with metrics_col2:
                    st.metric("Median Score", f"{dist.get('median', 0):.1f}")
                with metrics_col3:
                    st.metric("Std Dev", f"{dist.get('std', 0):.1f}")
                
                ranges = dist.get("ranges", {})
                if ranges:
                    fig = px.bar(
                        x=list(ranges.keys()),
                        y=list(ranges.values()),
                        title="Score Distribution by Range",
                        labels={"x": "Score Range", "y": "Number of Candidates"},
                        color=list(ranges.values()),
                        color_continuous_scale="Blues"
                    )
                    st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if st.session_state.ranked_candidates:
                scores = [c.get("final_score", 0) for c in st.session_state.ranked_candidates]
                fig = px.histogram(
                    scores,
                    nbins=20,
                    title="Score Distribution Histogram",
                    labels={"value": "Score", "count": "Frequency"}
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        skill_analysis = insights.get("skill_analysis", {})
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Top Python Skills")
            python_skills = skill_analysis.get("top_python_skills", [])
            if python_skills:
                skills, counts = zip(*python_skills) if python_skills else ([], [])
                fig = px.bar(
                    x=list(counts),
                    y=list(skills),
                    orientation='h',
                    title="Most Common Python Skills",
                    labels={"x": "Count", "y": "Skill"}
                )
                fig.update_layout(yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### Top GenAI Skills")
            genai_skills = skill_analysis.get("top_genai_skills", [])
            if genai_skills:
                skills, counts = zip(*genai_skills) if genai_skills else ([], [])
                fig = px.bar(
                    x=list(counts),
                    y=list(skills),
                    orientation='h',
                    title="Most Common GenAI Skills",
                    labels={"x": "Count", "y": "Skill"},
                    color_discrete_sequence=["#9C27B0"]
                )
                fig.update_layout(yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### Skill Coverage Metrics")
        metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)
        with metrics_col1:
            st.metric("Unique Python Skills", skill_analysis.get("unique_python_skills", 0))
        with metrics_col2:
            st.metric("Unique GenAI Skills", skill_analysis.get("unique_genai_skills", 0))
        with metrics_col3:
            st.metric("Avg Python/Candidate", f"{skill_analysis.get('avg_python_skills_per_candidate', 0):.1f}")
        with metrics_col4:
            st.metric("Avg GenAI/Candidate", f"{skill_analysis.get('avg_genai_skills_per_candidate', 0):.1f}")
    
    with tab3:
        st.markdown("### Key Factors Differentiating Top Candidates")
        
        factors = insights.get("shortlisting_factors", [])
        if factors:
            df_factors = pd.DataFrame(factors)
            st.dataframe(df_factors, use_container_width=True)
            
            st.markdown("### Top 10 vs Bottom 50% Comparison")
            fig = go.Figure()
            
            for factor in factors:
                fig.add_trace(go.Bar(
                    name=factor["factor"],
                    x=["Top 10", "Bottom 50%"],
                    y=[factor["top_10_avg"], factor["bottom_half_avg"]],
                    text=[f"{factor['top_10_avg']:.1f}", f"{factor['bottom_half_avg']:.1f}"],
                    textposition='auto'
                ))
            
            fig.update_layout(
                title="Factor Comparison: Top 10 vs Bottom 50%",
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        top_insights = insights.get("top_insights", {})
        if top_insights:
            st.markdown("### Top 10 Candidates Profile")
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Average Experience:** {top_insights.get('avg_experience_years', 0):.1f} years")
                st.write(f"**Experience Range:** {top_insights.get('experience_range', 'N/A')}")
                st.write(f"**Score Range:** {top_insights.get('score_range', 'N/A')}")
            with col2:
                recs = top_insights.get("recommendations", {})
                if recs:
                    st.write("**Recommendations Distribution:**")
                    for rec, count in recs.items():
                        st.write(f"- {rec}: {count}")


def render_all_candidates_table(ranked_candidates: list):
    """Render table of all candidates."""
    st.markdown("## 📋 All Candidates Ranking")
    
    table_data = []
    for c in ranked_candidates:
        features = c.get("features", {})
        table_data.append({
            "Rank": c.get("rank"),
            "Candidate ID": c.get("candidate_id"),
            "Score": f"{c.get('final_score', 0):.1f}",
            "Python Skills": features.get("python_skill_count", 0),
            "GenAI Skills": features.get("genai_skill_count", 0),
            "Experience (Yrs)": features.get("experience_years", 0),
            "Recommendation": c.get("recommendation", "N/A"),
            "Percentile": f"{c.get('percentile', 0):.0f}%"
        })
    
    df = pd.DataFrame(table_data)
    
    st.dataframe(
        df,
        use_container_width=True,
        height=400,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Score": st.column_config.TextColumn("Score", width="small"),
            "Percentile": st.column_config.TextColumn("Percentile", width="small")
        }
    )
    
    col1, col2 = st.columns(2)
    with col1:
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Full Rankings (CSV)",
            data=csv,
            file_name="all_candidates_ranking.csv",
            mime="text/csv"
        )
    
    with col2:
        top_10_df = df.head(10)
        top_10_csv = top_10_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Top 10 (CSV)",
            data=top_10_csv,
            file_name="top_10_candidates.csv",
            mime="text/csv"
        )


def main():
    """Main application function."""
    initialize_session_state()
    
    st.markdown('<p class="main-header">🤖 AI-Powered Resume Screening System</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Intelligent candidate ranking for Python & GenAI roles</p>', unsafe_allow_html=True)
    
    resume_dir, use_llm, api_key, top_n = render_sidebar()
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start Screening Process", type="primary", use_container_width=True):
            if not os.path.exists(resume_dir):
                st.error(f"Directory not found: {resume_dir}")
                st.info("Please generate resumes first by running: `python src/resume_generator.py`")
                return
            
            if use_llm and not api_key:
                st.warning("No API key provided. Falling back to rule-based evaluation.")
                use_llm = False
            
            with st.spinner("Loading and parsing resumes..."):
                parsed_resumes, stats = load_and_parse_resumes(resume_dir)
                st.session_state.parsed_resumes = parsed_resumes
            
            if not parsed_resumes:
                st.error("No resumes found in the specified directory.")
                return
            
            st.success(f"✅ Loaded {stats['total_resumes']} resumes")
            
            with st.spinner("Evaluating candidates..."):
                ranked, insights, engine = evaluate_candidates(
                    parsed_resumes,
                    use_llm=use_llm,
                    api_key=api_key if use_llm else None
                )
                st.session_state.ranked_candidates = ranked
                st.session_state.insights = insights
                st.session_state.evaluation_complete = True
            
            st.success("✅ Evaluation complete!")
            st.rerun()
    
    if st.session_state.evaluation_complete and st.session_state.ranked_candidates:
        top_candidates = st.session_state.ranked_candidates[:top_n]
        render_top_candidates(top_candidates)
        
        st.markdown("---")
        render_insights(st.session_state.insights)
        
        st.markdown("---")
        render_all_candidates_table(st.session_state.ranked_candidates)
        
        st.markdown("---")
        st.markdown("## 💼 Business Recommendations")
        
        with st.expander("View Recommendations", expanded=True):
            st.markdown("""
            ### How to Use This System in Real Hiring Workflows
            
            1. **Initial Screening**: Use this system as the first filter to reduce 100+ resumes to top 10-20 candidates
            2. **Prioritized Review**: HR can focus manual review on top-ranked candidates first
            3. **Skill Gap Analysis**: Use skill patterns to understand market availability
            4. **Interview Preparation**: Use extracted skills and summaries to prepare targeted interview questions
            
            ### Recommended Improvements for Scalability
            
            1. **Batch Processing**: Implement async processing for handling 1000+ resumes
            2. **Custom Skill Taxonomies**: Allow recruiters to define role-specific skill requirements
            3. **Feedback Loop**: Add recruiter feedback to improve ranking accuracy over time
            4. **Integration**: Connect with ATS systems (Workday, Greenhouse, etc.)
            5. **Bias Detection**: Add fairness metrics to ensure unbiased screening
            
            ### Fairness Considerations
            
            - The system evaluates based on skills and experience only
            - No consideration of name, gender, or demographic information
            - Regular audits recommended to ensure fair outcomes
            """)


if __name__ == "__main__":
    main()
