import re
import unicodedata
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup
from markdownify import markdownify
from pypdf import PdfReader

from src.schemas import Document

REQUIRED_FIELDS = ("source", "doc_type", "last_updated", "access_level")
ACCESS_LEVELS = ("public", "internal")


def parse_front_matter(raw: str) -> tuple[dict, str]:
    """Split text into (metadata, body)."""
    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("file does not start with '---'")

    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError("front matter is never closed with '---'")

    metadata = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"bad front matter line: {line!r}")
        metadata[key.strip()] = value.strip()

    missing = [f for f in REQUIRED_FIELDS if not metadata.get(f)]
    if missing:
        raise ValueError(f"missing front matter fields: {missing}")

    return metadata, "\n".join(lines[end + 1:]).strip()


def clean_text(text: str) -> str:
    """Normalise characters and whitespace. Never change the wording."""
    text = unicodedata.normalize("NFC", text).replace("\u00a0", " ")
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def html_to_text(path: Path) -> str:
    """HTML -> markdown, so the chunker sees the same # headings everywhere."""
    soup = BeautifulSoup(path.read_text(encoding="utf-8-sig"), "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "title"]):
        tag.decompose()
    return markdownify(str(soup), heading_style="ATX")


def pdf_to_text(path: Path) -> str:
    """Each page becomes a '## Page N' section, so citations keep the page."""
    pages = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            print(f"  warning: {path.name} page {number} has no text (scanned?)")
            continue
        pages.append(f"## Page {number}\n\n{text}")
    return "\n\n".join(pages)


def read_file(path: Path) -> tuple[dict, str]:
    """Return (metadata, body) for any supported file type."""
    suffix = path.suffix.lower()
    if suffix in (".md", ".txt"):
        # utf-8-sig also accepts files that Windows saved with a hidden BOM
        return parse_front_matter(path.read_text(encoding="utf-8-sig"))

    # HTML and PDF can't hold front matter. It sits in "<file name>.meta".
    meta_path = path.with_name(path.name + ".meta")
    if not meta_path.exists():
        raise ValueError(f"needs a metadata file called {meta_path.name}")
    metadata, _ = parse_front_matter(meta_path.read_text(encoding="utf-8-sig"))
    return metadata, html_to_text(path) if suffix == ".html" else pdf_to_text(path)


def load_document(path: Path) -> Document:
    """Read one file. Every error names the file that caused it."""
    try:
        metadata, body = read_file(path)
        if metadata["source"] != path.name:
            raise ValueError(f"source says {metadata['source']!r}, not the file name")
        if metadata["access_level"] not in ACCESS_LEVELS:
            raise ValueError(f"access_level must be one of {ACCESS_LEVELS}")
        last_updated = date.fromisoformat(metadata["last_updated"]).isoformat()
        text = clean_text(body)
        if not text:
            raise ValueError("document has no text")
    except ValueError as error:
        raise ValueError(f"{path.name}: {error}") from error

    return Document(
        source=metadata["source"],
        doc_type=metadata["doc_type"],
        last_updated=last_updated,
        access_level=metadata["access_level"],
        text=text,
    )


def load_folder(folder: Path) -> list[Document]:
    """Load every supported file, in a fixed order."""
    if not folder.is_dir():
        raise ValueError(f"folder not found: {folder}")

    documents = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        if path.suffix.lower() in (".md", ".txt", ".html", ".pdf"):
            documents.append(load_document(path))
        elif path.suffix.lower() != ".meta":
            print(f"  skipped (unsupported type): {path.name}")

    if not documents:
        raise ValueError(f"no documents found in {folder}")
    sources = [d.source for d in documents]
    duplicates = sorted({s for s in sources if sources.count(s) > 1})
    if duplicates:
        raise ValueError(f"same file name used twice: {duplicates}")
    return documents


def save_cleaned(documents: list[Document], folder: Path) -> None:
    """Save the cleaned text, so you can see what the chunker really saw."""
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.cleaned.txt"):
        old.unlink()
    for doc in documents:
        (folder / f"{doc.source}.cleaned.txt").write_text(doc.text, encoding="utf-8")