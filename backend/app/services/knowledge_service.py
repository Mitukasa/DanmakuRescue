"""
知识库管理服务 - 文档上传/解析/分段/向量化
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from app.config import get_rag_config
from app.models.schemas import KnowledgeDoc
from app.services.rag_service import rag_service

logger = logging.getLogger("danmaku_rescue.knowledge_service")

# 知识库元数据文件
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_DOCS_META_FILE = _DATA_DIR / "docs_meta.json"
_UPLOADS_DIR = _DATA_DIR / "uploads"


class KnowledgeService:
    """
    知识库管理服务。

    功能：
    - 文档上传（TXT / PDF）
    - 文档解析和分段
    - 元数据管理（CRUD）
    - 与 RAG 服务联动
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

    async def upload_and_process(
        self,
        filename: str,
        content: bytes,
        content_type: Optional[str] = None,
    ) -> KnowledgeDoc:
        """
        上传文档并处理（解析 → 分段 → 向量化）。

        Args:
            filename: 文件名
            content: 文件内容（字节）
            content_type: MIME 类型

        Returns:
            KnowledgeDoc 文档信息
        """
        # 生成文档 ID
        doc_id = str(uuid.uuid4())[:8]

        # 推断内容类型
        if content_type is None:
            ext = Path(filename).suffix.lower()
            type_map = {
                ".txt": "text/plain",
                ".pdf": "application/pdf",
                ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            }
            content_type = type_map.get(ext, "text/plain")

        # 保存上传文件
        file_path = _UPLOADS_DIR / f"{doc_id}_{filename}"
        with open(file_path, "wb") as f:
            f.write(content)
        file_size = len(content)

        # 解析文档内容
        text = self._parse_document(file_path, content_type)
        if not text.strip():
            file_path.unlink(missing_ok=True)
            raise ValueError("文档内容为空或无法解析")

        # 分段
        chunks = self._split_text(text)
        logger.info(f"文档 '{filename}' 解析完成: {len(text)} 字符 → {len(chunks)} 个分段")

        # 向量化并存储
        try:
            rag_service.add_documents(
                doc_id=doc_id,
                chunks=chunks,
                metadata={"filename": filename, "content_type": content_type},
            )
        except Exception as e:
            logger.error(f"向量化失败: {e}")
            # 清理
            file_path.unlink(missing_ok=True)
            raise

        # 创建文档记录
        doc = KnowledgeDoc(
            id=doc_id,
            filename=filename,
            content_type=self._normalize_content_type(content_type),
            size=file_size,
            uploaded_at=datetime.now().isoformat(),
            chunk_count=len(chunks),
        )

        self._docs[doc_id] = doc
        self._save_meta()

        logger.info(f"文档已入库: id={doc_id}, name={filename}, chunks={len(chunks)}")
        return doc

    def delete_doc(self, doc_id: str) -> bool:
        """
        删除文档（元数据 + 向量 + 文件）。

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

    def _parse_document(self, file_path: Path, content_type: str) -> str:
        """解析文档内容为纯文本"""
        ext = file_path.suffix.lower()

        if ext == ".txt" or content_type == "text/plain":
            return file_path.read_text(encoding="utf-8", errors="ignore")

        elif ext == ".pdf" or content_type == "application/pdf":
            return self._parse_pdf(file_path)

        elif ext == ".md":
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

    def _split_text(self, text: str) -> list[str]:
        """
        将长文本分段。

        使用固定长度分段 + 重叠的策略。
        """
        cfg = get_rag_config()
        chunk_size = cfg.get("chunk_size", 500)
        overlap = cfg.get("chunk_overlap", 50)

        text = text.strip()
        if not text:
            return []

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # 尝试在句子边界断开
            if end < len(text):
                for sep in ["。", "！", "？", "\n", ".", "!", "?"]:
                    last_sep = text[start:end].rfind(sep)
                    if last_sep > chunk_size * 0.5:
                        end = start + last_sep + 1
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # 下一段从 overlap 处开始
            start = end - overlap
            if start <= (end - chunk_size):
                start = end  # 防止死循环

        return chunks

    def _normalize_content_type(self, content_type: str) -> str:
        """将 MIME 类型简化为文件类型标识"""
        if "pdf" in content_type:
            return "pdf"
        elif "word" in content_type or "docx" in content_type:
            return "docx"
        else:
            return "txt"


# 全局单例
knowledge_service = KnowledgeService()
