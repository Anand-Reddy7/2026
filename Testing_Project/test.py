
from langchain import RecursiveCharecterTextSplitter
# RAG Ingestion

embedding_model = "text-embedding-v3-small"

# Load the Documenet
with open("troubleshoot.md", "r") as read_file:
    data = read_file.read()

# pre-processing
processed_data = pre_processing(data)

# Chunking
chunks = RecursiveCharecterTextSplitter.split(
    chunk_size = 400,
    overlap = 100,
    data = processed_data
)

# Embedding
for chunk in chunks:
    embedding.embade()



# upsert into vector DB