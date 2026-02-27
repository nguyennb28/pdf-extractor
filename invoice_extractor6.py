import pdfplumber
import json
import os
from pathlib import Path

def process_vietnamese_invoice(pdf_path, output_json_path):
    """
    Reads a single Vietnamese PDF invoice, extracts text and tables,
    and saves the output as a JSON file.
    """
    invoice_data = {"file_name": os.path.basename(pdf_path), "document_content": []}

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # Extract and clean tables
                tables = page.extract_tables()
                page_tables = []
                for table in tables:
                    if not table or len(table) < 2:
                        continue
                    cleaned_table = [
                        [
                            "" if cell is None else cell.replace("\n", " ").strip()
                            for cell in row
                        ]
                        for row in table
                    ]

                    headers = cleaned_table[0]
                    kv_table = []
                    for row in cleaned_table[1:]:
                        row_dict = {}
                        for i, header in enumerate(headers):
                            key = header if header else f"Column_{i + 1}"
                            val = row[i] if i < len(row) else ""
                            row_dict[key] = val
                        kv_table.append(row_dict)
                    page_tables.append(kv_table)

                # Append page data
                invoice_data["document_content"].append(
                    {
                        "page_number": page_num + 1,
                        "tables": page_tables,
                    }
                )

        # Save to JSON, preserving Vietnamese characters
        with open(output_json_path, "w", encoding="utf-8") as json_file:
            json.dump(invoice_data, json_file, ensure_ascii=False, indent=4)

    except Exception as e:
        print(f"  -> Error processing '{os.path.basename(pdf_path)}': {e}")


def batch_process_folder(input_folder, output_folder):
    """
    Scans a folder for PDFs, counts them, and processes each into a JSON file.
    """
    # 1. Set up directories
    input_dir = Path(input_folder)
    output_dir = Path(output_folder)

    # Check if input directory exists
    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Error: The input folder '{input_folder}' does not exist.")
        return

    # Create the output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # 2. Find and count PDF files (case-insensitive for .pdf and .PDF)
    pdf_files = [
        f for f in input_dir.iterdir() if f.is_file() and f.suffix.lower() == ".pdf"
    ]
    total_files = len(pdf_files)

    # 3. Output the count and handle the empty state
    if total_files == 0:
        print(
            f"No PDF files found in '{input_folder}'. Please add some files and try again."
        )
        return

    print(
        f"Found {total_files} PDF file(s) in '{input_folder}'.\nStarting batch processing...\n"
    )
    print("-" * 40)

    # 4. Iterate and process each file
    for index, pdf_path in enumerate(pdf_files, start=1):
        print(f"[{index}/{total_files}] Processing: {pdf_path.name}...")

        # Dynamically create the output JSON filename (e.g., invoice1.pdf -> invoice1.json)
        json_filename = f"{pdf_path.stem}.json"
        output_json_path = output_dir / json_filename

        process_vietnamese_invoice(str(pdf_path), str(output_json_path))

    print("-" * 40)
    print(f"Batch processing complete! All JSON files are saved in '{output_folder}'.")


# ==========================================
# Example Usage
# ==========================================
if __name__ == "__main__":
    # Define your folders here
    INPUT_FOLDER = "./VAT-Sources"  # Put your PDF files in this folder
    OUTPUT_FOLDER = "./second_invoices_out"  # JSON files will be saved here

    batch_process_folder(INPUT_FOLDER, OUTPUT_FOLDER)
