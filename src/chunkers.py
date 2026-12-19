import re
from collections import Counter
from dataclasses import dataclass
from typing import Callable

from src import config
from src.schemas import Chunk, Document

# A function that returns the (start, end) position of every token
GetOffsets = Callable[[str], list[tuple[int, int]]]
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")


@dataclass
class Section:
    path: list[str]   # ["Release Notes", "Version 2.0", "Improved"]
    start: int        # character position where the section begins
    text: str         # body, without the heading line


def split_sections(text: str) -> list[Section]:
    """Cut the text at every heading and remember each heading's parents."""
    sections = [Section(path=[], start=0, text="")]
    parents: list[tuple[int, str]] = []   # (level, title)
    in_code = False
    position = 0

    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
        # "# comment" inside a code block is not a heading
        match = None if in_code else HEADING.match(line.rstrip("\n"))

        if match:
            level, title = len(match.group(1)), match.group(2)
            # A new heading closes every heading at its level or deeper
            parents = [p for p in parents if p[0] < level] + [(level, title)]
            sections.append(Section([t for _, t in parents], position, ""))
        else:
            sections[-1].text += line
        position += len(line)

    return sections


def split_to_fit(text: str, max_tokens: int, get_offsets: GetOffsets,
                 separators: tuple[str, ...] = ("\n\n", "\n")) -> list[str]:
    """Split oversized text by paragraphs, then lines, then raw tokens."""
    offsets = get_offsets(text)
    if len(offsets) <= max_tokens:
        return [text]
    if not separators:
        return [text[offsets[i][0]:offsets[min(i + max_tokens, len(offsets)) - 1][1]]
                for i in range(0, len(offsets), max_tokens)]

    separator, *rest = separators
    pieces, current = [], ""
    for part in text.split(separator):
        joined = current + separator + part if current else part
        if len(get_offsets(joined)) <= max_tokens:
            current = joined           # still fits, keep filling
            continue
        if current:
            pieces.append(current)
        # The part starts a new piece, and is split further if it is too big
        *full, current = split_to_fit(part, max_tokens, get_offsets, tuple(rest))
        pieces.extend(full)
    if current:
        pieces.append(current)
    return [p for p in pieces if p.strip()]


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def make_chunk(doc: Document, strategy: str, place: str, number: int,
               text: str, path: list[str]) -> Chunk:
    """ID rule: source :: strategy :: place in the document :: number."""
    return Chunk(
        chunk_id=f"{doc.source}::{strategy}::{place}::{number}",
        text=text,
        section=" > ".join(path),
        strategy=strategy,
        source=doc.source,
        doc_type=doc.doc_type,
        last_updated=doc.last_updated,
        access_level=doc.access_level,
    )


def chunk_by_heading(doc: Document, get_offsets: GetOffsets) -> list[Chunk]:
    """One chunk per section. Oversized sections become several chunks."""
    chunks = []
    seen = Counter()
    for section in split_sections(doc.text):
        body = section.text.strip()
        if not body:
            continue   # a heading followed directly by a sub-heading

        # The heading path is embedded too, so it uses up part of the budget
        path_tokens = len(get_offsets(" > ".join(section.path)))
        budget = max(config.HEADING_MAX_TOKENS - path_tokens, 50)

        # The H1 is the same for the whole file, so leave it out of the ID
        place = "/".join(slugify(t) for t in section.path[1:]) or "intro"
        for piece in split_to_fit(body, budget, get_offsets):
            chunks.append(make_chunk(doc, "heading", place, seen[place],
                                     piece.strip(), section.path))
            seen[place] += 1
    return chunks


def chunk_fixed(doc: Document, get_offsets: GetOffsets) -> list[Chunk]:
    """Windows of N tokens. Each one repeats the end of the one before."""
    size, overlap = config.FIXED_SIZE_TOKENS, config.FIXED_OVERLAP_TOKENS
    if not 0 <= overlap < size:
        raise ValueError("overlap must be smaller than the chunk size")

    sections = split_sections(doc.text)
    offsets = get_offsets(doc.text)
    chunks = []
    for first in range(0, len(offsets), size - overlap):
        last = min(first + size, len(offsets)) - 1
        start, end = offsets[first][0], offsets[last][1]
        # Label the chunk with the section its first character sits in
        section = [s for s in sections if s.start <= start][-1]
        chunks.append(make_chunk(doc, "fixed", "window", len(chunks),
                                 doc.text[start:end], section.path))
        if last == len(offsets) - 1:
            break
    return chunks


CHUNKERS = {"heading": chunk_by_heading, "fixed": chunk_fixed}


def chunk_documents(documents: list[Document], strategy: str,
                    get_offsets: GetOffsets) -> list[Chunk]:
    chunks = [c for doc in documents for c in CHUNKERS[strategy](doc, get_offsets)]
    repeated = [i for i, n in Counter(c.chunk_id for c in chunks).items() if n > 1]
    if repeated:
        raise ValueError(f"duplicate chunk IDs: {repeated[:5]}")
    return chunks