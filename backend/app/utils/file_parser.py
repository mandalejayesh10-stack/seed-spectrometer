"""
文件解析工具
支持PDF、Markdown、TXT文件的文本提取
"""

import os
from pathlib import Path
from typing import List, Optional


def _read_text_with_fallback(file_path: str) -> str:
    """
    读取文本文件，UTF-8失败时自动探测编码。
    
    采用多级回退策略：
    1. 首先尝试 UTF-8 解码
    2. 使用 charset_normalizer 检测编码
    3. 回退到 chardet 检测编码
    4. 最终使用 UTF-8 + errors='replace' 兜底
    
    Args:
        file_path: 文件路径
        
    Returns:
        解码后的文本内容
    """
    data = Path(file_path).read_bytes()
    
    # 首先尝试 UTF-8
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        pass
    
    # 尝试使用 charset_normalizer 检测编码
    encoding = None
    try:
        from charset_normalizer import from_bytes
        best = from_bytes(data).best()
        if best and best.encoding:
            encoding = best.encoding
    except Exception:
        pass
    
    # 回退到 chardet
    if not encoding:
        try:
            import chardet
            result = chardet.detect(data)
            encoding = result.get('encoding') if result else None
        except Exception:
            pass
    
    # 最终兜底：使用 UTF-8 + replace
    if not encoding:
        encoding = 'utf-8'
    
    return data.decode(encoding, errors='replace')


class FileParser:
    """文件解析器"""
    
    SUPPORTED_EXTENSIONS = {'.pdf', '.md', '.markdown', '.txt', '.docx', '.pptx', '.csv'}
    
    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        """
        检查文件是否为支持的格式
        
        Args:
            file_path: 文件路径
            
        Returns:
            如果文件格式受支持则返回 True
        """
        suffix = Path(file_path).suffix.lower()
        return suffix in cls.SUPPORTED_EXTENSIONS
    
    @classmethod
    def extract_text(cls, file_path: str) -> str:
        """
        从文件中提取文本
        
        Args:
            file_path: 文件路径
            
        Returns:
            提取的文本内容
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        suffix = path.suffix.lower()
        
        if suffix not in cls.SUPPORTED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: {suffix}")
        
        if suffix == '.pdf':
            return cls._extract_from_pdf(file_path)
        elif suffix == '.docx':
            return cls._extract_from_docx(file_path)
        elif suffix == '.pptx':
            return cls._extract_from_pptx(file_path)
        elif suffix in {'.md', '.markdown'}:
            return cls._extract_from_md(file_path)
        elif suffix in {'.txt', '.csv'}:
            return cls._extract_from_txt(file_path)
        
        raise ValueError(f"Unsupported file format: {suffix}")

    @classmethod
    def extract_slides(cls, file_path: str) -> List[dict]:
        """Extract structured slides/pages/sections for pitch deck analysis."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        suffix = path.suffix.lower()

        if suffix == '.pptx':
            from pptx import Presentation
            prs = Presentation(file_path)
            slides = []
            for idx, slide in enumerate(prs.slides, 1):
                title = ""
                body_parts = []
                for shape in slide.shapes:
                    if not getattr(shape, "has_text_frame", False):
                        continue
                    txt = shape.text_frame.text.strip()
                    if not txt:
                        continue
                    if not title and slide.shapes.title == shape:
                        title = txt
                    else:
                        body_parts.append(txt)
                notes = ""
                if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                    notes = slide.notes_slide.notes_text_frame.text.strip()
                content = "\n".join(body_parts)
                if notes:
                    content = f"{content}\n[Speaker Notes]: {notes}".strip()
                slides.append({
                    "index": idx,
                    "title": title or f"Slide {idx}",
                    "content": content or title or "(Empty slide)"
                })
            return slides

        if suffix == '.pdf':
            import fitz
            slides = []
            with fitz.open(file_path) as doc:
                for idx, page in enumerate(doc, 1):
                    txt = page.get_text().strip()
                    first_line = txt.splitlines()[0].strip() if txt else f"Page {idx}"
                    slides.append({
                        "index": idx,
                        "title": first_line[:90] if first_line else f"Page {idx}",
                        "content": txt or "(No extractable text on page)"
                    })
            return slides

        # Fallback for DOCX, MD, TXT: split into logical sections
        full_text = cls.extract_text(file_path)
        sections = [s.strip() for s in full_text.split("\n\n") if s.strip()]
        grouped = []
        buf = []
        for sec in sections:
            buf.append(sec)
            if sum(len(x) for x in buf) >= 600:
                chunk = "\n\n".join(buf)
                first_line = chunk.splitlines()[0].strip()[:90]
                grouped.append({"index": len(grouped) + 1, "title": first_line, "content": chunk})
                buf = []
        if buf:
            chunk = "\n\n".join(buf)
            first_line = chunk.splitlines()[0].strip()[:90]
            grouped.append({"index": len(grouped) + 1, "title": first_line, "content": chunk})
        return grouped or [{"index": 1, "title": path.name, "content": full_text[:2000]}]

    @staticmethod
    def _extract_from_docx(file_path: str) -> str:
        """Extract text from a DOCX document including paragraphs and tables."""
        from docx import Document
        doc = Document(file_path)
        parts = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                cells = [c.text.strip() for c in row.cells if c.text and c.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        return "\n\n".join(parts)

    @staticmethod
    def _extract_from_pptx(file_path: str) -> str:
        """Extract text from a PPTX presentation slide by slide."""
        from pptx import Presentation
        prs = Presentation(file_path)
        slide_texts = []
        for idx, slide in enumerate(prs.slides, 1):
            parts = []
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False):
                    txt = shape.text_frame.text.strip()
                    if txt:
                        parts.append(txt)
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                notes = slide.notes_slide.notes_text_frame.text.strip()
                if notes:
                    parts.append(f"[Speaker Notes]: {notes}")
            if parts:
                slide_texts.append(f"--- Slide {idx} ---\n" + "\n".join(parts))
        return "\n\n".join(slide_texts)
    
    @staticmethod
    def _extract_from_pdf(file_path: str) -> str:
        """从PDF提取文本"""
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise ImportError("需要安装PyMuPDF: pip install PyMuPDF")
        
        text_parts = []
        with fitz.open(file_path) as doc:
            for page in doc:
                text = page.get_text()
                if text.strip():
                    text_parts.append(text)
        
        return "\n\n".join(text_parts)
    
    @staticmethod
    def _extract_from_md(file_path: str) -> str:
        """从Markdown提取文本，支持自动编码检测"""
        return _read_text_with_fallback(file_path)
    
    @staticmethod
    def _extract_from_txt(file_path: str) -> str:
        """从TXT提取文本，支持自动编码检测"""
        return _read_text_with_fallback(file_path)
    
    @classmethod
    def extract_from_multiple(cls, file_paths: List[str]) -> str:
        """
        从多个文件提取文本并合并
        
        Args:
            file_paths: 文件路径列表
            
        Returns:
            合并后的文本
        """
        all_texts = []
        
        for i, file_path in enumerate(file_paths, 1):
            try:
                text = cls.extract_text(file_path)
                filename = Path(file_path).name
                all_texts.append(f"=== 文档 {i}: {filename} ===\n{text}")
            except Exception as e:
                all_texts.append(f"=== 文档 {i}: {file_path} (提取失败: {str(e)}) ===")
        
        return "\n\n".join(all_texts)


def split_text_into_chunks(
    text: str, 
    chunk_size: int = 500, 
    overlap: int = 50
) -> List[str]:
    """
    将文本分割成小块
    
    Args:
        text: 原始文本
        chunk_size: 每块的字符数
        overlap: 重叠字符数
        
    Returns:
        文本块列表
    """
    if len(text) <= chunk_size:
        return [text] if text.strip() else []
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # 尝试在句子边界处分割
        if end < len(text):
            # 查找最近的句子结束符
            for sep in ['。', '！', '？', '.\n', '!\n', '?\n', '\n\n', '. ', '! ', '? ']:
                last_sep = text[start:end].rfind(sep)
                if last_sep != -1 and last_sep > chunk_size * 0.3:
                    end = start + last_sep + len(sep)
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # 下一个块从重叠位置开始
        start = end - overlap if end < len(text) else len(text)
    
    return chunks

