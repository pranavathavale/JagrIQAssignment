import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
from typing import List, Dict
def sentence_tokenize(text):
    return nltk.sent_tokenize(text)


def chunk_text(paragraphs: List[dict], MIN_TOKENS = 200, MAX_TOKENS = 400) -> List[Dict]:
    chunks = []
    chunk_id = 0
    for paragraph in paragraphs:
        sentences = sentence_tokenize(paragraph["text"])
        cur = []
        cur_len = 0
        for sentence in sentences:
            words = len(sentence.split())
            if cur_len + words > MAX_TOKENS and cur:
                if cur_len >= MIN_TOKENS:
                    chunk_id += 1
                    chunks.append({
                        "chunk_id": f"{paragraph['id']}_c{chunk_id}",
                        "case_paragraph_id": paragraph["id"],
                        "text": " ".join(cur)
                    })
                    cur = [sentence]
                    cur_len = words
                else:
                    # Too small -> keep adding sentences even if > MAX_TOKENS
                    cur.append(sentence)
                    cur_len += words

            else:
                # Add normally
                cur.append(sentence)
                cur_len += words
        if cur:
            chunk_id += 1
            chunks.append({
                "chunk_id": f"p{paragraph['id']}_c{chunk_id}",
                "case_paragraph_id": paragraph["id"],
                "text": " ".join(cur)
            })
    return chunks