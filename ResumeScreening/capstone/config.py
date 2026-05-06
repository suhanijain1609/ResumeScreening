import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI Configuration (standard)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

# Determine which provider to use
USE_AZURE = bool(AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_DEPLOYMENT)

PYTHON_SKILLS = [
    "python", "pandas", "numpy", "matplotlib", "seaborn", "scikit-learn",
    "flask", "fastapi", "django", "pytest", "unittest", "asyncio",
    "multiprocessing", "threading", "decorators", "generators", "comprehensions",
    "oop", "object-oriented", "data structures", "algorithms", "pip", "virtualenv",
    "poetry", "type hints", "pydantic", "sqlalchemy", "requests", "beautifulsoup",
    "selenium", "opencv", "pillow", "logging", "debugging", "profiling"
]

GENAI_SKILLS = [
    "generative ai", "genai", "llm", "large language model", "gpt", "openai",
    "langchain", "llamaindex", "huggingface", "transformers", "bert", "attention",
    "prompt engineering", "fine-tuning", "rag", "retrieval augmented generation",
    "vector database", "embeddings", "chromadb", "pinecone", "weaviate", "faiss",
    "chatgpt", "claude", "anthropic", "azure openai", "ollama", "llama", "mistral",
    "stable diffusion", "dall-e", "midjourney", "diffusion models", "agents",
    "autogpt", "crewai", "semantic search", "nlp", "natural language processing",
    "tokenization", "text generation", "summarization", "question answering",
    "chain of thought", "few-shot learning", "zero-shot", "model deployment",
    "mlops", "model evaluation", "hallucination", "guardrails"
]

SCORING_WEIGHTS = {
    "python_skills": 0.30,
    "genai_skills": 0.35,
    "experience_years": 0.15,
    "education": 0.10,
    "projects": 0.10
}

TOP_CANDIDATES_COUNT = 10
