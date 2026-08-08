"""
智能分块模块

策略：
- 短文档（< 10万字）：语义分块 (Semantic Chunking)
- 长文档（>= 10万字）：层级分块 (Hierarchical Chunking)

参考：
- LangChain SemanticChunker
- RAGFlow naive_merge + title_chunker
- LlamaIndex HierarchicalNodeParser
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional

import numpy as np

logger = logging.getLogger("danmaku_rescue.chunker")


class ChunkStrategy(Enum):
    """分块策略"""
    SEMANTIC = "semantic"       # 语义分块（短文档）
    HIERARCHICAL = "hierarchical"  # 层级分块（长文档）
    AUTO = "auto"               # 自动选择


@dataclass
class Chunk:
    """分块结果"""
    id: str                     # 块 ID
    text: str                   # 块内容
    start: int                  # 原文起始位置
    end: int                    # 原文结束位置
    metadata: dict = field(default_factory=dict)
    parent_id: Optional[str] = None  # 父块 ID（层级分块用）
    children_ids: list[str] = field(default_factory=list)  # 子块 IDs


@dataclass
class ChunkerConfig:
    """分块配置"""
    strategy: ChunkStrategy = ChunkStrategy.AUTO

    # 语义分块参数
    sentence_split_regex: str = r'([。！？；\n!?;]+)'
    similarity_threshold: float = 0.8  # 相似度阈值
    buffer_size: int = 1        # 句子缓冲区大小
    min_chunk_size: int = 100   # 最小块大小（字符）
    max_chunk_size: int = 1000  # 最大块大小（字符）

    # 层级分块参数
    parent_chunk_size: int = 2000  # 父块大小
    child_chunk_size: int = 400    # 子块大小
    chunk_overlap: int = 50        # 重叠大小

    # 长短文档阈值
    long_document_threshold: int = 100000  # 10万字

    # 进度回调
    progress_callback: Optional[Callable[[float, str], None]] = None


class SentenceSplitter:
    """句子分割器"""

    def __init__(self, regex: str = r'([。！？；\n!?;]+)'):
        self.regex = re.compile(regex)

    def split(self, text: str) -> list[str]:
        """将文本分割成句子"""
        if not text or not text.strip():
            return []

        # 分割并保留分隔符
        parts = self.regex.split(text)
        sentences = []
        current = ""

        for i, part in enumerate(parts):
            if i % 2 == 0:  # 文本部分
                current += part
            else:  # 分隔符部分
                current += part
                if current.strip():
                    sentences.append(current.strip())
                current = ""

        # 处理最后一段
        if current.strip():
            sentences.append(current.strip())

        return sentences


class SemanticChunker:
    """
    语义分块器

    原理：
    1. 将文本分割成句子
    2. 用 Embedding 计算相邻句子的相似度
    3. 在相似度骤降的地方切分

    适用：短文档（< 10万字）
    """

    def __init__(self, config: ChunkerConfig, embedding_fn: Callable[[list[str]], list[list[float]]]):
        self.config = config
        self.embedding_fn = embedding_fn
        self.sentence_splitter = SentenceSplitter(config.sentence_split_regex)

    def chunk(self, text: str, doc_id: str = "") -> list[Chunk]:
        """对文本进行语义分块"""
        if not text or not text.strip():
            return []

        self._report_progress(0.0, "正在分割句子...")

        # 1. 分割成句子
        sentences = self.sentence_splitter.split(text)
        if not sentences:
            return []

        self._report_progress(0.2, f"已分割 {len(sentences)} 个句子，正在计算语义...")

        # 2. 计算句子 Embedding
        embeddings = self.embedding_fn(sentences)
        embeddings_array = np.array(embeddings)

        self._report_progress(0.5, "正在计算相似度...")

        # 3. 计算相邻句子的相似度
        similarities = self._calculate_similarities(embeddings_array)

        self._report_progress(0.7, "正在确定切分点...")

        # 4. 确定切分点
        breakpoints = self._find_breakpoints(similarities)

        self._report_progress(0.9, "正在生成块...")

        # 5. 根据切分点生成块
        chunks = self._create_chunks(sentences, breakpoints, text, doc_id)

        self._report_progress(1.0, f"完成，共 {len(chunks)} 个块")

        return chunks

    def _calculate_similarities(self, embeddings: np.ndarray) -> list[float]:
        """计算相邻句子的余弦相似度"""
        similarities = []
        for i in range(len(embeddings) - 1):
            # 余弦相似度
            dot_product = np.dot(embeddings[i], embeddings[i + 1])
            norm_a = np.linalg.norm(embeddings[i])
            norm_b = np.linalg.norm(embeddings[i + 1])
            similarity = dot_product / (norm_a * norm_b + 1e-8)
            similarities.append(float(similarity))
        return similarities

    def _find_breakpoints(self, similarities: list[float]) -> list[int]:
        """
        根据相似度确定切分点

        使用百分位阈值法：在相似度低于阈值的地方切分
        """
        if not similarities:
            return []

        threshold = self.config.similarity_threshold
        breakpoints = []

        for i, sim in enumerate(similarities):
            if sim < threshold:
                breakpoints.append(i + 1)  # 在 i 和 i+1 之间切分

        return breakpoints

    def _create_chunks(
        self,
        sentences: list[str],
        breakpoints: list[int],
        original_text: str,
        doc_id: str
    ) -> list[Chunk]:
        """根据切分点创建块"""
        if not breakpoints:
            breakpoints = [len(sentences)]

        # 确保最后一个切分点包含所有句子
        if breakpoints[-1] != len(sentences):
            breakpoints.append(len(sentences))

        chunks = []
        start_idx = 0
        chunk_id = 0

        for end_idx in breakpoints:
            if start_idx >= len(sentences):
                break

            # 组合句子
            chunk_sentences = sentences[start_idx:end_idx]
            chunk_text = "".join(chunk_sentences)

            # 检查块大小
            if len(chunk_text) < self.config.min_chunk_size and start_idx > 0:
                # 块太小，尝试合并到前一个块
                if chunks:
                    prev_chunk = chunks[-1]
                    prev_chunk.text += chunk_text
                    prev_chunk.end = start_idx + len(chunk_text)
                    start_idx = end_idx
                    continue

            if len(chunk_text) > self.config.max_chunk_size:
                # 块太大，需要进一步切分
                sub_chunks = self._split_large_chunk(chunk_text, start_idx, doc_id, chunk_id)
                chunks.extend(sub_chunks)
                chunk_id += len(sub_chunks)
            else:
                # 计算在原文中的位置
                chunk_start = original_text.find(chunk_sentences[0])
                chunk_end = chunk_start + len(chunk_text) if chunk_start >= 0 else len(chunk_text)

                chunk = Chunk(
                    id=f"{doc_id}_chunk_{chunk_id}",
                    text=chunk_text,
                    start=chunk_start,
                    end=chunk_end,
                    metadata={
                        "sentence_count": len(chunk_sentences),
                        "strategy": "semantic"
                    }
                )
                chunks.append(chunk)
                chunk_id += 1

            start_idx = end_idx

        return chunks

    def _split_large_chunk(
        self,
        text: str,
        base_position: int,
        doc_id: str,
        start_chunk_id: int
    ) -> list[Chunk]:
        """切分过大的块"""
        chunks = []
        chunk_size = self.config.max_chunk_size
        overlap = self.config.chunk_overlap

        position = 0
        chunk_id = start_chunk_id

        while position < len(text):
            end = min(position + chunk_size, len(text))

            # 尝试在句子边界切分
            if end < len(text):
                for sep in ["。", "！", "？", "\n", ".", "!", "?"]:
                    last_sep = text[position:end].rfind(sep)
                    if last_sep > chunk_size * 0.5:
                        end = position + last_sep + 1
                        break

            chunk_text = text[position:end].strip()
            if chunk_text:
                chunk = Chunk(
                    id=f"{doc_id}_chunk_{chunk_id}",
                    text=chunk_text,
                    start=base_position + position,
                    end=base_position + end,
                    metadata={"strategy": "semantic_split"}
                )
                chunks.append(chunk)
                chunk_id += 1

            position = end - overlap
            if position <= end - chunk_size:
                position = end

        return chunks

    def _report_progress(self, progress: float, message: str) -> None:
        """报告进度"""
        if self.config.progress_callback:
            self.config.progress_callback(progress, message)


class HierarchicalChunker:
    """
    层级分块器

    原理：
    1. 先切分成大块（父块）
    2. 每个父块再切分成小块（子块）
    3. 建立父子关系

    适用：长文档（>= 10万字）
    """

    def __init__(self, config: ChunkerConfig):
        self.config = config
        self.sentence_splitter = SentenceSplitter(config.sentence_split_regex)

    def chunk(self, text: str, doc_id: str = "") -> list[Chunk]:
        """对文本进行层级分块"""
        if not text or not text.strip():
            return []

        self._report_progress(0.0, "正在切分父块...")

        # 1. 切分父块
        parent_chunks = self._split_by_size(
            text,
            self.config.parent_chunk_size,
            self.config.chunk_overlap,
            doc_id,
            "parent"
        )

        self._report_progress(0.4, f"已切分 {len(parent_chunks)} 个父块，正在切分子块...")

        # 2. 每个父块切分成子块
        all_chunks = list(parent_chunks)  # 包含父块
        child_chunks = []

        for i, parent in enumerate(parent_chunks):
            children = self._split_by_size(
                parent.text,
                self.config.child_chunk_size,
                self.config.chunk_overlap,
                doc_id,
                "child",
                parent_id=parent.id
            )

            # 建立父子关系
            parent.children_ids = [c.id for c in children]
            child_chunks.extend(children)

            progress = 0.4 + 0.5 * (i + 1) / len(parent_chunks)
            self._report_progress(progress, f"正在处理第 {i + 1}/{len(parent_chunks)} 个父块...")

        all_chunks.extend(child_chunks)

        self._report_progress(1.0, f"完成，共 {len(parent_chunks)} 个父块，{len(child_chunks)} 个子块")

        return all_chunks

    def _split_by_size(
        self,
        text: str,
        chunk_size: int,
        overlap: int,
        doc_id: str,
        chunk_type: str,
        parent_id: Optional[str] = None
    ) -> list[Chunk]:
        """按大小切分文本"""
        chunks = []
        position = 0
        chunk_idx = 0

        while position < len(text):
            end = min(position + chunk_size, len(text))

            # 尝试在句子边界切分
            if end < len(text):
                for sep in ["。", "！", "？", "\n", ".", "!", "?"]:
                    last_sep = text[position:end].rfind(sep)
                    if last_sep > chunk_size * 0.5:
                        end = position + last_sep + 1
                        break

            chunk_text = text[position:end].strip()
            if chunk_text:
                chunk_id = f"{doc_id}_{chunk_type}_{chunk_idx}"
                chunk = Chunk(
                    id=chunk_id,
                    text=chunk_text,
                    start=position,
                    end=end,
                    metadata={
                        "type": chunk_type,
                        "strategy": "hierarchical"
                    },
                    parent_id=parent_id
                )
                chunks.append(chunk)
                chunk_idx += 1

            # 移动到下一个位置（带重叠）
            position = end - overlap
            if position <= end - chunk_size:
                position = end

        return chunks

    def _report_progress(self, progress: float, message: str) -> None:
        """报告进度"""
        if self.config.progress_callback:
            self.config.progress_callback(progress, message)


class SmartChunker:
    """
    智能分块器

    根据文档长度自动选择策略：
    - 短文档（< 10万字）：语义分块
    - 长文档（>= 10万字）：层级分块
    """

    def __init__(
        self,
        config: ChunkerConfig,
        embedding_fn: Callable[[list[str]], list[list[float]]]
    ):
        self.config = config
        self.embedding_fn = embedding_fn
        self.semantic_chunker = SemanticChunker(config, embedding_fn)
        self.hierarchical_chunker = HierarchicalChunker(config)

    def chunk(self, text: str, doc_id: str = "") -> list[Chunk]:
        """智能分块"""
        if not text or not text.strip():
            return []

        # 确定策略
        strategy = self.config.strategy
        if strategy == ChunkStrategy.AUTO:
            if len(text) < self.config.long_document_threshold:
                strategy = ChunkStrategy.SEMANTIC
                logger.info(f"文档较短（{len(text)}字），使用语义分块")
            else:
                strategy = ChunkStrategy.HIERARCHICAL
                logger.info(f"文档较长（{len(text)}字），使用层级分块")

        # 执行分块
        if strategy == ChunkStrategy.SEMANTIC:
            return self.semantic_chunker.chunk(text, doc_id)
        elif strategy == ChunkStrategy.HIERARCHICAL:
            return self.hierarchical_chunker.chunk(text, doc_id)
        else:
            raise ValueError(f"未知的分块策略: {strategy}")


# === 便捷函数 ===

def create_chunker(
    embedding_fn: Callable[[list[str]], list[list[float]]],
    strategy: ChunkStrategy = ChunkStrategy.AUTO,
    progress_callback: Optional[Callable[[float, str], None]] = None,
    **kwargs
) -> SmartChunker:
    """
    创建智能分块器

    Args:
        embedding_fn: Embedding 函数，接受句子列表，返回向量列表
        strategy: 分块策略（默认自动选择）
        progress_callback: 进度回调函数
        **kwargs: 其他配置参数

    Returns:
        SmartChunker 实例
    """
    config = ChunkerConfig(
        strategy=strategy,
        progress_callback=progress_callback,
        **kwargs
    )
    return SmartChunker(config, embedding_fn)
