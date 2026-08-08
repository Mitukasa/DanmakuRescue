"""
知识库管理服务 - 智能分块 + 层级存储

特性：
- 短文档用语义分块（Semantic Chunking）
- 长文档用层级分块（Hierarchical Chunking）
- 流式处理大文件
- 进度反馈
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Optional

from app.config import get_rag_config
from app.models.schemas import KnowledgeDoc
from app.services.chunker import ChunkStrategy
from app.services.rag_service import rag_service

logger = logging.getLogger("danmaku_rescue.knowledge_service")

# 知识库元数据文件
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_DOCS_META_FILE = _DATA_DIR / "docs_meta.json"
_UPLOADS_DIR = _DATA_DIR / "uploads"


class KnowledgeService:
    """
    知识库管理服务

    功能：
    - 文档上传（TXT / PDF / MD）
    - 智能分块（语义/层级）
    - 进度反馈
    - 元数据管理
    """

    def __init__(self):
        self._docs: dict[str, KnowledgeDoc] = {}
        self._load_meta()

    def _load_meta(self) -> None:
        """加载文档元数据"""
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
        _UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

        if _DOCS_META_FILE.exists():
            try:
                with open(_DOCS_META_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self._docs = {
                    k: KnowledgeDoc(**v) for k, v in data.items()
                }
                logger.info(f"已加载 {len(self._docs)} 个文档元数据")
            except Exception as e:
                logger.error(f"加载文档元数据失败: {e}")
                self._docs = {}
        else:
            self._docs = {}

    def _save_meta(self) -> None:
        """保存文档元数据到文件"""
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
        data = {k: v.model_dump() for k, v in self._docs.items()}
        with open(_DOCS_META_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def list_docs(self) -> list[KnowledgeDoc]:
        """获取所有文档列表"""
        return list(self._docs.values())

    def get_doc(self, doc_id: str) -> Optional[KnowledgeDoc]:
        """获取单个文档信息"""
        return self._docs.get(doc_id)

    def get_stats(self) -> dict[str, Any]:
        """获取知识库统计"""
        return {
            "doc_count": len(self._docs),
            **rag_service.get_stats(),
        }

    async def upload_and_process(
        self,
        filename: str,
        content: bytes,
        content_type: Optional[str] = None,
        strategy: ChunkStrategy = ChunkStrategy.AUTO,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> KnowledgeDoc:
        """
        上传文档并处理（解析 → 智能分块 → 向量化）

        Args:
            filename: 文件名
            content: 文件内容（字节）
            content_type: MIME 类型
            strategy: 分块策略（默认自动选择）
            progress_callback: 进度回调 (progress: 0-1, message: str)

        Returns:
            KnowledgeDoc 文档信息
        """
        # 生成文档 ID
        doc_id = str(uuid.uuid4())[:8]

        def report_progress(progress: float, message: str):
            # 将内部进度映射到总进度（0-0.9），最后 0.9-1.0 留给存储
            total_progress = min(0.9, progress * 0.9)
            if progress_callback:
                progress_callback(total_progress, message)

        report_progress(0.0, "开始处理文档...")

        # 推断内容类型
        if content_type is None:
            ext = Path(filename).suffix.lower()
            type_map = {
                ".txt": "text/plain",
                ".pdf": "application/pdf",
                ".md": "text/markdown",
                ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            }
            content_type = type_map.get(ext, "text/plain")

        # 保存上传文件
        file_path = _UPLOADS_DIR / f"{doc_id}_{filename}"
        with open(file_path, "wb") as f:
            f.write(content)
        file_size = len(content)

        report_progress(0.1, "正在解析文档...")

        # 解析文档内容
        text = self._parse_document(file_path, content_type)
        if not text.strip():
            file_path.unlink(missing_ok=True)
            raise ValueError("文档内容为空或无法解析")

        logger.info(f"文档 '{filename}' 解析完成: {len(text)} 字符")
        report_progress(0.2, f"文档解析完成，共 {len(text)} 字符")

        report_progress(0.2, "正在进行智能分块...")

        # 使用新的 RAG 服务处理文档（内部会进行智能分块）
        try:
            result = rag_service.add_document(
                text=text,
                doc_id=doc_id,
                metadata={"filename": filename, "content_type": content_type},
                strategy=strategy,
                progress_callback=report_progress,
            )

            parent_chunks = result.get("parent_chunks", 0)
            child_chunks = result.get("child_chunks", 0)
            total_chunks = result.get("total", 0)

            logger.info(
                f"文档 '{filename}' 分块完成: "
                f"{parent_chunks} 个父块, {child_chunks} 个子块, 共 {total_chunks} 个块"
            )

        except Exception as e:
            logger.error(f"文档处理失败: {e}")
            file_path.unlink(missing_ok=True)
            raise

        report_progress(0.95, "正在保存元数据...")

        # 创建文档记录
        doc = KnowledgeDoc(
            id=doc_id,
            filename=filename,
            content_type=self._normalize_content_type(content_type),
            size=file_size,
            uploaded_at=datetime.now().isoformat(),
            chunk_count=total_chunks,
        )

        self._docs[doc_id] = doc
        self._save_meta()

        report_progress(1.0, f"处理完成，共 {total_chunks} 个块")

        logger.info(f"文档已入库: id={doc_id}, name={filename}, chunks={total_chunks}")
        return doc

    def delete_doc(self, doc_id: str) -> bool:
        """
        删除文档（元数据 + 向量 + 文件）

        Args:
            doc_id: 文档 ID

        Returns:
            是否删除成功
        """
        doc = self._docs.get(doc_id)
        if not doc:
            logger.warning(f"文档不存在: {doc_id}")
            return False

        # 删除向量数据
        try:
            rag_service.delete_document(doc_id)
        except Exception as e:
            logger.error(f"删除向量数据失败: {e}")

        # 删除上传文件
        for f in _UPLOADS_DIR.glob(f"{doc_id}_*"):
            try:
                f.unlink()
            except Exception:
                pass

        # 删除元数据
        del self._docs[doc_id]
        self._save_meta()

        logger.info(f"文档已删除: {doc_id}")
        return True

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        use_small_to_big: bool = True,
    ) -> list[dict[str, Any]]:
        """
        检索知识库

        Args:
            query: 查询文本
            top_k: 返回条数
            use_small_to_big: 是否使用 small-to-big 检索

        Returns:
            检索结果列表
        """
        return rag_service.search(query, top_k, use_small_to_big)

    def _parse_document(self, file_path: Path, content_type: str) -> str:
        """解析文档内容为纯文本"""
        ext = file_path.suffix.lower()

        if ext == ".txt" or content_type == "text/plain":
            return file_path.read_text(encoding="utf-8", errors="ignore")

        elif ext == ".pdf" or content_type == "application/pdf":
            return self._parse_pdf(file_path)

        elif ext == ".md" or content_type == "text/markdown":
            return file_path.read_text(encoding="utf-8", errors="ignore")

        else:
            logger.warning(f"不支持的文件类型: {ext}，尝试按文本读取")
            return file_path.read_text(encoding="utf-8", errors="ignore")

    def _parse_pdf(self, file_path: Path) -> str:
        """解析 PDF 文件"""
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(file_path))
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            return "\n".join(pages)

        except ImportError:
            logger.error("pypdf 未安装，无法解析 PDF")
            raise RuntimeError("需要安装 pypdf: pip install pypdf")
        except Exception as e:
            logger.error(f"PDF 解析失败: {e}")
            raise

    def _normalize_content_type(self, content_type: str) -> str:
        """将 MIME 类型简化为文件类型标识"""
        if "pdf" in content_type:
            return "pdf"
        elif "word" in content_type or "docx" in content_type:
            return "docx"
        elif "markdown" in content_type:
            return "md"
        else:
            return "txt"


# 全局单例
knowledge_service = KnowledgeService()
