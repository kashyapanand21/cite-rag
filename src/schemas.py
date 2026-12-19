from dataclasses import dataclass

@dataclass(frozen=True)
class Document:
    source: str
    doc_type: str
    last_updated: str   
    access_level: str   
    text: str

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    text: str           
    section: str        
    strategy: str       
    source: str
    doc_type: str
    last_updated: str
    access_level: str

    @property
    def index_text(self) -> str:
        """The text that gets embedded and keyword-indexed."""
        if self.strategy == "heading" and self.section:
            return f"{self.section}\n\n{self.text}"
        return self.text