"""
Synthetic Resume Generator
Generates 100 realistic resumes with varying skill levels for Python and GenAI roles.
"""

import os
import random
from faker import Faker
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

fake = Faker()
Faker.seed(42)
random.seed(42)

PYTHON_SKILLS_POOL = {
    "beginner": ["Python", "Pandas", "NumPy", "Matplotlib"],
    "intermediate": ["Python", "Pandas", "NumPy", "Scikit-learn", "Flask", "FastAPI", 
                     "SQLAlchemy", "Pytest", "REST APIs", "Git"],
    "advanced": ["Python", "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch",
                 "FastAPI", "Django", "AsyncIO", "Multiprocessing", "Docker", "Kubernetes",
                 "CI/CD", "AWS", "Design Patterns", "System Design", "Microservices"]
}

GENAI_SKILLS_POOL = {
    "none": [],
    "beginner": ["ChatGPT", "Prompt Engineering", "OpenAI API"],
    "intermediate": ["LangChain", "OpenAI API", "Prompt Engineering", "RAG", 
                     "Vector Databases", "Embeddings", "Hugging Face", "Transformers"],
    "advanced": ["LangChain", "LlamaIndex", "OpenAI API", "Azure OpenAI", "RAG Architecture",
                 "ChromaDB", "Pinecone", "Fine-tuning LLMs", "Prompt Engineering", 
                 "Multi-Agent Systems", "CrewAI", "AutoGPT", "LLM Evaluation",
                 "Guardrails", "Model Deployment", "MLOps", "BERT", "GPT Architecture"]
}

OTHER_SKILLS = ["SQL", "MongoDB", "PostgreSQL", "Redis", "Elasticsearch", "Kafka",
                "RabbitMQ", "GraphQL", "gRPC", "Linux", "Shell Scripting", "Terraform",
                "Ansible", "Jenkins", "GitHub Actions", "Agile", "Scrum", "JIRA"]

UNIVERSITIES = [
    "Indian Institute of Technology Delhi", "Indian Institute of Technology Bombay",
    "Indian Institute of Technology Madras", "Indian Institute of Technology Kanpur",
    "BITS Pilani", "NIT Trichy", "NIT Warangal", "VIT Vellore", "SRM University",
    "Delhi University", "Anna University", "Pune University", "Mumbai University",
    "PES University", "RV College of Engineering", "BMS College of Engineering"
]

DEGREES = ["B.Tech in Computer Science", "B.E. in Information Technology", 
           "M.Tech in Computer Science", "B.Tech in Electronics", "MCA",
           "B.Sc in Computer Science", "M.Sc in Data Science"]

COMPANIES = [
    "Google", "Microsoft", "Amazon", "Meta", "Apple", "Netflix", "Uber", "Airbnb",
    "Flipkart", "Swiggy", "Zomato", "Paytm", "PhonePe", "Razorpay", "Zerodha",
    "TCS", "Infosys", "Wipro", "HCL", "Tech Mahindra", "Cognizant", "Accenture",
    "IBM", "Oracle", "SAP", "Salesforce", "Adobe", "VMware", "Cisco", "Intel",
    "Startup XYZ", "AI Solutions Inc", "DataTech Corp", "CloudNine Systems"
]

JOB_TITLES = {
    "junior": ["Junior Software Developer", "Software Engineer I", "Associate Developer",
               "Graduate Engineer Trainee", "Python Developer"],
    "mid": ["Software Engineer", "Python Developer", "Backend Developer", 
            "Full Stack Developer", "Data Engineer", "ML Engineer"],
    "senior": ["Senior Software Engineer", "Lead Developer", "Principal Engineer",
               "AI/ML Engineer", "GenAI Engineer", "Technical Lead", "Staff Engineer"]
}

PYTHON_PROJECTS = [
    "Built a REST API using FastAPI for e-commerce platform handling 10K+ requests/day",
    "Developed automated data pipeline using Python and Apache Airflow",
    "Created web scraping system using BeautifulSoup and Selenium",
    "Implemented machine learning models for customer churn prediction",
    "Built microservices architecture using Python and Docker",
    "Developed real-time data processing system using Python and Kafka",
    "Created automated testing framework using Pytest with 90% code coverage",
    "Built CLI tools for DevOps automation using Click and Typer"
]

GENAI_PROJECTS = [
    "Developed RAG-based chatbot using LangChain and OpenAI for customer support",
    "Built document QA system using LlamaIndex and ChromaDB vector database",
    "Implemented multi-agent system using CrewAI for automated research tasks",
    "Created prompt engineering framework for consistent LLM outputs",
    "Developed fine-tuning pipeline for domain-specific LLM adaptation",
    "Built semantic search engine using sentence transformers and FAISS",
    "Implemented LLM-powered code review assistant using GPT-4",
    "Created AI-powered resume screening system using embeddings and LLMs",
    "Developed conversational AI agent with memory using LangChain",
    "Built automated documentation generator using GPT-4 and LangChain"
]

CERTIFICATIONS = [
    "AWS Certified Solutions Architect", "Google Cloud Professional Data Engineer",
    "Microsoft Azure AI Engineer", "Deep Learning Specialization - Coursera",
    "Machine Learning by Stanford - Coursera", "TensorFlow Developer Certificate",
    "LangChain for LLM Application Development", "Prompt Engineering for Developers"
]


def generate_candidate_profile():
    """Generate a random candidate profile with skill levels."""
    python_level = random.choices(
        ["beginner", "intermediate", "advanced"],
        weights=[0.2, 0.5, 0.3]
    )[0]
    
    genai_level = random.choices(
        ["none", "beginner", "intermediate", "advanced"],
        weights=[0.25, 0.25, 0.30, 0.20]
    )[0]
    
    if python_level == "beginner":
        exp_years = random.randint(0, 2)
    elif python_level == "intermediate":
        exp_years = random.randint(2, 5)
    else:
        exp_years = random.randint(4, 12)
    
    return {
        "python_level": python_level,
        "genai_level": genai_level,
        "experience_years": exp_years
    }


def generate_resume_content(candidate_id: int) -> dict:
    """Generate structured resume content for a candidate."""
    profile = generate_candidate_profile()
    
    name = fake.name()
    email = fake.email()
    phone = fake.phone_number()
    location = fake.city() + ", India"
    linkedin = f"linkedin.com/in/{name.lower().replace(' ', '-')}"
    
    degree = random.choice(DEGREES)
    university = random.choice(UNIVERSITIES)
    grad_year = 2024 - profile["experience_years"] - random.randint(0, 2)
    cgpa = round(random.uniform(6.5, 9.5), 2)
    
    python_skills = PYTHON_SKILLS_POOL[profile["python_level"]]
    genai_skills = GENAI_SKILLS_POOL[profile["genai_level"]]
    other_skills = random.sample(OTHER_SKILLS, k=random.randint(3, 6))
    all_skills = python_skills + genai_skills + other_skills
    
    num_jobs = min(profile["experience_years"] // 2 + 1, 4)
    experiences = []
    remaining_years = profile["experience_years"]
    
    for i in range(num_jobs):
        if remaining_years <= 0:
            break
            
        if profile["experience_years"] >= 5:
            title_level = random.choice(["mid", "senior"])
        elif profile["experience_years"] >= 2:
            title_level = random.choice(["junior", "mid"])
        else:
            title_level = "junior"
        
        job_duration = min(random.randint(1, 3), remaining_years)
        remaining_years -= job_duration
        
        company = random.choice(COMPANIES)
        title = random.choice(JOB_TITLES[title_level])
        
        responsibilities = []
        if "Python" in python_skills:
            responsibilities.append(random.choice([
                "Developed and maintained Python-based backend services",
                "Built RESTful APIs using Python frameworks",
                "Implemented data processing pipelines using Python",
                "Wrote clean, maintainable Python code following best practices"
            ]))
        
        if genai_skills:
            responsibilities.append(random.choice([
                "Integrated LLM capabilities into existing applications",
                "Developed AI-powered features using OpenAI APIs",
                "Built RAG systems for document processing",
                "Implemented prompt engineering strategies for optimal LLM outputs"
            ]))
        
        responsibilities.append(random.choice([
            "Collaborated with cross-functional teams in Agile environment",
            "Participated in code reviews and mentored junior developers",
            "Improved system performance by 30% through optimization",
            "Deployed applications on cloud infrastructure (AWS/GCP/Azure)"
        ]))
        
        experiences.append({
            "title": title,
            "company": company,
            "duration": f"{job_duration} year(s)",
            "responsibilities": responsibilities
        })
    
    projects = []
    num_projects = random.randint(2, 4)
    
    if profile["python_level"] in ["intermediate", "advanced"]:
        projects.extend(random.sample(PYTHON_PROJECTS, k=min(2, num_projects)))
    
    if profile["genai_level"] in ["intermediate", "advanced"]:
        projects.extend(random.sample(GENAI_PROJECTS, k=min(2, num_projects - len(projects))))
    
    if not projects:
        projects.append("Developed personal portfolio website using Python and Flask")
    
    certs = []
    if profile["genai_level"] == "advanced":
        certs = random.sample(CERTIFICATIONS, k=random.randint(1, 3))
    elif profile["python_level"] == "advanced":
        certs = random.sample(CERTIFICATIONS[:6], k=random.randint(0, 2))
    
    summary_parts = [f"Software professional with {profile['experience_years']} years of experience"]
    if profile["python_level"] == "advanced":
        summary_parts.append("Strong expertise in Python development and software architecture")
    elif profile["python_level"] == "intermediate":
        summary_parts.append("Proficient in Python development and backend technologies")
    else:
        summary_parts.append("Familiar with Python programming fundamentals")
    
    if profile["genai_level"] == "advanced":
        summary_parts.append("Extensive experience in Generative AI, LLMs, and RAG architectures")
    elif profile["genai_level"] == "intermediate":
        summary_parts.append("Working knowledge of Generative AI and LLM applications")
    elif profile["genai_level"] == "beginner":
        summary_parts.append("Basic understanding of AI/ML concepts")
    
    summary = ". ".join(summary_parts) + "."
    
    return {
        "candidate_id": f"CAND_{candidate_id:03d}",
        "name": name,
        "email": email,
        "phone": phone,
        "location": location,
        "linkedin": linkedin,
        "summary": summary,
        "education": {
            "degree": degree,
            "university": university,
            "year": grad_year,
            "cgpa": cgpa
        },
        "experience_years": profile["experience_years"],
        "experiences": experiences,
        "skills": all_skills,
        "projects": projects,
        "certifications": certs,
        "profile": profile
    }


def create_docx_resume(resume_data: dict, output_path: str):
    """Create a DOCX resume file from structured data."""
    doc = Document()
    
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    
    name_para = doc.add_paragraph()
    name_run = name_para.add_run(resume_data["name"])
    name_run.bold = True
    name_run.font.size = Pt(18)
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    contact_para = doc.add_paragraph()
    contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_para.add_run(f"{resume_data['email']} | {resume_data['phone']} | {resume_data['location']}")
    contact_para.add_run(f"\n{resume_data['linkedin']}")
    
    doc.add_paragraph()
    
    summary_heading = doc.add_paragraph()
    summary_run = summary_heading.add_run("PROFESSIONAL SUMMARY")
    summary_run.bold = True
    summary_run.font.size = Pt(12)
    doc.add_paragraph(resume_data["summary"])
    
    skills_heading = doc.add_paragraph()
    skills_run = skills_heading.add_run("TECHNICAL SKILLS")
    skills_run.bold = True
    skills_run.font.size = Pt(12)
    doc.add_paragraph(", ".join(resume_data["skills"]))
    
    if resume_data["experiences"]:
        exp_heading = doc.add_paragraph()
        exp_run = exp_heading.add_run("WORK EXPERIENCE")
        exp_run.bold = True
        exp_run.font.size = Pt(12)
        
        for exp in resume_data["experiences"]:
            job_para = doc.add_paragraph()
            job_title = job_para.add_run(f"{exp['title']} - {exp['company']}")
            job_title.bold = True
            job_para.add_run(f" ({exp['duration']})")
            
            for resp in exp["responsibilities"]:
                doc.add_paragraph(f"• {resp}")
    
    if resume_data["projects"]:
        proj_heading = doc.add_paragraph()
        proj_run = proj_heading.add_run("PROJECTS")
        proj_run.bold = True
        proj_run.font.size = Pt(12)
        
        for proj in resume_data["projects"]:
            doc.add_paragraph(f"• {proj}")
    
    edu_heading = doc.add_paragraph()
    edu_run = edu_heading.add_run("EDUCATION")
    edu_run.bold = True
    edu_run.font.size = Pt(12)
    
    edu = resume_data["education"]
    edu_para = doc.add_paragraph()
    edu_para.add_run(f"{edu['degree']}\n").bold = True
    edu_para.add_run(f"{edu['university']} | Graduated: {edu['year']} | CGPA: {edu['cgpa']}")
    
    if resume_data["certifications"]:
        cert_heading = doc.add_paragraph()
        cert_run = cert_heading.add_run("CERTIFICATIONS")
        cert_run.bold = True
        cert_run.font.size = Pt(12)
        
        for cert in resume_data["certifications"]:
            doc.add_paragraph(f"• {cert}")
    
    doc.save(output_path)


def create_txt_resume(resume_data: dict, output_path: str):
    """Create a TXT resume file from structured data."""
    lines = []
    
    lines.append("=" * 60)
    lines.append(resume_data["name"].upper().center(60))
    lines.append("=" * 60)
    lines.append(f"Email: {resume_data['email']}")
    lines.append(f"Phone: {resume_data['phone']}")
    lines.append(f"Location: {resume_data['location']}")
    lines.append(f"LinkedIn: {resume_data['linkedin']}")
    lines.append("")
    
    lines.append("-" * 60)
    lines.append("PROFESSIONAL SUMMARY")
    lines.append("-" * 60)
    lines.append(resume_data["summary"])
    lines.append("")
    
    lines.append("-" * 60)
    lines.append("TECHNICAL SKILLS")
    lines.append("-" * 60)
    lines.append(", ".join(resume_data["skills"]))
    lines.append("")
    
    if resume_data["experiences"]:
        lines.append("-" * 60)
        lines.append("WORK EXPERIENCE")
        lines.append("-" * 60)
        for exp in resume_data["experiences"]:
            lines.append(f"\n{exp['title']} - {exp['company']} ({exp['duration']})")
            for resp in exp["responsibilities"]:
                lines.append(f"  * {resp}")
        lines.append("")
    
    if resume_data["projects"]:
        lines.append("-" * 60)
        lines.append("PROJECTS")
        lines.append("-" * 60)
        for proj in resume_data["projects"]:
            lines.append(f"  * {proj}")
        lines.append("")
    
    lines.append("-" * 60)
    lines.append("EDUCATION")
    lines.append("-" * 60)
    edu = resume_data["education"]
    lines.append(f"{edu['degree']}")
    lines.append(f"{edu['university']} | Graduated: {edu['year']} | CGPA: {edu['cgpa']}")
    lines.append("")
    
    if resume_data["certifications"]:
        lines.append("-" * 60)
        lines.append("CERTIFICATIONS")
        lines.append("-" * 60)
        for cert in resume_data["certifications"]:
            lines.append(f"  * {cert}")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))


def generate_all_resumes(output_dir: str, count: int = 100):
    """Generate all resumes and save metadata."""
    os.makedirs(output_dir, exist_ok=True)
    
    all_metadata = []
    
    for i in range(1, count + 1):
        resume_data = generate_resume_content(i)
        
        if i % 3 == 0:
            filename = f"{resume_data['candidate_id']}.txt"
            filepath = os.path.join(output_dir, filename)
            create_txt_resume(resume_data, filepath)
            file_format = "txt"
        else:
            filename = f"{resume_data['candidate_id']}.docx"
            filepath = os.path.join(output_dir, filename)
            create_docx_resume(resume_data, filepath)
            file_format = "docx"
        
        metadata = {
            "candidate_id": resume_data["candidate_id"],
            "name": resume_data["name"],
            "filename": filename,
            "format": file_format,
            "python_level": resume_data["profile"]["python_level"],
            "genai_level": resume_data["profile"]["genai_level"],
            "experience_years": resume_data["experience_years"]
        }
        all_metadata.append(metadata)
        
        print(f"Generated resume {i}/{count}: {filename}")
    
    import json
    metadata_path = os.path.join(output_dir, "metadata.json")
    with open(metadata_path, 'w') as f:
        json.dump(all_metadata, f, indent=2)
    
    print(f"\nGenerated {count} resumes in {output_dir}")
    print(f"Metadata saved to {metadata_path}")
    
    return all_metadata


if __name__ == "__main__":
    output_directory = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "resumes")
    generate_all_resumes(output_directory, count=100)
