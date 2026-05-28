import logging
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.deps import get_document_pipeline
from app.api.schemas.document import (
    DocumentInfo,
    DocumentListResponse,
    DocumentUploadResponse,
)
from app.core.document.pipeline import DocumentPipeline
from app.exceptions import UnsupportedFileTypeError
from app.utils.file_utils import get_file_extension, validate_file_size

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    summary="上传文档",
    description="上传 PDF、Word (.docx/.doc)、TXT 或 Markdown 文件，自动解析并存入知识库。最大支持 50MB。",
)
async def upload_document(
    file: UploadFile = File(..., description="要上传的文档文件"),
    pipeline: DocumentPipeline = Depends(get_document_pipeline),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")

    ext = get_file_extension(file.filename)
    if ext not in (".pdf", ".docx", ".doc", ".txt", ".md"):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {ext}。支持的格式: PDF, DOCX, DOC, TXT, MD",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="文件内容为空")

    if not validate_file_size(len(content)):
        raise HTTPException(status_code=413, detail="文件大小超过 50MB 限制")

    suffix = ext
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        result = await pipeline.ingest(tmp_path)
    except UnsupportedFileTypeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("文档摄入失败: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"文档处理失败: {e}")
    finally:
        tmp_path.unlink(missing_ok=True)

    return DocumentUploadResponse(
        document_id=result["document_id"],
        filename=result["filename"],
        chunk_count=result["chunk_count"],
    )


@router.get(
    "",
    response_model=DocumentListResponse,
    summary="文档列表",
    description="列出所有已摄入知识库的文档及其分块数量。",
)
async def list_documents(
    pipeline: DocumentPipeline = Depends(get_document_pipeline),
):
    docs = await pipeline.vector_store.list_documents()
    doc_infos = [
        DocumentInfo(
            document_id=d["document_id"],
            filename=d.get("filename", "unknown"),
            chunk_count=d.get("chunk_count", 0),
            status=d.get("status", "ready"),
        )
        for d in docs
    ]
    return DocumentListResponse(documents=doc_infos, total=len(doc_infos))


@router.delete(
    "/{document_id}",
    summary="删除文档",
    description="删除指定文档及其所有向量分块。",
)
async def delete_document(
    document_id: str,
    pipeline: DocumentPipeline = Depends(get_document_pipeline),
):
    try:
        deleted = await pipeline.delete(document_id)
    except Exception as e:
        logger.error("文档删除失败: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"删除失败: {e}")

    if deleted == 0:
        raise HTTPException(status_code=404, detail="文档不存在或已被删除")

    return {"document_id": document_id, "deleted_chunks": deleted, "status": "deleted"}


@router.post(
    "/{document_id}/reprocess",
    response_model=DocumentUploadResponse,
    summary="重新处理文档",
    description="删除旧的分块数据并重新解析、分块、向量化指定文档。",
)
async def reprocess_document(
    document_id: str,
    pipeline: DocumentPipeline = Depends(get_document_pipeline),
):
    doc_files = list(pipeline.docs_dir.glob(f"{document_id}_*"))
    if not doc_files:
        raise HTTPException(status_code=404, detail="文档不存在")

    file_path = doc_files[0]
    await pipeline.delete(document_id)
    result = await pipeline.ingest(file_path)
    return DocumentUploadResponse(
        document_id=result["document_id"],
        filename=result["filename"],
        chunk_count=result["chunk_count"],
    )
