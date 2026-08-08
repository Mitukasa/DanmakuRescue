"""
RAG 检索服务 - 基于 ChromaDB 的知识库向量检索
"""

from __future__ import annotations

import logging
import hashlib
from pathlib import Path
from typing import Any, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import get_rag_config

logger = logging.getLogger("danmaku_rescue.rag_service")

# ChromaDB 数据持久化目录
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_CHROMA_DIR = _DATA_DIR / "chromadb"


class RAGService:
    """
    RAG (Retrieval-Augmented Generation) 服务。

    功能：
    - 文档分段 + 向量化 + 存入 ChromaDB
    - 根据查询检索最相关的文档片段
    - 支持 embedding 模型配置
    """

    def __init__(self):
        self._client: Optional[chromadb.ClientAPI] = None
        self._collection: Optional[Any] = None
        self._embedding_function: Optional[Any] = None
        self._initialized = False

    def _ensure_initialized(self) -> None:
        """确保 ChromaDB 客户端已初始化"""
        if self._initialized:
            return

        try:
            cfg = get_rag_config()
            _CHROMA_DIR.mkdir(parents=True, exist_ok=True)

            # 创建持久化客户端
            self._client = chromadb.PersistentClient(
                path=str(_CHROMA_DIR),
                settings=ChromaSettings(anonymized_telemetry=False),
            )

            # 获取或创建集合
            collection_name = "knowledge_base"
            self._collection = self._client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},
            )

            self._initialized = True
            count = self._collection.count()
            logger.info(f"RAG 服务已初始化: collection={collection_name}, docs={count}")

        except Exception as e:
            logger.error(f"RAG 服务初始化失败: {e}")
            raise

    def reload(self) -> None:
        """重新加载"""
        self._initialized = False
        self._client = None
        self._collection = None
        self._ensure_initialized()

    def add_documents(
        self,
        doc_id: str,
        chunks: list[str],
        metadata: Optional[dict[str, Any]] = None,
    ) -> int:
        """
        将文档分段添加到向量数据库。

        Args:
            doc_id: 文档 ID
            chunks: 文本分段列表
            metadata: 附加元数据

        Returns:
            实际添加的 chunk 数量
        """
        self._ensure_initialized()

        if not chunks:
            return 0

        # 生成每个 chunk 的唯一 ID
        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            chunk_text = chunk.strip()
            if not chunk_text:
                continue

            chunk_id = hashlib.md5(f"{doc_id}_{i}_{chunk_text}".encode()).hexdigest()
            ids.append(chunk_id)
            documents.append(chunk_text)

            meta = {"doc_id": doc_id, "chunk_index": i}
            if metadata:
                meta.update(metadata)
            metadatas.append(meta)

        if not ids:
            return 0

        try:
            self._collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
            )
            logger.info(f"已添加 {len(ids)} 个分段到向量库 (doc_id={doc_id})")
            return len(ids)
        except Exception as e:
            logger.error(f"添加文档到向量库失败: {e}")
            raise

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
    ) -> list[dict[str, Any]]:
        """
        根据查询文本检索最相关的文档片段。

        Args:
            query: 查询文本
            top_k: 返回条数（默认用配置）

        Returns:
            检索结果列表，每项包含 chunk, score, metadata
        """
        self._ensure_initialized()

        cfg = get_rag_config()
        k = top_k or cfg.get("top_k", 3)

        if self._collection.count() == 0:
            logger.debug("向量库为空，跳过检索")
            return []

        try:
            results = self._collection.query(
                query_texts=[query],
                n_results=min(k, self._collection.count()),
                include=["documents", "metadatas", "distances"],
            )

            search_results = []
            if results and results["documents"]:
                for i, doc in enumerate(results["documents"][0]):
                    score = 1.0 - (results["distances"][0][i] if results["distances"] else 0.0)
                    search_results.append({
                        "chunk": doc,
                        "score": max(0.0, score),  # cosine distance → similarity
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    })

            logger.debug(f"RAG 检索: query='{query[:30]}...' → {len(search_results)} 条结果")
            return search_results

        except Exception as e:
            logger.error(f"RAG 检索失败: {e}")
            return []

    def delete_document(self, doc_id: str) -> bool:
        """
        删除指定文档的所有分段。

        Args:
            doc_id: 文档 ID

        Returns:
            是否删除成功
        """
        self._ensure_initialized()

        try:
            # 先查找该文档的所有 chunk ID
            results = self._collection.get(
                where={"doc_id": doc_id},
                include=[],
            )

            if results and results["ids"]:
                self._collection.delete(ids=results["ids"])
                logger.info(f"已删除文档 {doc_id} 的 {len(results['ids'])} 个分段")
                return True

            logger.warning(f"未找到文档 {doc_id} 的分段")
            return False

        except Exception as e:
            logger.error(f"删除文档失败: {e}")
            return False

    def get_stats(self) -> dict[str, Any]:
        """获取向量库统计信息"""
        self._ensure_initialized()
        count = self._collection.count()
        return {
            "total_chunks": count,
            "collection_name": self._collection.name,
            "persist_directory": str(_CHROMA_DIR),
        }


# 全局单例
rag_service = RAGService()
