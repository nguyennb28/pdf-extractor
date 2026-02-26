import pdfplumber
import json
import os

def process_vietnamese_invoice(pdf_path, output_json_path):
    """
    Reads a Vietnamese PDF invoice, extracts text and tables, 
    and saves the output as a JSON file.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: The file '{pdf_path}' does not exist.")
        return

    invoice_data = {
        "file_name": os.path.basename(pdf_path),
        "document_content": []
    }

    try:
        # Open the PDF using pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                
                # 1. Extract plain text
                # We use layout=True to attempt to preserve visual spacing
                raw_text = page.extract_text(layout=True)
                
                # 2. Extract tables
                # pdfplumber looks for visual lines to build the table grid
                tables = page.extract_tables()
                
                # Clean up the tables (replace None with empty strings)
                cleaned_tables = []
                for table in tables:
                    cleaned_table = [
                        ["" if cell is None else cell.replace('\n', ' ').strip() for cell in row]
                        for row in table
                    ]
                    cleaned_tables.append(cleaned_table)

                # Append page data to our main structure
                invoice_data["document_content"].append({
                    "page_number": page_num + 1,
                    "text": raw_text.strip() if raw_text else "",
                    "tables": cleaned_tables
                })

        # Output to JSON
        # ensure_ascii=False is crucial for preserving Vietnamese characters (e.g., ễ, ặ, ồ)
        with open(output_json_path, 'w', encoding='utf-8') as json_file:
            json.dump(invoice_data, json_file, ensure_ascii=False, indent=4)
            
        print(f"Success! Data extracted and saved to '{output_json_path}'")

    except Exception as e:
        print(f"An error occurred while processing the PDF: {e}")

# ==========================================
# Example Usage
# ==========================================
if __name__ == "__main__":
    # Replace these paths with your actual file paths
    input_pdf = "./VAT-Sources/1_007_K26TAE_496_10057.pdf" 
    output_json = "invoice_data.json"
    
    process_vietnamese_invoice(input_pdf, output_json)
