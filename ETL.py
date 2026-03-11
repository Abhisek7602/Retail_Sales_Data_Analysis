# -------------------------------
#Importing Necessary Library
# -------------------------------
import pandas as pd
import numpy as np
import datetime as dt

# -------------------------------
#Read the file
# -------------------------------
df=pd.read_csv(r'"C:\Users\nayak\Desktop\Projects\Retail_Sales_Data_Analysis\Clean_Sales.csv"')
print(df)

# -------------------------------
#To Datatime Formate
# -------------------------------
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

# -------------------------------
# Remove cancelled orders & invalid rows
# -------------------------------
df = df[df['Quantity'] > 0]
df = df[df['Price'] > 0]
df.dropna(subset=['Customer ID'], inplace=True)

# -------------------------------
# Create Total Price
# -------------------------------
df['Revenue'] = df['Quantity'] * df['Price']

# -------------------------------
# 2. Snapshot Date (for Recency)
# -------------------------------
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], format='%d-%m-%Y %H:%M')
snapshot_date = df['InvoiceDate'].max() + dt.timedelta(days=1)

# -------------------------------
# 3. Calculate RFM Metrics
# -------------------------------

df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], format='%d-%m-%Y %H:%M')
snapshot_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
rfm = df.groupby('Customer ID').agg({
    'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
    'Invoice':     'nunique',
    'Revenue':     'sum'
}).reset_index()
rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']
rfm

# -------------------------------
# 4. RFM Scoring (1-5 scale)
# -------------------------------
# RECENCY SCORE (R_Score)
rfm['R_Score'] = pd.qcut(rfm['Recency'].rank(method='first'), 5, labels=[5,4,3,2,1])

# FREQUENCY SCORE (F_Score)
rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])

# MONETARY SCORE (M_Score)
rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1,2,3,4,5])

# COMBINED RFM SCORE
rfm['RFM_Score'] = rfm['R_Score'].astype(str) + \
                   rfm['F_Score'].astype(str) + \
                   rfm['M_Score'].astype(str)

rfm

# -------------------------------
# 5. Customer Segmentation
# -------------------------------

def segment(row):
    if row['R_Score'] >= '4' and row['F_Score'] >= '4':
        return 'Champion'
    elif row['F_Score'] >= '4':
        return 'Loyal'
    elif row['R_Score'] <= '2' and row['F_Score'] <= '2':
        return 'Hibernating'
    else:
        return 'Potential Loyalist'
rfm['Segment'] = rfm.apply(segment, axis=1)
rfm.groupby('Segment')['Monetary'].mean().sort_values(ascending=False)

# -------------------------------
# 6. Export Processed Data
# -------------------------------

rfm.to_csv("rfm_customer_segments.csv", index=False)
print("RFM pipeline completed successfully")

# -------------------------------
# 6. Market Basket Analysis
# -------------------------------

# from mlxtend.frequent_patterns import apriori, association_rules
# basket = df.groupby(['InvoiceNo', 'StockCode'])['Quantity'] \
#            .sum().unstack().fillna(0)

# basket = basket.applymap(lambda x: 1 if x > 0 else 0)
# frequent_items = apriori(basket, min_support=0.02, use_colnames=True)

# rules = association_rules(
#     frequent_items,
#     metric='lift',
#     min_threshold=1.2
# )

# rules.sort_values('confidence', ascending=False).head()

# rules.to_csv("Rules.csv", index=False)

