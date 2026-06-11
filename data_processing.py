import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Create all necessary directories
os.makedirs('output_charts', exist_ok=True)
os.makedirs('../docs', exist_ok=True)

print("=" * 60)
print("WALMART INVENTORY PROJECT - DATA PREPROCESSING")
print("=" * 60)

# Load data
df = pd.read_csv('../data/Walmart.csv')
print(f"\n✅ Loaded {len(df)} rows and {len(df.columns)} columns")

# Data cleaning
print("\n📊 Data Cleaning...")
df['Date'] = pd.to_datetime(df['Date'], format='%d-%m-%Y')
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Quarter'] = df['Date'].dt.quarter
df['Week_Number'] = df['Date'].dt.isocalendar().week
df['Weekday'] = df['Date'].dt.day_name()
df['Is_Holiday_Week'] = df['Holiday_Flag'].map({0: 'No', 1: 'Yes'})

# Create Sales Categories
df['Sales_Category'] = pd.cut(df['Weekly_Sales'], 
                                bins=[0, 500000, 1000000, 1500000, 2000000, float('inf')],
                                labels=['Very Low', 'Low', 'Medium', 'High', 'Very High'])

print(f"✅ Date range: {df['Date'].min()} to {df['Date'].max()}")
print(f"✅ Total Stores: {df['Store'].nunique()}")
print(f"✅ Total Sales: ${df['Weekly_Sales'].sum():,.2f}")

# Generate summary statistics
summary = df.groupby('Store').agg({
    'Weekly_Sales': ['mean', 'sum', 'std'],
    'Temperature': 'mean',
    'Fuel_Price': 'mean',
    'CPI': 'mean',
    'Unemployment': 'mean'
}).round(2)

summary.columns = ['Avg_Sales', 'Total_Sales', 'Sales_Std', 'Avg_Temp', 'Avg_Fuel', 'Avg_CPI', 'Avg_Unemp']
summary.to_csv('store_summary.csv')
print(f"\n✅ Store summary saved to 'store_summary.csv'")

# Holiday impact analysis
holiday_impact = df.groupby('Is_Holiday_Week')['Weekly_Sales'].agg(['mean', 'median', 'count'])
holiday_impact['Sales_Lift'] = ((holiday_impact.loc['Yes', 'mean'] - holiday_impact.loc['No', 'mean']) 
                                 / holiday_impact.loc['No', 'mean'] * 100)
print(f"\n📈 Holiday Impact Analysis:")
print(f"   Non-Holiday Avg Sales: ${holiday_impact.loc['No', 'mean']:,.2f}")
print(f"   Holiday Avg Sales: ${holiday_impact.loc['Yes', 'mean']:,.2f}")
print(f"   Sales Lift: {holiday_impact.loc['Yes', 'Sales_Lift']:.1f}%")

# Store performance
top_stores = df.groupby('Store')['Weekly_Sales'].sum().sort_values(ascending=False).head(10)
bottom_stores = df.groupby('Store')['Weekly_Sales'].sum().sort_values().head(10)

print(f"\n🏆 Top 5 Performing Stores:")
for i, (store, sales) in enumerate(top_stores.head(5).items(), 1):
    print(f"   {i}. Store {store}: ${sales:,.2f}")

print(f"\n⚠️ Bottom 5 Stores:")
for i, (store, sales) in enumerate(bottom_stores.head(5).items(), 1):
    print(f"   {i}. Store {store}: ${sales:,.2f}")

# Create correlation matrix
numeric_cols = ['Weekly_Sales', 'Temperature', 'Fuel_Price', 'CPI', 'Unemployment']
correlation = df[numeric_cols].corr()

print(f"\n📊 Correlation Analysis:")
for col in numeric_cols[1:]:
    corr_value = correlation.loc['Weekly_Sales', col]
    print(f"   Sales vs {col}: {corr_value:.3f}")

# Generate visualizations
print(f"\n🎨 Generating Visualizations...")

# Figure 1: Sales Trend Over Time
fig, ax = plt.subplots(figsize=(14, 6))
store_sample = df[df['Store'].isin([20, 4, 14, 13])]  # Top 4 stores
for store in store_sample['Store'].unique():
    store_data = store_sample[store_sample['Store'] == store]
    ax.plot(store_data['Date'], store_data['Weekly_Sales'], label=f'Store {store}', linewidth=2)
ax.set_xlabel('Date')
ax.set_ylabel('Weekly Sales ($)')
ax.set_title('Walmart Weekly Sales Trend - Top Stores')
ax.legend()
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('output_charts/sales_trend.png', dpi=100)
plt.close()
print(f"   ✅ Sales trend chart saved")

# Figure 2: Holiday vs Non-Holiday Boxplot
fig, ax = plt.subplots(figsize=(10, 6))
df.boxplot(column='Weekly_Sales', by='Is_Holiday_Week', ax=ax)
ax.set_title('Sales Distribution: Holiday vs Non-Holiday Weeks')
ax.set_ylabel('Weekly Sales ($)')
ax.set_xlabel('Holiday Week')
plt.suptitle('')
plt.tight_layout()
plt.savefig('output_charts/holiday_impact.png', dpi=100)
plt.close()
print(f"   ✅ Holiday impact chart saved")

# Figure 3: Correlation Heatmap
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(correlation, annot=True, cmap='coolwarm', center=0, 
            fmt='.3f', square=True, ax=ax)
ax.set_title('Correlation Matrix - Sales vs External Factors')
plt.tight_layout()
plt.savefig('output_charts/correlation_heatmap.png', dpi=100)
plt.close()
print(f"   ✅ Correlation heatmap saved")

# Figure 4: Top Stores Bar Chart
fig, ax = plt.subplots(figsize=(12, 6))
top_stores.plot(kind='bar', ax=ax, color='skyblue', edgecolor='navy')
ax.set_title('Top 10 Stores by Total Sales')
ax.set_xlabel('Store Number')
ax.set_ylabel('Total Sales ($)')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
ax.grid(True, alpha=0.3)
for i, v in enumerate(top_stores.values):
    ax.text(i, v + 100000, f'${v/1e6:.1f}M', ha='center', fontsize=9)
plt.tight_layout()
plt.savefig('output_charts/top_stores.png', dpi=100)
plt.close()
print(f"   ✅ Top stores chart saved")

# Figure 5: Seasonal Pattern
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
seasonal = df.groupby('Month')['Weekly_Sales'].mean()
seasonal.plot(kind='bar', ax=axes[0,0], color='green')
axes[0,0].set_title('Average Sales by Month')
axes[0,0].set_ylabel('Avg Weekly Sales ($)')

temp_sales = df.groupby(pd.cut(df['Temperature'], bins=10))['Weekly_Sales'].mean()
temp_sales.plot(kind='line', marker='o', ax=axes[0,1], color='red')
axes[0,1].set_title('Sales vs Temperature')

fuel_sales = df.groupby(pd.cut(df['Fuel_Price'], bins=10))['Weekly_Sales'].mean()
fuel_sales.plot(kind='line', marker='s', ax=axes[1,0], color='orange')
axes[1,0].set_title('Sales vs Fuel Price')

store_perf = df.groupby('Store')['Weekly_Sales'].mean().sort_values(ascending=False).head(20)
store_perf.plot(kind='bar', ax=axes[1,1], color='purple', alpha=0.7)
axes[1,1].set_title('Top 20 Stores by Average Weekly Sales')
axes[1,1].set_xlabel('Store')
axes[1,1].set_ylabel('Avg Sales ($)')
plt.tight_layout()
plt.savefig('output_charts/seasonal_patterns.png', dpi=100)
plt.close()
print(f"   ✅ Seasonal patterns chart saved")

# Generate insights report
print(f"\n📝 Generating insights report...")
with open('../docs/insights_report.md', 'w') as f:
    f.write("# Walmart Inventory Analytics - Key Insights\n\n")
    f.write("## Data Overview\n")
    f.write(f"- **Time Period**: {df['Date'].min().date()} to {df['Date'].max().date()}\n")
    f.write(f"- **Total Stores**: {df['Store'].nunique()}\n")
    f.write(f"- **Total Transactions**: {len(df):,}\n")
    f.write(f"- **Total Sales**: ${df['Weekly_Sales'].sum():,.2f}\n")
    f.write(f"- **Average Weekly Sales**: ${df['Weekly_Sales'].mean():,.2f}\n\n")
    
    f.write(f"## Holiday Impact\n")
    f.write(f"- **Sales Lift during holidays**: {holiday_impact.loc['Yes', 'Sales_Lift']:.1f}%\n")
    f.write(f"- **Average Holiday Sales**: ${holiday_impact.loc['Yes', 'mean']:,.2f}\n")
    f.write(f"- **Average Non-Holiday Sales**: ${holiday_impact.loc['No', 'mean']:,.2f}\n\n")
    
    f.write(f"## Key Correlations\n")
    for col in numeric_cols[1:]:
        corr_value = correlation.loc['Weekly_Sales', col]
        strength = "strong" if abs(corr_value) > 0.3 else "moderate" if abs(corr_value) > 0.1 else "weak"
        direction = "positive" if corr_value > 0 else "negative"
        f.write(f"- **Sales vs {col}**: {corr_value:.3f} ({direction} {strength} correlation)\n")
    
    f.write(f"\n## Top Performing Stores\n")
    for i, (store, sales) in enumerate(top_stores.head(5).items(), 1):
        f.write(f"{i}. **Store {store}**: ${sales:,.2f}\n")
    
    f.write(f"\n## Bottom Performing Stores\n")
    for i, (store, sales) in enumerate(bottom_stores.head(5).items(), 1):
        f.write(f"{i}. **Store {store}**: ${sales:,.2f}\n")
    
    f.write(f"\n## Business Recommendations\n")
    f.write(f"1. **Inventory Planning**: Increase stock by 50% during holiday weeks\n")
    f.write(f"2. **Price Strategy**: Monitor fuel prices - adjust promotions when fuel > $3.50\n")
    f.write(f"3. **Store Operations**: Replicate top store (Store {top_stores.index[0]}) practices\n")
    f.write(f"4. **Underperforming Stores**: Investigate Stores 33, 44, 5 for operational improvements\n")

print(f"\n✅ All analyses complete! Check the 'output_charts' folder for visualizations.")
print(f"\n📊 Key Statistics:")
print(f"   - Average Weekly Sales: ${df['Weekly_Sales'].mean():,.2f}")
print(f"   - Median Weekly Sales: ${df['Weekly_Sales'].median():,.2f}")
print(f"   - Max Weekly Sales: ${df['Weekly_Sales'].max():,.2f}")
print(f"   - Min Weekly Sales: ${df['Weekly_Sales'].min():,.2f}")
print(f"\n📁 Output files:")
print(f"   - Charts: python_analysis/output_charts/")
print(f"   - Report: docs/insights_report.md")
print(f"   - Data: python_analysis/store_summary.csv")