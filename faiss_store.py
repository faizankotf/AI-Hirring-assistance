import faiss
import numpy as np
import os
import pickle

# GLOBALS
index = None
id_map = []

FAISS_PATH = "data/faiss.index"
ID_MAP_PATH = "data/id_map.pkl"


# -------------------------
# NORMALIZATION
# -------------------------
def normalize(vectors):
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return vectors / norms


# -------------------------
# BUILD INDEX (FULL REBUILD)
# -------------------------
def build_index(vectors, ids):
    global index, id_map

    if len(vectors) == 0:
        print("⚠️ No vectors provided. Skipping FAISS build.")
        return

    vectors = np.array(vectors).astype("float32")
    vectors = normalize(vectors)

    dim = vectors.shape[1]

    index = faiss.IndexFlatIP(dim)
    index.add(vectors)

    # IMPORTANT FIX: copy list
    id_map = list(ids)

    os.makedirs("data", exist_ok=True)

    # save index
    faiss.write_index(index, FAISS_PATH)

    # save id map
    with open(ID_MAP_PATH, "wb") as f:
        pickle.dump(id_map, f)

    print(f"✅ FAISS built with {index.ntotal} vectors")


# -------------------------
# LOAD INDEX (SAFE)
# -------------------------
def load_index():
    global index, id_map

    # load FAISS index
    if os.path.exists(FAISS_PATH):
        try:
            index = faiss.read_index(FAISS_PATH)
        except Exception as e:
            print(f"❌ FAISS load error: {e}")
            index = None
    else:
        index = None

    # load ID MAP (SAFE)
    if os.path.exists(ID_MAP_PATH) and os.path.getsize(ID_MAP_PATH) > 0:
        try:
            with open(ID_MAP_PATH, "rb") as f:
                id_map = pickle.load(f)
        except Exception as e:
            print(f"⚠️ id_map corrupted: {e}")
            id_map = []
    else:
        id_map = []

    if index is not None:
        print(f"✅ FAISS loaded ({index.ntotal} vectors)")
    else:
        print("⚠️ No FAISS index found")


# -------------------------
# SEARCH
# -------------------------
def search_index(query_vec, top_k=5):
    global index, id_map

    if index is None:
        load_index()

    if index is None or len(id_map) == 0:
        print("⚠️ FAISS not ready")
        return [], []

    query_vec = np.array([query_vec]).astype("float32")
    query_vec = normalize(query_vec)

    scores, indices = index.search(query_vec, top_k)

    final_scores = []
    final_ids = []

    for score, idx in zip(scores[0], indices[0]):

        # skip invalid
        if idx == -1:
            continue

        if 0 <= idx < len(id_map):
            final_scores.append(float(score))
            final_ids.append(id_map[idx])

    return final_scores, final_ids


# -------------------------
# RESET FAISS
# -------------------------
def reset_faiss():
    global index, id_map

    index = None
    id_map = []

    if os.path.exists(FAISS_PATH):
        os.remove(FAISS_PATH)

    if os.path.exists(ID_MAP_PATH):
        os.remove(ID_MAP_PATH)

    print("🧹 FAISS reset complete")