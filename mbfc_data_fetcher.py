import requests
import pandas as pd

url = "https://political-bias-database.p.rapidapi.com/ASdata"
headers = {
    "x-rapidapi-host": "political-bias-database.p.rapidapi.com",
    "x-rapidapi-key": "d66ee77196mshcd2e4906c076642p113b6ejsn87426c04c214"  # Replace with your actual API key
}

response = requests.get(url, headers=headers)
data = response.json()

# Convert JSON to DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv("AS_domains.csv", index=False)
print("Saved to AS_domains.csv")