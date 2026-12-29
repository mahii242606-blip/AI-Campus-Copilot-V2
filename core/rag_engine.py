
import numpy as np
import pymupdf
import streamlit as st
import hashlib

from functools import lru_cache
from sentence_transformers import SentenceTransformer

# Optional FAISS backend
try:
    import faiss
    FAISS_AVAILABLE = True
except (ImportError, OSError):
    faiss = None
    FAISS_AVAILABLE = False


@lru_cache(maxsize=1)
def encoder():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )


class Index:

    def __init__(self, files):

        self.chunks = []
        self.index = None
        self.backend = "NumPy"

        for name, data in files:

            if len(data) > 20_000_000:
                raise ValueError(
                    "Each PDF must be under 20 MB."
                )

            with pymupdf.open(
                stream=data, filetype="pdf"
            ) as doc:

                if len(doc) > 100:
                    raise ValueError(
                        "Maximum 100 pages per PDF."
                    )

                for i, page in enumerate(doc):

                    words = page.get_text().split()

                    for start in range(0, len(words), 100):

                        self.chunks.append((
                            name,
                            i + 1,
                            " ".join(words[start:start + 130])
                        ))

                        if start + 130 >= len(words):
                            break

        if not self.chunks:
            raise ValueError(
                "No readable text. Scanned PDFs need OCR first."
            )

        if len(self.chunks) > 5000:
            raise ValueError(
                "Too many chunks; use smaller documents."
            )

        # Generate semantic embeddings
        self.vectors = np.asarray(
            encoder().encode(
                [c[2] for c in self.chunks],
                normalize_embeddings=True,
                batch_size=32,
                show_progress_bar=False
            ),
            dtype="float32"
        )

        # Prefer FAISS whenever available
        if FAISS_AVAILABLE:

            try:
                self.index = faiss.IndexFlatIP(
                    self.vectors.shape[1]
                )

                self.index.add(self.vectors)
                self.backend = "FAISS"

            except Exception:
                self.index = None
                self.backend = "NumPy"

    def search(self, question, k=5):

        q = np.asarray(
            encoder().encode(
                [question],
                normalize_embeddings=True
            ),
            dtype="float32"
        )

        k = min(k, len(self.chunks))

        # FAISS vector search
        if self.index is not None:

            scores, ids = self.index.search(q, k)

            scores = scores[0]
            ids = ids[0]

        # NumPy semantic similarity fallback
        else:

            similarities = self.vectors @ q[0]

            ids = np.argsort(similarities)[::-1][:k]

            scores = similarities[ids]

        return [
            self.chunks[i]
            for score, i in zip(scores, ids)
            if i >= 0 and score >= 0.25
        ]


def render(run, key, model, lang):

    st.caption(
        "Semantic RAG powered by Sentence Transformers"
    )

    files = st.file_uploader(
        "Upload text-based academic PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    sig = tuple(
        (
            f.name,
            hashlib.sha256(f.getvalue()).hexdigest()
        )
        for f in files
    )

    if sig != st.session_state.signature:

        st.session_state.index = None
        st.session_state.signature = sig

    if st.button("Build knowledge index"):

        try:

            if not files or len(files) > 5:
                raise ValueError("Upload 1–5 PDFs.")

            with st.spinner("Indexing documents..."):

                st.session_state.index = Index([
                    (f.name, f.getvalue())
                    for f in files
                ])

        except Exception as e:
            st.error(str(e))

    idx = st.session_state.index

    if idx:

        st.success(
            f"{len(idx.chunks)} searchable chunks ready"
        )

        st.info(
            f"Active vector search engine: {idx.backend}"
        )

    q = st.text_input(
        "Question about your documents"
    )

    if st.button("Search and answer"):

        if not idx or not q.strip():

            st.warning(
                "Build the index and enter a question."
            )

        else:

            try:
                hits = idx.search(q)

            except Exception:
                st.error(
                    "Retrieval failed. Check model availability."
                )
                hits = []

            if not hits:

                st.warning("No relevant evidence found.")

            else:

                context = "\n\n".join(
                    f"[Source {i + 1}: {n}, page {p}] {t}"
                    for i, (n, p, t) in enumerate(hits)
                )

                run(
                    "Answer only from the reference data. "
                    "Cite source numbers. "
                    "If insufficient, say so.\n"
                    f"Language: {lang}\n"
                    f"Question: {q}\n"
                    f"Reference data:\n{context}"
                )

                with st.expander("Retrieved evidence"):
                    st.text(context)
