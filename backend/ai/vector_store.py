import faiss
import numpy as np

dimension = 384

index = faiss.IndexFlatL2(dimension)

candidate_ids = []


def add_candidate(candidate_id, embedding):

    vector = np.array(
        [embedding],
        dtype="float32"
    )

    index.add(vector)

    candidate_ids.append(candidate_id)


def search(query_embedding, k=5):

    if index.ntotal == 0:

        return [], []

    k = min(k, index.ntotal)

    vector = np.array(
        [query_embedding],
        dtype="float32"
    )

    distances, indices = index.search(vector, k)

    return distances.tolist(), indices.tolist()