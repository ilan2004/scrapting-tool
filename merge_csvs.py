import csv
import pandas as pd

# All spa CSV files to process
all_spa_files = ['wayanad_spas.csv', 'idukki_spas.csv', 'malappuram_spas.csv']
out_file = 'all_spas_no_website.csv'

with open(out_file, 'w', newline='', encoding='utf-8') as f_out:
    writer = None
    for file in all_spa_files:
        try:
            with open(file, 'r', encoding='utf-8') as f_in:
                reader = csv.DictReader(f_in)
                if writer is None:
                    writer = csv.DictWriter(f_out, fieldnames=reader.fieldnames)
                    writer.writeheader()
                for row in reader:
                    if not row['website'].strip():
                        writer.writerow(row)
        except Exception as e:
            pass

# Also export as Excel
pd.read_csv(out_file).to_excel('all_spas_no_website.xlsx', index=False)
print("Done! Exported to all_spas_no_website.csv and all_spas_no_website.xlsx")
