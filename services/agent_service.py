import json
import logging

from google import genai
from google.genai import types
from sqlalchemy.orm import Session

from models import Document
from settings import GEMINI_API_KEY, GEMINI_MODEL


MAX_STEPS = 5

logger = logging.getLogger(__name__)


def list_documents(db: Session) -> list[dict]:
    documents = db.query(Document).all()

    return [
        {
            "id": document.id,
            "title": document.title,
            "priority": document.priority,
        }
        for document in documents
    ]


def get_document(db: Session, document_id: int) -> dict:
    if not isinstance(document_id, int) or document_id <= 0:
        raise ValueError("document_id must be a positive integer")

    document = db.get(Document, document_id)

    if document is None:
        return {"error": "Document not found"}

    return {
        "id": document.id,
        "title": document.title,
        "content": document.content,
        "priority": document.priority,
        "description": document.description,
        "ai_summary": document.ai_summary,
    }


def search_documents(db: Session, query: str) -> list[dict]:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")

    search_text = query.strip().lower()
    documents = db.query(Document).all()

    return [
        {
            "id": document.id,
            "title": document.title,
            "priority": document.priority,
        }
        for document in documents
        if search_text in document.title.lower()
        or search_text in str(document.id)
    ]


TOOLS = [
    types.FunctionDeclaration(
        name="list_documents",
        description="List stored documents with id, title, and priority.",
        parameters={
            "type": "object",
            "properties": {},
        },
    ),
    types.FunctionDeclaration(
        name="get_document",
        description="Get one stored document by its positive integer id.",
        parameters={
            "type": "object",
            "properties": {
                "document_id": {
                    "type": "integer",
                    "description": "Positive document id.",
                }
            },
            "required": ["document_id"],
        },
    ),
    types.FunctionDeclaration(
        name="search_documents",
        description="Search stored documents by id or title.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search text.",
                }
            },
            "required": ["query"],
        },
    ),
]


def ask_agent(db: Session, message: str) -> str:
    if not GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=GEMINI_API_KEY)

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=(
                        "You are a read-only document assistant. "
                        "Use only the provided local document tools to answer "
                        "questions about stored documents. "
                        "Never invent document facts. "
                        "You cannot create, update, or delete documents. "
                        f"User question: {message}"
                    )
                )
            ],
        )
    ]

    config = types.GenerateContentConfig(
        tools=[types.Tool(function_declarations=TOOLS)]
    )

    for _ in range(MAX_STEPS):
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=config,
        )

        candidate = response.candidates[0]
        parts = candidate.content.parts

        function_call = None

        for part in parts:
            if part.function_call:
                function_call = part.function_call
                break

        if function_call is None:
            return response.text or "No answer was generated."

        tool_name = function_call.name
        arguments = dict(function_call.args or {})

        allowed_tools = {
            "list_documents",
            "get_document",
            "search_documents",
        }

        if tool_name not in allowed_tools:
            logger.warning("Tool %s failed: not allowed", tool_name)
            raise RuntimeError("Requested tool is not allowed")

        try:
            if tool_name == "list_documents":
                if arguments:
                    raise ValueError("list_documents accepts no arguments")

                result = list_documents(db)

            elif tool_name == "get_document":
                document_id = arguments.get("document_id")

                if (
                    isinstance(document_id, bool)
                    or not isinstance(document_id, int)
                    or document_id <= 0
                ):
                    raise ValueError("Invalid document_id")

                result = get_document(db, document_id)

            else:
                query = arguments.get("query")

                if not isinstance(query, str) or not query.strip():
                    raise ValueError("Invalid query")

                result = search_documents(db, query)

            logger.info("Tool %s succeeded", tool_name)

        except Exception:
            logger.exception("Tool %s failed", tool_name)
            result = {"error": "Tool execution failed"}

        contents.append(candidate.content)

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_function_response(
                        name=tool_name,
                        response={"result": result},
                    )
                ],
            )
        )

    raise RuntimeError("Maximum agent steps exceeded")