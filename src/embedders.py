from sentence_transformers import SentenceTransformer

from src import config


class Embedder:
    def __init__(self, model_name: str = config.EMBEDDING_MODEL):
        self.model = SentenceTransformer(model_name)

    def get_offsets(self, text: str) -> list[tuple[int, int]]:
        """(start, end) character position of every token in the text."""
        return self.model.tokenizer(
            text, add_special_tokens=False,
            return_offsets_mapping=True, verbose=False,
        )["offset_mapping"]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(
            texts, batch_size=config.EMBED_BATCH_SIZE,
            normalize_embeddings=True, show_progress_bar=True,
        ).tolist()

    def embed_query(self, question: str) -> list[float]:
        """Same model as the documents, plus the prefix bge expects."""
        return self.model.encode(
            config.QUERY_PREFIX + question, normalize_embeddings=True,
        ).tolist()