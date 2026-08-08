"""
RAG 检索服务 - 支持层级分块的向量检索

特性：
- 支持父子块关系存储
- 支持 small-to-big 检索（检索子块，返回父块）
- 支持流式添加文档
- 使用中文优化的 Embedding 模型
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any, Callable, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import get_rag_config
from app.services.chunker import Chunk, ChunkStrategy, create_chunker

logger = logging.getLogger("danmaku_rescue.rag_service")

# ChromaDB 数据持久化目录
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_CHROMA_DIR = _DATA_DIR / "chromadb"


class RAGService:
    """
    RAG 服务

    支持：
    - 层级分块（父子关系）
    - Small-to-Big 检索
    - 流式文档处理
    - 进度反馈
    """

    def __init__(self):
        self._client: Optional[chromadb.ClientAPI] = None
        self._chunks_collection: Optional[Any] = None  # 存储所有块（包括父子）
        self._relations_collection: Optional[Any] = None  # 存储父子关系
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

            # 块集合：存储所有块的文本和元数据
            self._chunks_collection = self._client.get_or_create_collection(
                name="knowledge_chunks",
                metadata={"hnsw:space": "cosine"},
            )

            # 关系集合：存储父子关系
            self._relations_collection = self._client.get_or_create_collection(
                name="knowledge_relations",
                metadata={"hnsw:space": "cosine"},
            )

            self._initialized = True

            chunks_count = self._chunks_collection.count()
            relations_count = self._relations_collection.count()
            logger.info(
                f"RAG 服务已初始化: chunks={chunks_count}, relations={relations_count}"
            )

        except Exception as e:
            logger.error(f"RAG 服务初始化失败: {e}")
            raise

    def reload(self) -> None:
        """重新加载"""
        self._initialized = False
        self._client = None
        self._chunks_collection = None
        self._relations_collection = None
        self._ensure_initialized()

    def _get_embedding_function(self) -> Callable[[list[str]], list[list[float]]]:
        """获取 Embedding 函数"""
        if self._embedding_function is None:
            try:
                # 使用 sentence-transformers，但强制使用 CPU，不占用 GPU
                from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
                self._embedding_function = SentenceTransformerEmbeddingFunction(
                    model_name="all-MiniLM-L6-v2",
                    device="cpu"  # 强制使用 CPU，避免和 Ollama 争抢 GPU
                )
            except ImportError:
                # 回退到简单的 hash embedding（仅用于测试）
                logger.warning("无法加载 Embedding 函数，使用 hash 回退")
                self._embedding_function = self._hash_embedding
        return self._embedding_function

    def _hash_embedding(self, texts: list[str]) -> list[list[float]]:
        """简单的 hash embedding（仅用于测试）"""
        import numpy as np
        embeddings = []
        for text in texts:
            hash_bytes = hashlib.md5(text.encode()).digest()
            vec = np.frombuffer(hash_bytes, dtype=np.uint8).astype(float) / 255.0
            # 扩展到 384 维
            vec = np.tile(vec, 12)[:384]
            embeddings.append(vec.tolist())
        return embeddings

    def add_document(
        self,
        text: str,
        doc_id: str,
        metadata: Optional[dict[str, Any]] = None,
        strategy: ChunkStrategy = ChunkStrategy.AUTO,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> dict[str, Any]:
        """
        添加文档到知识库

        Args:
            text: 文档文本
            doc_id: 文档 ID
            metadata: 文档元数据
            strategy: 分块策略
            progress_callback: 进度回调

        Returns:
            统计信息 {"parent_chunks": N, "child_chunks": N, "total": N}
        """
        self._ensure_initialized()

        if not text or not text.strip():
            return {"parent_chunks": 0, "child_chunks": 0, "total": 0}

        logger.info(f"开始处理文档: doc_id={doc_id}, length={len(text)}")

        # 创建分块器
        embedding_fn = self._get_embedding_function()
        chunker = create_chunker(
            embedding_fn=embedding_fn,
            strategy=strategy,
            progress_callback=progress_callback,
        )

        # 执行分块
        chunks = chunker.chunk(text, doc_id)

        if not chunks:
            logger.warning(f"文档分块结果为空: doc_id={doc_id}")
            return {"parent_chunks": 0, "child_chunks": 0, "total": 0}

        # 分类块
        parent_chunks = [c for c in chunks if c.parent_id is None]
        child_chunks = [c for c in chunks if c.parent_id is not None]

        logger.info(
            f"文档分块完成: {len(parent_chunks)} 个父块, {len(child_chunks)} 个子块"
        )

        # 存储块
        self._store_chunks(chunks, metadata or {})

        # 存储关系
        if child_chunks:
            self._store_relations(parent_chunks, child_chunks)

        return {
            "parent_chunks": len(parent_chunks),
            "child_chunks": len(child_chunks),
            "total": len(chunks),
        }

    def _store_chunks(self, chunks: list[Chunk], doc_metadata: dict) -> None:
        """存储块到向量数据库"""
        if not chunks:
            return

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:
            chunk_text = chunk.text.strip()
            if not chunk_text:
                continue

            ids.append(chunk.id)
            documents.append(chunk_text)

            meta = {
                "doc_id": chunk.id.split("_")[0] if "_" in chunk.id else "unknown",
                "chunk_id": chunk.id,
                "start": chunk.start,
                "end": chunk.end,
                "has_children": len(chunk.children_ids) > 0,
                "parent_id": chunk.parent_id or "",
                **doc_metadata,
                **chunk.metadata,
            }
            metadatas.append(meta)

        if ids:
            self._chunks_collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
            )
            logger.info(f"已存储 {len(ids)} 个块到向量库")

    def _store_relations(self, parent_chunks: list[Chunk], child_chunks: list[Chunk]) -> None:
        """存储父子关系"""
        # 建立子块 ID 到父块 ID 的映射
        child_to_parent = {}
        for child in child_chunks:
            if child.parent_id:
                child_to_parent[child.id] = child.parent_id

        # 建立父块到子块列表的映射
        parent_to_children = {}
        for parent in parent_chunks:
            parent_to_children[parent.id] = parent.children_ids

        # 存储每个子块到其父块的映射（用于检索时扩展）
        ids = []
        documents = []
        metadatas = []

        for child_id, parent_id in child_to_parent.items():
            ids.append(f"rel_{child_id}")
            documents.append(f"child:{child_id} parent:{parent_id}")
            metadatas.append({
                "child_id": child_id,
                "parent_id": parent_id,
                "type": "child_to_parent",
            })

        if ids:
            self._relations_collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
            )
            logger.info(f"已存储 {len(ids)} 条父子关系")

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        use_small_to_big: bool = True,
    ) -> list[dict[str, Any]]:
        """
        检索相关文档

        Args:
            query: 查询文本
            top_k: 返回条数
            use_small_to_big: 是否使用 small-to-big 检索

        Returns:
            检索结果列表
        """
        self._ensure_initialized()

        cfg = get_rag_config()
        k = top_k or cfg.get("top_k", 3)

        if self._chunks_collection.count() == 0:
            logger.debug("向量库为空，跳过检索")
            return []

        try:
            # 检索最相关的块
            results = self._chunks_collection.query(
                query_texts=[query],
                n_results=min(k * 2, self._chunks_collection.count()),  # 多检索一些用于扩展
                include=["documents", "metadatas", "distances"],
            )

            if not results or not results["documents"]:
                return []

            search_results = []
            seen_parent_ids = set()

            for i, doc_text in enumerate(results["documents"][0]):
                meta = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else 0.0
                score = max(0.0, 1.0 - distance)  # cosine distance → similarity

                chunk_id = meta.get("chunk_id", "")
                parent_id = meta.get("parent_id", "")
                has_children = meta.get("has_children", False)

                # Small-to-Big: 如果检索到子块，扩展为父块
                if use_small_to_big and parent_id and parent_id not in seen_parent_ids:
                    # 查找父块
                    parent_result = self._get_parent_chunk(parent_id)
                    if parent_result:
                        seen_parent_ids.add(parent_id)
                        search_results.append({
                            "chunk": parent_result["text"],
                            "score": score,
                            "metadata": {
                                **meta,
                                **parent_result["metadata"],
                                "is_expanded": True,
                                "matched_child_id": chunk_id,
                            },
                        })
                        continue

                # 如果没有父块或者是父块本身，直接添加
                if chunk_id not in seen_parent_ids:
                    search_results.append({
                        "chunk": doc_text,
                        "score": score,
                        "metadata": meta,
                    })
                    seen_parent_ids.add(chunk_id)

                # 限制结果数量
                if len(search_results) >= k:
                    break

            logger.debug(f"RAG 检索: query='{query[:30]}...' → {len(search_results)} 条结果")
            return search_results

        except Exception as e:
            logger.error(f"RAG 检索失败: {e}")
            return []

    def _get_parent_chunk(self, parent_id: str) -> Optional[dict[str, Any]]:
        """获取父块内容"""
        try:
            results = self._chunks_collection.get(
                ids=[parent_id],
                include=["documents", "metadatas"],
            )

            if results and results["documents"]:
                return {
                    "text": results["documents"][0],
                    "metadata": results["metadatas"][0] if results["metadatas"] else {},
                }
        except Exception as e:
            logger.debug(f"获取父块失败: {e}")

        return None

    def delete_document(self, doc_id: str) -> bool:
        """
        删除文档的所有数据

        Args:
            doc_id: 文档 ID

        Returns:
            是否删除成功
        """
        self._ensure_initialized()

        try:
            # 删除块
            chunk_results = self._chunks_collection.get(
                where={"doc_id": doc_id},
                include=[],
            )

            if chunk_results and chunk_results["ids"]:
                self._chunks_collection.delete(ids=chunk_results["ids"])
                logger.info(f"已删除文档 {doc_id} 的 {len(chunk_results['ids'])} 个块")

            # 删除关系
            relation_ids = [f"rel_{id}" for id in (chunk_results["ids"] if chunk_results else [])]
            if relation_ids:
                try:
                    self._relations_collection.delete(ids=relation_ids)
                except Exception:
                    pass  # 关系可能不存在

            return True

        except Exception as e:
            logger.error(f"删除文档失败: {e}")
            return False

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        self._ensure_initialized()

        chunks_count = self._chunks_collection.count()
        relations_count = self._relations_collection.count()

        return {
            "total_chunks": chunks_count,
            "total_relations": relations_count,
            "persist_directory": str(_CHROMA_DIR),
        }


# 全局单例
rag_service = RAGService()
