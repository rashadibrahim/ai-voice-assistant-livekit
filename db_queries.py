from typing import List, Optional

from sqlalchemy import select, desc, asc

from database_setup import Note, init_db, get_session, note_to_dict


def add_note(note_text: str, category: Optional[str] = None) -> dict:
    """Create a new note and return it as a dict."""
    if not note_text or not note_text.strip():
      raise ValueError("note_text must be a non-empty string")
    with get_session() as session:
      note = Note(note_text=note_text.strip(), category=(category or None))
      session.add(note)
      session.commit()
      session.refresh(note)
      return note_to_dict(note)


def get_note(note_id: int) -> Optional[dict]:
    """Fetch a single note by id as a dict; returns None if not found."""
    with get_session() as session:
      obj = session.get(Note, note_id)
      return note_to_dict(obj) if obj else None


def update_note(note_id: int, *, note_text: Optional[str] = None, category: Optional[str] = None) -> Optional[dict]:
    """Update note fields and return updated note; returns None if not found."""
    with get_session() as session:
        note = session.get(Note, note_id)
        if not note:
            return None
        if note_text is not None:
            cleaned = note_text.strip()
            if not cleaned:
                raise ValueError("note_text cannot be empty when provided")
            note.note_text = cleaned
        if category is not None:
            note.category = category or None
        session.commit()
        session.refresh(note)
        return note_to_dict(note)


def delete_note(note_id: int) -> bool:
    """Delete a note by id. Returns True if deleted, False if not found."""
    with get_session() as session:
        note = session.get(Note, note_id)
        if not note:
            return False
        session.delete(note)
        session.commit()
        return True


def list_notes(
    limit: int = 100,
    offset: int = 0,
    category: Optional[str] = None,
    order_by: str = "created_at",
    direction: str = "desc",
) -> List[dict]:
    """List notes with optional pagination and filtering.

    order_by: one of {"created_at", "id"}
    direction: "asc" or "desc"
    """
    order_field = Note.created_at if order_by == "created_at" else Note.id
    order_clause = desc(order_field) if direction.lower() == "desc" else asc(order_field)
    with get_session() as session:
        stmt = select(Note).order_by(order_clause)
        if category:
            stmt = stmt.filter(Note.category == category)
        stmt = stmt.offset(offset).limit(limit)
        rows = session.execute(stmt).scalars().all()
        return [note_to_dict(n) for n in rows]



def ensure_initialized() -> None:
    """Ensure tables exist."""
    init_db()

