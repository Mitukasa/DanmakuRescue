"""
知识库管理 API - 文档上传/列表/删除
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.schemas import APIResponse, KnowledgeDoc
from app.services.knowledge_service import knowledge_service
from app.services.rag_service import rag_service

logger = logging.getLogger("danmaku_rescue.routers.knowledge")

router = APIRouter(prefix="/api/knowledge", tags=["知识库"])


@router.get("", response_model=APIResponse)
async def list_documents():
    """获取知识库文档列表"""
    docs = knowledge_service.list_docs()
    return APIResponse(
        success=True,
        data=[doc.model_dump() for doc in docs],
    )


@router.post("/upload", response_model=APIResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    上传文档到知识库。

    支持格式：TXT, PDF, DOCX
    上传后自动解析、分段、向量化。
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="未指定文件名")

    # 验证文件类型
    allowed_extensions = {".txt", ".pdf", ".docx", ".md"}
    ext = file.filename[file.filename.rfind("."):].lower() if "." in file.filename else ""
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {ext}，支持: {', '.join(allowed_extensions)}",
        )

    # 验证文件大小（限制 50MB）
    content = await file.read()
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="文件大小超过 50MB 限制")

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="文件内容为空")

    try:
        doc = await knowledge_service.upload_and_process(
            filename=file.filename,
            content=content,
        )
        return APIResponse(
            success=True,
            data=doc.model_dump(),
            message=f"文档 '{file.filename}' 已上传，分为 {doc.chunk_count} 个片段",
        )
    except Exception as e:
        logger.error(f"文档上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"文档处理失败: {e}")


@router.delete("/{doc_id}", response_model=APIResponse)
async def delete_document(doc_id: str):
    """删除指定文档"""
    doc = knowledge_service.get_doc(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail=f"文档不存在: {doc_id}")

    success = knowledge_service.delete_doc(doc_id)
    if success:
        return APIResponse(success=True, message=f"文档 '{doc.filename}' 已删除")
    else:
        raise HTTPException(status_code=500, detail="删除失败")


@router.get("/stats", response_model=APIResponse)
async def get_knowledge_stats():
    """获取知识库统计信息"""
    docs = knowledge_service.list_docs()
    rag_stats = rag_service.get_stats()

    return APIResponse(
        success=True,
        data={
            "document_count": len(docs),
            "rag": rag_stats,
        },
    )
