import pdfplumber
import pandas as pd

with pdfplumber.open("./VAT-Sources/9580_C26MGG_01012026.pdf") as pdf:
    table = pdf.pages[0].extract_table()
    df = pd.DataFrame(table[1:], columns=table[0])
    print(df.head())