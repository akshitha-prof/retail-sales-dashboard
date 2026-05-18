import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector
import warnings
warnings.filterwarnings('ignore')


def generate_retail_data(n=5000):
    np.random.seed(42)
    categories = {
        'Technology': ['Laptops', 'Phones', 'Tablets', 'Monitors', 'Accessories'],
        'Furniture':  ['Chairs', 'Tables', 'Bookcases', 'Storage', 'Sofas'],
        'Office':     ['Paper', 'Binders', 'Pens', 'Labels', 'Envelopes'],
        'Clothing':   ['Shirts', 'Jeans', 'Shoes', 'Jackets', 'Sarees']
    }
    regions = ['South', 'North', 'East', 'West']
    states  = {
        'South': ['Andhra Pradesh','Tamil Nadu','Karnataka','Kerala','Telangana'],
        'North': ['Delhi','Haryana','Punjab','Uttar Pradesh','Rajasthan'],
        'East':  ['West Bengal','Odisha','Bihar','Jharkhand','Assam'],
        'West':  ['Maharashtra','Gujarat','Goa','Madhya Pradesh','Rajasthan']
    }
    segments = ['Consumer', 'Corporate', 'Home Office']

    rows = []
    for i in range(n):
        region   = np.random.choice(regions)
        state    = np.random.choice(states[region])
        category = np.random.choice(list(categories.keys()))
        product  = np.random.choice(categories[category])
        segment  = np.random.choice(segments)
        qty      = np.random.randint(1, 15)
        base     = {'Technology': 800, 'Furniture': 400, 'Office': 50, 'Clothing': 600}
        price    = base[category] * np.random.uniform(0.5, 3.0)
        discount = np.random.choice([0, 0.05, 0.1, 0.15, 0.2, 0.3], p=[0.4,0.2,0.2,0.1,0.05,0.05])
        sales    = round(price * qty * (1 - discount), 2)
        profit   = round(sales * np.random.uniform(0.05, 0.35), 2)
        date     = pd.Timestamp('2021-01-01') + pd.Timedelta(days=int(np.random.randint(0, 365*3)))
        rows.append({
            'Order_ID': f'ORD-{10000+i}',
            'Order_Date': date.strftime('%Y-%m-%d'),
            'Ship_Date': (date + pd.Timedelta(days=np.random.randint(1,7))).strftime('%Y-%m-%d'),
            'Customer_ID': f'CUST-{np.random.randint(1000, 3000)}',
            'Segment': segment,
            'Region': region,
            'State': state,
            'Category': category,
            'Sub_Category': product,
            'Quantity': qty,
            'Unit_Price': round(price, 2),
            'Discount': discount,
            'Sales': sales,
            'Profit': profit
        })

    df = pd.DataFrame(rows)
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    df['Month']  = df['Order_Date'].dt.month
    df['Quarter']= df['Order_Date'].dt.quarter
    df['Year']   = df['Order_Date'].dt.year
    df['Profit_Margin'] = (df['Profit'] / df['Sales'] * 100).round(2)
    return df


def run_eda(df):
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle('Retail Sales Intelligence — EDA', fontsize=16, fontweight='bold')

    monthly = df.groupby(['Year','Month'])['Sales'].sum().reset_index()
    monthly['Period'] = monthly['Year'].astype(str) + '-' + monthly['Month'].astype(str).str.zfill(2)
    axes[0,0].plot(monthly['Period'], monthly['Sales'], marker='o', color='steelblue', markersize=4)
    axes[0,0].set_title('Monthly Sales Trend')
    axes[0,0].set_ylabel('Total Sales (₹)')
    axes[0,0].tick_params(axis='x', rotation=90, labelsize=7)

    cat_sales = df.groupby('Category')['Sales'].sum().sort_values(ascending=False)
    axes[0,1].bar(cat_sales.index, cat_sales.values, color=['#185FA5','#1D9E75','#BA7517','#D85A30'])
    axes[0,1].set_title('Sales by Category')
    axes[0,1].set_ylabel('Total Sales (₹)')

    region_profit = df.groupby('Region')['Profit'].sum()
    axes[0,2].pie(region_profit.values, labels=region_profit.index, autopct='%1.1f%%', startangle=90)
    axes[0,2].set_title('Profit Share by Region')

    axes[1,0].scatter(df['Discount']*100, df['Profit_Margin'], alpha=0.3, color='coral', s=10)
    axes[1,0].set_xlabel('Discount %')
    axes[1,0].set_ylabel('Profit Margin %')
    axes[1,0].set_title('Discount vs Profit Margin')

    seg_sales = df.groupby('Segment')['Sales'].sum().sort_values(ascending=False)
    axes[1,1].barh(seg_sales.index, seg_sales.values, color='teal')
    axes[1,1].set_title('Sales by Customer Segment')
    axes[1,1].set_xlabel('Total Sales (₹)')

    top_products = df.groupby('Sub_Category')['Profit'].sum().sort_values(ascending=False).head(8)
    colors = ['#27500A' if v > 0 else '#A32D2D' for v in top_products.values]
    axes[1,2].barh(top_products.index, top_products.values, color=colors)
    axes[1,2].set_title('Top 8 Sub-Categories by Profit')
    axes[1,2].set_xlabel('Total Profit (₹)')

    plt.tight_layout()
    plt.savefig('retail_eda.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("[OK] Saved: retail_eda.png")


def rfm_analysis(df):
    snapshot_date = df['Order_Date'].max() + pd.Timedelta(days=1)
    rfm = df.groupby('Customer_ID').agg(
        Recency  =('Order_Date', lambda x: (snapshot_date - x.max()).days),
        Frequency=('Order_ID', 'count'),
        Monetary =('Sales', 'sum')
    ).reset_index()
    rfm['R_Score'] = pd.qcut(rfm['Recency'],   4, labels=[4,3,2,1]).astype(int)
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 4, labels=[1,2,3,4]).astype(int)
    rfm['M_Score'] = pd.qcut(rfm['Monetary'],  4, labels=[1,2,3,4]).astype(int)
    rfm['RFM_Score'] = rfm['R_Score'] + rfm['F_Score'] + rfm['M_Score']
    rfm['Segment'] = pd.cut(rfm['RFM_Score'], bins=[2,5,8,12],
                             labels=['Low Value','Mid Value','High Value'])
    rfm.to_csv('rfm_analysis.csv', index=False)
    print(f"[OK] RFM analysis saved: rfm_analysis.csv ({len(rfm)} customers)")
    print(rfm['Segment'].value_counts().to_string())
    return rfm


def save_to_mysql(df, db_config):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS retail_db")
        cursor.execute("USE retail_db")
        cursor.execute("DROP TABLE IF EXISTS sales")
        cursor.execute("""
            CREATE TABLE sales (
                Order_ID VARCHAR(20), Order_Date DATE, Customer_ID VARCHAR(20),
                Segment VARCHAR(50), Region VARCHAR(50), State VARCHAR(100),
                Category VARCHAR(100), Sub_Category VARCHAR(100),
                Quantity INT, Unit_Price FLOAT, Discount FLOAT,
                Sales FLOAT, Profit FLOAT, Profit_Margin FLOAT,
                Month INT, Quarter INT, Year INT
            )
        """)
        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO sales VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, tuple(row[['Order_ID','Order_Date','Customer_ID','Segment','Region','State',
                             'Category','Sub_Category','Quantity','Unit_Price','Discount',
                             'Sales','Profit','Profit_Margin','Month','Quarter','Year']]))
        conn.commit()
        cursor.close(); conn.close()
        print(f"[DB] Inserted {len(df)} rows into retail_db.sales")
    except Exception as e:
        print(f"[DB ERROR] {e}")


if __name__ == '__main__':
    print("Loading data...")
    try:
        df = pd.read_csv('superstore.csv', parse_dates=['Order Date'])
        df.columns = [c.replace(' ','_') for c in df.columns]
        print(f"[OK] Loaded Superstore dataset: {df.shape}")
    except FileNotFoundError:
        print("[INFO] superstore.csv not found — using synthetic data.")
        df = generate_retail_data()

    print("\n--- Summary ---")
    print(f"Total Sales  : ₹{df['Sales'].sum():,.0f}")
    print(f"Total Profit : ₹{df['Profit'].sum():,.0f}")
    print(f"Avg Margin   : {df['Profit_Margin'].mean():.2f}%")
    print(f"Orders       : {df['Order_ID'].nunique()}")

    run_eda(df)
    rfm = rfm_analysis(df)

    df.to_csv('retail_clean.csv', index=False)
    print("[OK] Clean data saved: retail_clean.csv (import into Power BI & Tableau)")

    # Uncomment to save to MySQL:
    # save_to_mysql(df, {'host':'localhost','user':'root','password':'pass','database':'retail_db'})
