import csv
import pdfplumber

INPUT_PDF = "your_file.pdf"
OUTPUT_CSV = "pincodes.csv"

with pdfplumber.open(INPUT_PDF) as pdf, open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    header_written = False

    for page in pdf.pages:
        table = page.extract_table()
        if not table:
            continue
        for i, row in enumerate(table):
            cleaned = [cell.replace("\n", " ").strip() if cell else "" for cell in row]
            if not any(cleaned):
                continue
            # Skip repeated header rows on subsequent pages
            if i == 0 and header_written:
                continue
            writer.writerow(cleaned)
            header_written = True

print(f"Done! Saved {OUTPUT_CSV}")