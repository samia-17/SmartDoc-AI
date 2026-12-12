from fastapi import APIRouter, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from database import engine
from models import Document
from schemas import DocumentCreate, DocumentResponse, DocumentUpdate


router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("", response_model=list[DocumentResponse])
def list_documents():
    with Session(engine) as db:
        return db.query(Document).all()


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(document: DocumentCreate):
    with Session(engine) as db:
        new_document = Document(
            title=document.title,
            content=document.content,
            priority=document.priority,
            description=document.description,
        )

        db.add(new_document)
        db.commit()
        db.refresh(new_document)

        return new_document


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int):
    with Session(engine) as db:
        document = db.get(Document, document_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        return document


@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(document_id: int, document_data: DocumentUpdate):
    with Session(engine) as db:
        document = db.get(Document, document_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        document.title = document_data.title
        document.content = document_data.content
        document.priority = document_data.priority
        document.description = document_data.description

        db.commit()
        db.refresh(document)

        return document


@router.delete("/{document_id}", response_model=DocumentResponse)
def delete_document(document_id: int):
    with Session(engine) as db:
        document = db.get(Document, document_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        db.delete(document)
        db.commit()

        return document


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(file: UploadFile = File(...)):
    if file.content_type != "text/plain":
        raise HTTPException(
            status_code=400,
            detail="Only text/plain files are supported",
        )

    content = await file.read()

    try:
        text_content = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="File must be valid UTF-8 text",
        )

    if not text_content.strip():
        raise HTTPException(
            status_code=400,
            detail="File cannot be empty",
        )

    with Session(engine) as db:
        new_document = Document(
            title=file.filename or "Uploaded document",
            content=text_content,
            priority=1,
        )

        db.add(new_document)
        db.commit()
        db.refresh(new_document)

        return new_document