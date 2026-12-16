# RAG Ingestion and HNSW — Quick Reference

## Why we selected HNSW

Our enterprise RAG application requires continuous document ingestion, high-dimensional embeddings, low-latency retrieval and high recall.

- Unlike IVF, HNSW does not require centroid training or retraining when the data distribution changes.
- Compared with LSH, HNSW generally offers a strong recall–latency trade-off for semantic retrieval.
- Qdrant natively supports HNSW and allows tuning through `m`, `ef_construct` and `hnsw_ef`.

HNSW is not universally superior; the choice depends on workload and benchmarks.

## Major vector search algorithms and techniques

| Algorithm | Full form / name | Approach |
|---|---|---|
| Flat | Brute-force search | Exhaustive vector comparison |
| HNSW | Hierarchical Navigable Small World | Graph-based |
| IVF | Inverted File Index | Cluster-based |
| PQ | Product Quantization | Vector compression |
| IVF-PQ | Inverted File + Product Quantization | Clustering and compression |
| LSH | Locality Sensitive Hashing | Hash-based |
| Annoy | Approximate Nearest Neighbors Oh Yeah | Tree-based |
| DiskANN | Disk-based Approximate Nearest Neighbor | Disk-oriented graph-based |

## IVF — Cluster-based approach

Groups vectors into clusters using trained centroids. During retrieval, searches selected nearby clusters.

IVF is a good choice for large, relatively stable datasets, especially when combined with quantization.

**Limitations:**
- Requires initial centroid training.
- Significant changes in data distribution may require retraining.
- Relevant vectors may be missed in unsearched clusters.
- Requires tuning `nlist` (number of clusters) and `nprobe` (clusters searched).

## LSH — Hash-based approach

Uses locality-sensitive hash functions to place similar vectors into potentially matching buckets.

**Limitations:**
- Similar vectors may fall into different buckets, reducing recall.
- Multiple hash tables or multi-probe search may increase memory or computation costs.
- Requires tuning to achieve a suitable recall–latency balance.

## Qdrant supported indexing and search methods

| Method | Purpose | Default behavior |
|---|---|---|
| Brute-force | Exact dense vector search | Automatically used when appropriate |
| HNSW | Approximate dense vector search | Automatically built for eligible segments |
| Sparse inverted index | Sparse vector search | Used for configured sparse vectors |
| Payload index | Metadata filtering | Requires configuration |
| Full-text index | Text-based filtering | Requires configuration |
| ACORN | Improves filtered HNSW search | Optional search configuration |

IVF and LSH are not native Qdrant dense indexing options. PQ is a compression technique, not a standalone Qdrant graph index.

## RAG ingestion with HNSW

HNSW is a hierarchical graph-based Approximate Nearest Neighbor (ANN) algorithm used by Qdrant for efficient dense vector search. It navigates graph connections instead of normally comparing every vector.

```text
Document → Parsing → Chunking → Embedding generation
    → Store vectors and metadata in Qdrant
    → Background HNSW index construction (eligible segments)
```

- All indexed vectors belong to Layer 0; higher layers contain randomly selected subsets.
- Graph connections are selected using similarity and neighbor diversity.
- `ef_construct` controls construction search breadth; `m` controls graph connectivity.
- `hnsw_ef` controls retrieval search breadth.

## Notes — When does indexing happen?

- Qdrant does not necessarily build HNSW immediately after insertion.
- Small segments can use brute-force search instead of HNSW.
- Once a segment crosses `indexing_threshold`, the background optimizer can build its HNSW index.
- Indexing eligibility is determined at the **segment level**, not the collection level.
- Qdrant manages segment creation, merging and optimization automatically.

**Example:** Assume 768-dimensional Float32 embeddings (3 KiB per vector), a 10,000 KB threshold and one dense vector per point.

| Segment | Vectors | Vector data | Example status after optimization |
|---|---:|---:|---|
| 1 | 4,000 | 12,000 KB | HNSW indexed |
| 2 | 4,000 | 12,000 KB | HNSW indexed |
| 3 | 2,000 | 6,000 KB | Plain search |
| Total | 10,000 | 30,000 KB | 8,000 indexed vectors |

Approximately 3,334 vectors per segment cross this threshold. The actual count depends on dimensions, datatype and configuration.

## indexing_threshold vs full_scan_threshold

| Feature | `indexing_threshold` | `full_scan_threshold` |
|---|---|---|
| Stage | Ingestion | Retrieval |
| Responsibility | When to build HNSW | When to prefer full scan over HNSW |
| Unit | KB (1024 bytes) | KB (1024 bytes) |
| Example setting | 10,000 | 10,000 |
| Managed by | Background optimizer | Query planner |

Even if HNSW exists, Qdrant may prefer brute-force search when a filter matches very few vectors.

## Default configuration values

| Parameter | Common default / setting | Stage | Purpose |
|---|---|---|---|
| `indexing_threshold` | 10,000 KB (version-dependent) | Ingestion | HNSW indexing eligibility |
| `m` | 16 | Ingestion | Graph connectivity |
| `ef_construct` | 100 | Ingestion | Construction search breadth |
| `hnsw_ef` | Inherits `ef_construct` (normally 100) | Retrieval | Retrieval search breadth |
| `full_scan_threshold` | 10,000 KB | Retrieval | Full-scan preference |
| `default_segment_number` | 0 (automatic) | Storage | Automatic target segment count |

Defaults may vary by Qdrant version and deployment. Verify the actual collection configuration using `client.get_collection(collection_name)`.

## Quick reference notes

| Parameter | Responsibility |
|---|---|
| `indexing_threshold` | When to build HNSW |
| `full_scan_threshold` | When to prefer full scan |
| `m` | Graph connectivity |
| `ef_construct` | Candidate exploration during index construction |
| `hnsw_ef` | Candidate exploration during retrieval |
| `limit` | Maximum number of results requested |
| `exact=True` | Request exact search |

**Remember:** `ef_construct=100` does not mean exactly 100 vectors are examined. It controls the retained candidate list during construction search. HNSW may examine more vectors.

## Official references

- [Qdrant indexing](https://qdrant.tech/documentation/manage-data/indexing/)
- [Qdrant optimizer](https://qdrant.tech/documentation/operations/optimizer/)
- [Qdrant configuration](https://qdrant.tech/documentation/ops-configuration/configuration/)


###########################################################################################################

# Dense Search

Dense search retrieves chunks based on their semantic meaning rather than exact keyword matching.

Cosine similarity is a commonly used similarity metric for semantic RAG, but it is not a mandatory default in Qdrant.

The similarity metric is configured during collection creation. Qdrant stores this configuration and uses it during both index construction and retrieval.

Therefore, we do not need to explicitly pass cosine similarity during retrieval.

## How Qdrant Identifies Similar Vectors

Qdrant uses a search algorithm to discover candidate vectors and a similarity metric to score them.

| Component | Responsibility |
|---|---|
| HNSW | Efficiently discovers promising candidate vectors |
| Cosine similarity | Measures similarity between vectors |
| `hnsw_ef` | Controls search exploration breadth |
| `limit` | Controls the maximum number of results returned |

For smaller segments, Qdrant may use brute-force search instead of HNSW.

## Similarity Metrics Supported by Qdrant

| Metric | Measures | Best score | Common use case |
|---|---|---|---|
| Cosine similarity | Vector direction | Higher | RAG, semantic search |
| Dot product | Vector direction and magnitude | Higher | Recommendation systems |
| Euclidean distance (L2) | Straight-line distance between vectors | Lower | Spatial data, image retrieval |
| Manhattan distance (L1) | Sum of absolute coordinate differences | Lower | Numerical and tabular data |

**Why cosine similarity?** It measures vector alignment independently of magnitude, making it suitable for many semantic search applications. However, the metric should be selected based on the embedding model's recommendation and retrieval evaluation results.

## Quick Reference

| Parameter | Responsibility | Configured during |
|---|---|---|
| `distance=COSINE` | Defines how vector similarity is calculated | Collection creation |
| `m` | Controls HNSW graph connectivity | Index configuration |
| `ef_construct` | Controls exploration breadth during graph construction | Index configuration |
| `hnsw_ef` | Controls exploration breadth during search | Retrieval |
| `limit` | Maximum number of results to return | Retrieval |
| `score_threshold` | Excludes results that do not meet the required similarity or distance threshold | Retrieval |
| `query_filter` | Filters vectors based on metadata | Retrieval |

**Remember:**

- **HNSW** — How to efficiently find candidate vectors.
- **Cosine similarity** — How to measure vector similarity.
- **`hnsw_ef`** — How extensively to explore the graph.
- **`limit`** — How many results to return.
- **`score_threshold`** — What minimum similarity is acceptable when using cosine similarity.

###########################################################################################################
# Sparse Search and Hybrid Search in Qdrant

## Note: Hybrid Search

To implement hybrid search, generate both dense and sparse vectors during RAG ingestion. Qdrant supports storing both as named vectors in the same collection and under the same point ID. Two separate collections are not required.

- **Dense search:** Uses a neural embedding model to generate dense vectors, HNSW to discover candidates, and a similarity metric such as cosine similarity to score vectors. Small segments may use plain search instead of HNSW.
- **Sparse search:** Can use a lexical algorithm such as BM25, a mathematical ranking function based on term frequency, term rarity and document length. Qdrant uses an inverted index for sparse vector search.

## Sparse Search

Sparse search retrieves relevant document chunks based on matching terms and their importance when using lexical algorithms such as BM25.

Unlike dense search, which focuses on semantic meaning, BM25 focuses on keyword relevance.

Sparse search is particularly useful for product IDs, purchase order numbers, error codes, technical terms and domain-specific keywords.

Qdrant supports sparse vectors generated using statistical algorithms such as BM25 as well as neural embedding models such as SPLADE. BM25 does not require a trained neural embedding model.

## Sparse Search — Ingestion

BM25 encoding processes each chunk through tokenization, text normalization, term mapping and term weighting.

Example chunk: `Emergency purchase orders require approval.`

| Term | Index | Weight |
|---|---:|---:|
| Emergency | 101 | 1.2 |
| Purchase | 102 | 1.5 |
| Order | 103 | 1.5 |
| Require | 104 | 1.1 |
| Approval | 105 | 1.8 |

The resulting sparse vector contains indices and values:

```python
indices = [101, 102, 103, 104, 105]
values = [1.2, 1.5, 1.5, 1.1, 1.8]
```

The indices and weights are illustrative, not actual BM25 output.

Qdrant stores the sparse vector and the original chunk text in a point, with the text stored in its payload. It maintains an inverted index mapping term indices to points and their weights.

Unlike dense search, sparse search does not require configuring a fixed vector size, cosine similarity or HNSW parameters.

Qdrant's sparse vector search is exact rather than approximate. Newly inserted sparse vectors are added to the mutable sparse index without waiting for HNSW graph construction.

## Sparse Search — Retrieval

1. Convert the user question into a sparse query vector using the same BM25 encoder and text processing configuration used during ingestion.
2. Qdrant looks up matching query term indices in the inverted index to identify candidate chunks.
3. Qdrant calculates sparse dot product scores using matching indices, including collection-level IDF weighting when `Modifier.IDF` is enabled.
4. Qdrant ranks the matching chunks by score and returns up to the requested `limit`.

No HNSW traversal or cosine similarity is involved in sparse vector retrieval.

## RRF — Reciprocal Rank Fusion

RRF is an algorithm used to combine dense and sparse search results into a single ranked list.

Dense search uses semantic similarity, whereas BM25 sparse search uses keyword relevance. Their scores operate on different scales and are not directly comparable without calibration or normalization.

RRF solves this problem by considering the rank (position) of each chunk rather than its original similarity score.

### RRF Formula

$$
RRF(d)=\sum_{i=1}^{n}\frac{1}{k+rank_i(d)}
$$

- `d`: Document chunk.
- `n`: Number of search result lists.
- `k`: Ranking constant that controls the influence of rank positions.
- `rank_i(d)`: Position of the chunk in result list `i`.

A missing chunk contributes zero for that result list. Contributions for the same point ID are added, and unique chunks are sorted by their combined RRF scores.

Qdrant's default RRF convention uses `k=2` and zero-based ranks. For example, a chunk ranked first in dense search and second in sparse search receives:

$$
RRF(d)=\frac{1}{2+0}+\frac{1}{2+1}=0.8333
$$

RRF combines rankings; it does not independently evaluate the relevance of chunk content. A reranker can be applied afterward to improve relevance.

##########################################################################################################

# Reranking and Encoder Types in RAG

## Reranking

Reranking improves the relevance of retrieved chunks by evaluating each chunk against the user question and reordering the results based on relevance scores.

BGE Reranker V2 M3 uses a **cross-encoder architecture**, allowing the question and chunk to interact inside a transformer model.

## How Reranking Works Behind the Scenes

### Step 1 — Tokenization

The tokenizer combines the question and chunk into a single input sequence and converts the tokens into numerical token IDs.

### Step 2 — Token Embeddings

Each token ID is converted into an internal embedding vector using the model's learned embedding layer. Positional information is incorporated to represent token order.

**Important:** These internal embeddings are not stored in Qdrant. They are generated temporarily during reranking inference.

### Step 3 — Self-Attention

Because the question and chunk are processed together, self-attention captures contextual relationships between question tokens and chunk tokens.

### Step 4 — Transformer Encoder Layers

The combined sequence passes through multiple transformer encoder layers. Each layer refines the contextual representations using multi-head self-attention and feed-forward networks.

### Step 5 — Relevance Score Generation

For BGE Reranker V2 M3, the final representation associated with the first special token is passed to a classification head, which generates a raw relevance score called a **logit**.

The logit can optionally be normalized to a score between 0 and 1 using the sigmoid function. This is not necessarily a calibrated probability of relevance.

### Step 6 — Rank All Chunks

The same process is performed for every question-chunk pair, typically using batch inference. Chunks are sorted by relevance score, filtered using a calibrated threshold, and limited to the top-K results.

---

## Encoder Types

1. **Bi-Encoder:** Independent encoding.
2. **Cross-Encoder:** Joint encoding.
3. **Late Interaction Encoder:** Independent encoding with token-level interaction during scoring.

### Bi-Encoder (Dual Encoder)

A bi-encoder processes the user question and document chunk independently, typically generating one embedding vector for each input.

**How it works:** During ingestion, document chunks are converted into vectors and stored in Qdrant. During retrieval, the user question is converted into a vector and compared against the stored vectors using a similarity metric such as cosine similarity.

**Primary usage:** Initial dense retrieval.

**Example models:** IBM Granite Embedding, BGE Large, E5, Sentence-BERT.

### Cross-Encoder

A cross-encoder processes the user question and document chunk together. Joint self-attention captures contextual relationships between their tokens, and a scoring head generates a relevance score.

Document embeddings do not need to be precomputed or stored for this reranking operation.

**Primary usage:** Reranking retrieved chunks.

**Example models:** BGE Reranker V2 M3, MS MARCO MiniLM Cross-Encoder.

### Late Interaction Encoder

Late interaction combines independent encoding with fine-grained token-level similarity scoring.

Instead of generating a single vector for the entire chunk, it generates multiple vectors representing individual tokens. The question and document are encoded independently, but their token vectors interact during relevance scoring, commonly using MaxSim.

Document token vectors can be precomputed and stored during ingestion.

**Primary usage:** Advanced retrieval and reranking.

**Example models:** ColBERT, ColBERTv2, BGE-M3 multi-vector mode.

## Quick Reference

| Feature | Bi-Encoder | Cross-Encoder | Late Interaction |
|---|---|---|---|
| Encoding | Independent | Joint | Independent |
| Output | Single vector per input | Relevance score | Multiple vectors per input |
| Interaction | Document-level similarity | Joint contextual attention | Token-level similarity |
| Scoring | Cosine / Dot product | Learned scoring head | MaxSim |
| Precomputed document vectors | Yes | Not required | Yes |
| Primary usage | Initial retrieval | Reranking | Retrieval / Reranking |

##########################################################################################################