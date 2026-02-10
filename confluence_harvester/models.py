from typing import Optional, List
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# --- Pydantic Models (LLM Output) ---

class PageAnalysis(BaseModel):
    """Structured output from LLM analysis of a Confluence page."""
    title: str = Field(description="The title of the page.")
    summary: str = Field(description="A concise summary of the page content.")
    topic: str = Field(description="The main topic or category of the page.")
    relevance_score: int = Field(description="Relevance score (1-10) based on technical content density.", ge=1, le=10)

# --- SQLAlchemy Models (Persistence) ---

Base = declarative_base()

class Page(Base):
    __tablename__ = 'pages'

    id = Column(Integer, primary_key=True)
    url = Column(String, unique=True, nullable=False)
    title = Column(String)
    content_raw = Column(Text) # Optional: Store raw content if needed
    summary = Column(Text)
    topic = Column(String)
    relevance_score = Column(Integer)
    parent_url = Column(String, nullable=True) # For tracking navigation path

    def to_dict(self):
        return {
            "url": self.url,
            "title": self.title,
            "summary": self.summary,
            "relevance_score": self.relevance_score,
            "parent_url": self.parent_url
        }

# --- Database Setup Helper ---

def init_db(db_path: str = "confluence_knowledge.db"):
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()
