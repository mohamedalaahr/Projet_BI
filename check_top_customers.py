import pandas as pd

# Load data
df = pd.read_csv('data/Global_Northwind/fact_orders.csv')

# Calculate top 5 customers by revenue
top_customers = df.groupby('CustomerName')['ExtendedPrice'].sum().nlargest(5)

print("Top 5 Customers by Revenue:")
print("="*50)
for customer, revenue in top_customers.items():
    print(f"{customer}: ${revenue:,.2f}")
