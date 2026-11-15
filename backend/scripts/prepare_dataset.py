import os
import re
import json
import pyarrow.parquet as pq

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
BOOKS_DIR = os.path.join(DATA_DIR, "books")
METADATA_FILE = os.path.join(DATA_DIR, "metadata.json")

TARGET_MIN_WORDS = 10000
TARGET_COUNT = 1664

def extract_metadata(text, raw_id):
    # Extract title
    title_match = re.search(r"Title:\s*([^\r\n]+)", text)
    title = title_match.group(1).strip() if title_match else f"Book {raw_id}"
    
    # Extract author
    author_match = re.search(r"Author:\s*([^\r\n]+)", text)
    author = author_match.group(1).strip() if author_match else "Unknown"
    
    # Extract release date / language if present
    lang_match = re.search(r"Language:\s*([^\r\n]+)", text)
    language = lang_match.group(1).strip() if lang_match else "English"
    
    return title, author, language

def clean_gutenberg_text(text):
    """
    Remove Gutenberg header and footer to get genuine book content.
    """
    # Gutenberg start marker
    start_match = re.search(r"\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG EBOOK[^\*]*\*\*\*", text, re.IGNORECASE)
    if start_match:
        text = text[start_match.end():]
        
    # Gutenberg end marker
    end_match = re.search(r"\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG EBOOK", text, re.IGNORECASE)
    if end_match:
        text = text[:end_match.start()]
        
    return text.strip()

def process_parquets(parquet_files):
    os.makedirs(BOOKS_DIR, exist_ok=True)
    metadata = []
    
    book_counter = 0
    print(f"Starting extraction for minimum {TARGET_COUNT} books with >= {TARGET_MIN_WORDS} words...")

    for p_file in parquet_files:
        if not os.path.exists(p_file):
            print(f"Skipping {p_file} (not found)")
            continue
            
        print(f"Reading {p_file}...")
        table = pq.read_table(p_file)
        num_rows = len(table)
        print(f"Total rows in {p_file}: {num_rows}")
        
        for i in range(num_rows):
            raw_id = str(table['id'][i].as_py())
            raw_text = table['text'][i].as_py()
            if not raw_text:
                continue
                
            clean_text = clean_gutenberg_text(raw_text)
            words = clean_text.split()
            word_count = len(words)
            
            if word_count >= TARGET_MIN_WORDS:
                book_counter += 1
                doc_id = f"book_{book_counter:04d}"
                title, author, language = extract_metadata(raw_text, raw_id)
                
                # Save book file
                file_path = os.path.join(BOOKS_DIR, f"{doc_id}.txt")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(clean_text)
                    
                metadata.append({
                    "id": doc_id,
                    "gutenberg_id": raw_id,
                    "title": title,
                    "author": author,
                    "language": language,
                    "word_count": word_count,
                    "file": f"{doc_id}.txt"
                })
                
                if book_counter % 100 == 0 or book_counter == TARGET_COUNT:
                    print(f"Processed {book_counter}/{TARGET_COUNT} books... (Last: '{title}' - {word_count} words)")
                    
                if book_counter >= TARGET_COUNT:
                    break
                    
        if book_counter >= TARGET_COUNT:
            break
            
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
        
    print(f"\nSUCCESS: Extracted exactly {len(metadata)} books with >= {TARGET_MIN_WORDS} words!")
    print(f"Metadata saved to {METADATA_FILE}")

if __name__ == "__main__":
    parquets = ["/tmp/gutenberg_0000.parquet", "/tmp/gutenberg_0001.parquet"]
    process_parquets(parquets)
