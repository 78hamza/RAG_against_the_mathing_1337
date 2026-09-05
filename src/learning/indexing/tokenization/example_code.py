import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, util

# 1. Sample Document Corpus
documents = [
    "BM25 tokenization relies on exact keyword matching, token filtering, and stemming.",
    "Dense vector search captures deep semantic meaning using neural network embedding models.",
    "Hybrid RAG combines BM25 and vector search to get both precise keywords and conceptual context."
]

# 2. BM25 Setup: Custom Tokenization
def bm25_tokenizer(text):
    # Simple lowercase normalization, stripping punctuation, and whitespace splitting
    # For Production, use advanced tokenizers like SpaCy or NLTK
    clean_text = text.lower().replace(".", "").replace(",", "")
    return clean_text.split()

# Build the BM25 Index
tokenized_corpus = [bm25_tokenizer(doc) for doc in documents]
bm25 = BM25Okapi(tokenized_corpus)

# 3. Dense Vector Setup
# Loading a lightweight embedding model
bi_encoder = SentenceTransformer('all-MiniLM-L6-v2')
doc_embeddings = bi_encoder.encode(documents, convert_to_tensor=True)

# 4. Hybrid Search Engine
def hybrid_search(query, alpha=0.5, top_k=2):
    # --- Step A: BM25 Lexical Score ---
    tokenized_query = bm25_tokenizer(query)
    bm25_scores = bm25.get_scores(tokenized_query)
    
    # Normalize BM25 scores between 0 and 1
    if np.max(bm25_scores) > 0:
        bm25_scores = bm25_scores / np.max(bm25_scores)
    
    # --- Step B: Vector Semantic Score ---
    query_embedding = bi_encoder.encode(query, convert_to_tensor=True)
    vector_scores = util.cos_sim(query_embedding, doc_embeddings)[0].cpu().numpy()
    
    # --- Step C: Reciprocal/Weighted Hybrid Fusion ---
    # alpha controls the balance: higher alpha leans toward semantic vector search
    hybrid_scores = (1 - alpha) * bm25_scores + alpha * vector_scores
    
    # Sort results
    top_indices = np.argsort(hybrid_scores)[::-1][:top_k]
    
    print(f"Query: '{query}'\n")
    for idx in top_indices:
        print(f"Score: {hybrid_scores[idx]:.4f} | Document: {documents[idx]}")

# 5. Execute a query targeting exact keywords
hybrid_search(query="How does BM25 tokenization work?", alpha=0.3)
