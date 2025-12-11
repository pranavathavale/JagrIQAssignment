import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "legaltech")
FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "./faiss_index.bin")
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

PDF_FILES = [
    "/Users/pranavathavale/PycharmProjects/JagrIQAssignment/app/legal_test_files/Radhika_Agarwal_vs_Union_Of_India_on_27_February_2025.PDF",
    "/Users/pranavathavale/PycharmProjects/JagrIQAssignment/app/legal_test_files/S_N_Enterprises_vs_Income_Tax_Officer_Ors_on_27_September_2022.PDF"
]
