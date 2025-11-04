import os
import gzip
import shutil

source_folder = r'c:\Politech\x-24-us-election\part_2'
output_folder = r'c:\Politech\extracted_csvs'

os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(source_folder):
    if filename.endswith('.csv.gz'):
        gz_path = os.path.join(source_folder, filename)
        csv_path = os.path.join(output_folder, filename.replace('.gz', ''))
        with gzip.open(gz_path, 'rb') as f_in, open(csv_path, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)

print("Extraction complete. CSVs saved to:", output_folder)