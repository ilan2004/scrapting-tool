import csv
import sys

def filter_no_website(input_file, output_file):
    count = 0
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        
        with open(output_file, 'w', newline='', encoding='utf-8') as out_f:
            writer = csv.DictWriter(out_f, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in reader:
                # Website is the key for filtering
                if not row['website'] or row['website'].strip() == "":
                    writer.writerow(row)
                    count += 1
    
    print(f"Filtered {count} businesses without websites.")
    return count

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python filter_website_leads.py input.csv output.csv")
    else:
        filter_no_website(sys.argv[1], sys.argv[2])
