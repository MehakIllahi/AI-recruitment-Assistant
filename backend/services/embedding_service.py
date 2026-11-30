from sentence_transformers import SentenceTransformer

_model = SentenceTransformer("all-MiniLM-L6-v2")


def get_embedding(text: str):
    """Return a plain-python-list embedding vector for a piece of text."""
    return _model.encode(text).tolist()


def create_embedding(text: str):
    """Alias kept for backward-compatibility with older call sites."""
    return get_embedding(text)
