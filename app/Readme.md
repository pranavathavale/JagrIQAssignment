Project Architecture
PDF → Parsing → Paragraphs → Chunking → Embeddings → FAISS + MongoDB

1. Read pdf using pdfplumber
2. Extract required metadata & detect citations page and paragraph
3. Chunk text using NLTK tokenizer
4. Generate embeddings using all-MiniLM-L6-v2
5. store in faiss vector and mongo

Search Flow 
User Query → BM25 Search + FAISS Search → Score Normalization → Weighted Fusion → Final Results

BM25 is used for exact keyword search
FAISS search is used for semantic search

FASTAPI exposed - SearchAPI 

Purpose of files
parser.py -> extract structured data from pdf
chunker.py -> convert data into manageable semantic chunks
text_to_vector_embeddings.py -> convert text into numeric vectors
vector_faiss.py -> Manage the faiss vector index
bm25.py -> build bm25 index for keyword search
bm25_service.py -> create and cache bm25 at app startup
database.py -> mongoDB layer
ingest.py -> End to end ingestion pipeline
search_service.py -> bm25 + semantic search service
config.py -> Store global constants
main.py -> application entry point

REQUIRED DEPENDENCIES TO RUN THE PROGRAM
fastapi
uvicorn
pymongo
pdfplumber
nltk (punkt & punkt_tab)
sentence-transformers
faiss-cpu
rank-bm25
python-multipart
numpy
regex
NOTE - REPLACE THE PDF FILES PATH IN CONFIG.PY TO APPROPRIATE PATH IN YOUR MACHINE
NOTE - PARSER_TEST.PY is added by me for testing not needed for app functionality.