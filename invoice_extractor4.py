import pdfplumber
import pandas as pd

# with pdfplumber.open("./VAT-Sources/1C25TAA_00012156.pdf") as pdf:
with pdfplumber.open("./VAT-Sources/9580_C26MGG_01012026.pdf") as pdf:
    # Select page
    first_page = pdf.pages[0]
    # print(first_page.chars[0])
    # Extract text
    # text = first_page.extract_text()
    # print("-------------------------- Text --------------------------")
    # print(text)

    # Extract table
    print("-------------------------- Table --------------------------")
    # tables = first_page.extract_tables()
    # for table in tables:
    # print(table)

    results = first_page.extract_tables({
    'vertical_strategy': 'text',
    'horizontal_strategy': 'text',
    'intersection_x_tolerance': 10,
    'intersection_y_tolerance': 10,
    })
    for table in results:
        df = pd.DataFrame(table[1:], columns=table[0])
        print(df)

