# AI-Powered Resume Screening System

An intelligent resume screening application that identifies and ranks the top 10 candidates from a pool of 100 resumes based on their Python fundamentals and Generative AI engineering skills.

## 🎯 Project Objectives

- Reduce manual effort in shortlisting candidates
- Improve consistency in evaluation
- Identify high-potential candidates based on skill relevance
- Enhance decision-making using data-driven insights

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Resume Files   │────▶│  Resume Parser   │────▶│ Feature Extract │
│  (PDF/DOCX/TXT) │     │                  │     │                 │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                                                          ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Streamlit UI   │◀────│  Ranking Engine  │◀────│  LLM Evaluator  │
│                 │     │                  │     │  (GPT-4o-mini)  │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

## 📁 Project Structure

```
capstone/
├── app.py                    # Main Streamlit application
├── config.py                 # Configuration and constants
├── requirements.txt          # Python dependencies
├── setup.py                  # Setup and installation script
├── .env                      # Environment variables (API keys)
├── data/
│   └── resumes/             # Resume files (PDF/DOCX/TXT)
├── src/
│   ├── __init__.py
│   ├── resume_generator.py  # Synthetic resume generator
│   ├── resume_parser.py     # Multi-format resume parser
│   ├── feature_extractor.py # Skill and feature extraction
│   ├── llm_evaluator.py     # LLM-based evaluation
│   └── ranking_engine.py    # Candidate ranking logic
├── notebooks/
│   └── analysis.ipynb       # EDA and analysis notebook
└── outputs/
    └── submissions/         # Generated submission files
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
cd /Users/SU20463652/Desktop/capstone

# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies and generate sample resumes
python setup.py
```

### 2. Configure API Key

Edit the `.env` file and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-api-key-here
```

### 3. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## 🔧 Features

### Data Management
- Supports PDF, DOCX, and TXT resume formats
- Handles missing or inconsistent data gracefully
- Batch processing of multiple resumes

### Feature Extraction
- **Python Skills**: Detects 30+ Python-related skills
- **GenAI Skills**: Identifies 40+ GenAI/LLM-related skills
- **Experience**: Extracts years of experience
- **Education**: Parses degree, university, CGPA
- **Projects**: Counts and analyzes project descriptions

### Scoring Mechanism

The system uses a **hybrid scoring approach**:

1. **Rule-based Scoring (30%)**:
   - Keyword matching for skills
   - Experience years calculation
   - Education level assessment

2. **LLM-based Scoring (70%)**:
   - Intelligent context understanding
   - Skill relevance evaluation
   - Project complexity assessment
   - Overall candidate potential

### Evaluation Criteria

| Criteria | Weight | Description |
|----------|--------|-------------|
| Python Skills | 30% | Core Python, frameworks, libraries |
| GenAI Skills | 35% | LLMs, RAG, embeddings, agents |
| Experience | 20% | Years and relevance |
| Projects | 15% | Complexity and impact |

## 📊 Output

### Streamlit Dashboard
- Top 10 candidates with scores and rankings
- Key skills identified per candidate
- Skill distribution visualizations
- Score distribution analytics
- Shortlisting factor analysis

### Export Options
- CSV file with all rankings
- Submission file format as required
- Detailed candidate reports

## 🧪 Evaluation Metrics

The system provides:
- **Probability scores** (0-100) for each candidate
- **Ranking** based on combined scores
- **Percentile** showing relative position
- **Recommendation** (Strong Hire / Hire / Maybe / No Hire)

## 💡 Business Recommendations

1. **Integration with ATS**: Connect with existing recruitment systems
2. **Custom Skill Weights**: Allow recruiters to adjust skill importance
3. **Feedback Loop**: Incorporate recruiter feedback for model improvement
4. **Bias Auditing**: Regular checks for fair and unbiased screening

## 🔒 Privacy & Ethics

- No personal demographic information is used in scoring
- Skills and experience-based evaluation only
- Data is processed locally (except LLM API calls)
- Resume data is not stored permanently

## 📝 Technical Stack

- **Python 3.11+**
- **Streamlit** - Web interface
- **OpenAI GPT-4o-mini** - Intelligent evaluation
- **LangChain** - LLM orchestration
- **Pandas/Plotly** - Data processing & visualization
- **PyPDF2/python-docx** - Document parsing

## 👤 Author

Suhani Jain

## 📄 License

This project is for evaluation purposes only. Dataset and code should not be shared or published outside the evaluation context.
