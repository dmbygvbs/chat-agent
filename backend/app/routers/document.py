import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.models.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentOut
from app.services.rag.document_loader import load_and_split, get_file_type
from app.services.rag.chroma_store import add_documents, delete_document

router = APIRouter()


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    file_type = get_file_type(file.filename or "")
    if not file_type:
        return {"error": f"不支持的文件类型，支持: pdf, txt, md, docx"}

    contents = await file.read()
    file_size_mb = len(contents) / (1024 * 1024)
    if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
        return {"error": f"文件超过 {settings.MAX_UPLOAD_SIZE_MB}MB 限制"}

    doc_id = str(uuid.uuid4())
    stored_name = f"{doc_id}.{file_type}"
    file_path = os.path.join(settings.UPLOAD_DIR, stored_name)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(contents)

    doc = Document(
        id=doc_id,
        filename=stored_name,
        original_name=file.filename or "unknown",
        file_type=file_type,
        file_size=len(contents),
        status="processing",
    )
    db.add(doc)
    await db.commit()

    try:
        chunks = load_and_split(file_path, file_type)
        for chunk in chunks:
            chunk.metadata["document_id"] = doc_id
        chunk_count = add_documents(chunks, doc_id)
        doc.chunk_count = chunk_count
        doc.status = "ready"
    except Exception as e:
        doc.status = "error"
    await db.commit()
    await db.refresh(doc)

    return DocumentOut(
        id=doc.id, filename=doc.filename, original_name=doc.original_name,
        file_type=doc.file_type, file_size=doc.file_size,
        chunk_count=doc.chunk_count, status=doc.status,
        created_at=doc.created_at,
    )


@router.get("/documents", response_model=list[DocumentOut])
async def list_documents(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(Document).order_by(Document.created_at.desc()))
    docs = result.scalars().all()
    return [
        DocumentOut(
            id=d.id, filename=d.filename, original_name=d.original_name,
            file_type=d.file_type, file_size=d.file_size,
            chunk_count=d.chunk_count, status=d.status,
            created_at=d.created_at,
        )
        for d in docs
    ]


@router.delete("/documents/{doc_id}")
async def delete_doc(doc_id: str, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        return {"error": "文档不存在"}

    file_path = os.path.join(settings.UPLOAD_DIR, doc.filename)
    if os.path.exists(file_path):
        os.remove(file_path)

    delete_document(doc_id)
    await db.delete(doc)
    await db.commit()
    return {"success": True}
