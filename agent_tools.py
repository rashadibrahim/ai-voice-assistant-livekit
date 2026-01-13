from dotenv import load_dotenv
import datetime
import pytz
import smtplib
from email.message import EmailMessage
from livekit.agents import function_tool, RunContext
from excel_retrieval import retrieve_from_excel
from pdf_retrieval import retrieve_from_pdf
from pdf_vector_store import ingest_pdf
from excel_vector_store import ingest_excel
from websearch import web_searching
import os
from db_queries import add_note, get_note, update_note, delete_note, list_notes, ensure_initialized
load_dotenv()

# Database tools
@function_tool()
async def create_note(
    context: RunContext,
    note_text: str,
    category: str | None = None
) -> dict:
    """
    Create a new note in the database and return it as a dict.
    Args:
        note_text: The text content of the note.
        category: Optional category for the note.
    Returns:
        A dict representing the newly created note.
    """
    return add_note(note_text, category)

@function_tool()
async def read_note(
    context: RunContext,
    note_id: int
) -> dict:
    """
    Fetch a single note by id from the database and return it as a dict.
    Args:
        note_id: The ID of the note to fetch.
    Returns:
        A dict representing the note with the given ID.
    """
    note = get_note(note_id)
    return note

@function_tool()
async def modify_note(
    context: RunContext,
    note_id: int,
    new_text: str | None = None,
    new_category: str | None = None
) -> dict:
    """
    Update an existing note's text and/or category; return updated note as a dict.
    Args:
        note_id: The ID of the note to update.
        new_text: New text content for the note.
        new_category: New category for the note.
    """
    return update_note(note_id, new_text, new_category)

@function_tool()
async def remove_note(
    context: RunContext,
    note_id: int
) -> bool:
    """
    Delete a note by id from the database.
    Args:
        note_id: The ID of the note to delete.
    Returns:
        True if the note was deleted, False if not found.
    """
    return delete_note(note_id)

@function_tool()
async def list_all_notes(
    context: RunContext,
    limit: int = 100,
    offset: int = 0,
    category: str | None = None,
    order_by: str = "created_at",
    direction: str = "desc"
) -> list[dict]:
    """
    List notes from the database with optional filtering, pagination, and sorting.
    Args:
        limit: Maximum number of notes to return.
        offset: Number of notes to skip.
        category: Optional category to filter notes.
        order_by: Field to order by.
        direction: 'asc' or 'desc' for ordering direction.
    Returns:
        A list of dicts representing the notes.
    """
    return list_notes(limit=limit, offset=offset, category=category, order_by=order_by, direction=direction)


MAIL_ACCOUNT = os.getenv("MAIL_ACCOUNT")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))

@function_tool()
async def send_email(context: RunContext, to: str, subject: str, body: str) -> str:
    """
    Send an email using SMTP.
    Args:
        to: Recipient email address.
        subject: Subject of the email.
        body: Body content of the email.
    Returns:
        Text indicating success or failure.
    """

    try:
        msg = EmailMessage()
        msg["From"] = MAIL_ACCOUNT
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(MAIL_ACCOUNT, MAIL_PASSWORD)
            server.send_message(msg)

        return "Email sent successfully."
    except Exception as e:
        
        return f"Failed to send email: {e}"


@function_tool()
async def web_search(
    context: RunContext,
    query: str,
) -> list[dict]:
    """
    Perform a web search using the TavilySearch tool.
    Args:
        query: The user's search query.
    Returns:
        A list of dicts containing title, url, content and score
    """
    results = web_searching(query)
    return results


@function_tool()
async def retrieve_stock_info(
    context: RunContext,
    query: str,
    top_k: int = 3
) -> list[dict]:
    """
Retrieve Stock information for any product from ingested Excel files, and return relevant details according to the query.
Args:
    query: The user's query.
    top_k: Number of top relevant results to retrieve.
Returns:
    A list of dicts containing content, source, and row.
    """

    results = retrieve_from_excel(query, top_k=top_k)
    return results

@function_tool()
async def retrieve_company_policy_info(
    context: RunContext,
    query: str,
    top_k: int = 3
) -> list[dict]:
    """
    Retrieve Company Policy Information from ingested PDF files, and return relevant details according to the query.
    Args:
        query: The user's query.
        top_k: Number of top relevant results to retrieve.
    Returns:
        A list of dicts containing content, source, and page.
    """
    results = retrieve_from_pdf(query, top_k=top_k)
    return results

@function_tool()
async def get_current_time(
    context: RunContext,
    timezone_str: str = 'Africa/Cairo'
):
    """
Get current date and time in the specified timezone.
Args:
    timezone_str: Timezone string, e.g., 'Africa/Cairo'.
Returns:
    A dict with formatted strings.
    date: 'YYYY-MM-DD'
    time: 'HH:MM:SS ZZZ'
    full: 'YYYY-MM-DD HH:MM:SS ZZZ'
"""

    tz = pytz.timezone(timezone_str)
    now = datetime.datetime.now(tz)
    return {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S %Z"),
        "full": now.strftime("%Y-%m-%d %H:%M:%S %Z")
}



def get_tools():
    tools = [get_current_time, web_search]
    # Check and ingest PDF vector store
    pdf_path = os.getenv("PDF_PATH")
    if pdf_path and ingest_pdf(pdf_path):
        tools.append(retrieve_company_policy_info)
    # Check and ingest Excel vector store
    excel_path = os.getenv("EXCEL_PATH")
    if excel_path and ingest_excel(excel_path):
        tools.append(retrieve_stock_info)
    if MAIL_ACCOUNT and MAIL_PASSWORD:
        tools.append(send_email)
    DATABASE_URL = os.getenv("DATABASE_URL")
    if DATABASE_URL:
        ensure_initialized()
        tools.extend([create_note, read_note, modify_note, remove_note, list_all_notes])
    return tools
