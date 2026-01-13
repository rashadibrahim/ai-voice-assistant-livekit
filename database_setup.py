import datetime
from pathlib import Path
from typing import Optional

from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from dotenv import load_dotenv
load_dotenv()
import os

Database_URL = os.getenv("DATABASE_URL") 

# Create SQLAlchemy engine and session factory
engine = create_engine(
	Database_URL,
	echo=False,
	future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

Base = declarative_base()


class Note(Base):
	__tablename__ = "notes"

	id = Column(Integer, primary_key=True)
	note_text = Column(String, nullable=False)
	category = Column(String, index=True)
	created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)

	def __repr__(self) -> str:  # pragma: no cover
		return f"<Note id={self.id} category={self.category!r} created_at={self.created_at} text={self.note_text[:30]!r}>"


def init_db() -> None:
	"""Create database tables if they don't exist."""
	Base.metadata.create_all(bind=engine)


def get_session() -> Session:
	"""Return a new SQLAlchemy Session. Use as a context manager when possible.

	Example:
		with get_session() as session:
			...
	"""
	return SessionLocal()


def note_to_dict(note: Note) -> dict:
	"""Serialize a Note ORM object to a plain dict suitable for agents."""
	return {
		"id": note.id,
		"note_text": note.note_text,
		"category": note.category,
		"created_at": note.created_at.isoformat() if note.created_at else None,
	}


if __name__ == "__main__":
	init_db()
	print("Database initialized.")

