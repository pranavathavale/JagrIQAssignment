from parser import split_paragraphs_with_pages, text_extraction_from_pdf
from chunker import chunk_text

pdf_path_radhika_agarwal = "/Users/pranavathavale/PycharmProjects/JagrIQAssignment/app/legal_test_files/Radhika_Agarwal_vs_Union_Of_India_on_27_February_2025.PDF"
pdf_path_sn_enterprise = "/Users/pranavathavale/PycharmProjects/JagrIQAssignment/app/legal_test_files/S_N_Enterprises_vs_Income_Tax_Officer_Ors_on_27_September_2022.PDF"

# result = parse_pdf_to_json(pdf_path_radhika_agarwal)
# result2 = parse_pdf_to_json(pdf_path_sn_enterprise)

full_text = text_extraction_from_pdf(pdf_path_radhika_agarwal)
paragraphs = split_paragraphs_with_pages(full_text)

chunks = chunk_text(paragraphs)
#
# print(json.dumps(result, indent=2, ensure_ascii=False))
# print(json.dumps(result2, indent=2, ensure_ascii=False))

print("Number of chunks:", len(chunks))

# 5. Print a few chunks to inspect
for i, c in enumerate(chunks[:10]):   # first 3 chunks
    print("\n--- Chunk", i+1, "---")
    print("Chunk ID:", c["chunk_id"])
    print("Paragraph:", c["case_paragraph_id"])
    print("Text Preview:", c["text"][:300], "...")