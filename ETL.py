#Importing Necessary Library
import pandas as pd
import numpy as np
import datetime as dt

#Read the file
df=pd.read_csv(r'C:/Users/nayak\Desktop/Internship projects/Project_1/Clean_Sales.csv')
print(df)

#To Datatime Formate
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

# Remove cancelled orders & invalid rows
df = df[df['Quantity'] > 0]
df = df[df['Price'] > 0]
df.dropna(subset=['Customer ID'], inplace=True)

# Create Total Price
df['Revenue'] = df['Quantity'] * df['Price']

# 2. Snapshot Date (for Recency)
snapshot_date = df['InvoiceDate'].max() + dt.timedelta(days=1)

# 3. RFM Calculation
rfm = df.groupby('Customer ID').agg({
    'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
    'Invoice': 'nunique',
    'Revenue': 'sum'
}).reset_index()

#Selecting Required Columns
rfm.columns = ['Customer ID', 'Recency', 'Frequency', 'Monetary']

# 4. RFM Scoring
rfm['R_Score'] = pd.qcut(rfm['Recency'], 5, labels=[5,4,3,2,1])
rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])
rfm['M_Score'] = pd.qcut(rfm['Monetary'], 5, labels=[1,2,3,4,5])

rfm['RFM_Score'] = rfm['R_Score'].astype(str) + \
                   rfm['F_Score'].astype(str) + \
                   rfm['M_Score'].astype(str)

# 5. Customer Segmentation
def segment_customer(row):
    if row['RFM_Score'] >= '444':
        return 'Champions'
    elif row['RFM_Score'] >= '334':
        return 'Loyal Customers'
    elif row['RFM_Score'] >= '224':
        return 'Potential Loyalist'
    elif row['RFM_Score'] >= '144':
        return 'At Risk'
    else:
        return 'Hibernating'

rfm['Segment'] = rfm.apply(segment_customer, axis=1)

# 6. Export Final Output
rfm.to_csv("final_customer_segments.csv", index=False)

print("✅ Week 4 ETL Pipeline Executed Successfully")