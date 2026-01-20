from datetime import datetime
import os


def calculate_total_revenue(transactions):
    total_revenue = 0.0
    for tx in transactions:
        total_revenue += tx['Quantity'] * tx['UnitPrice']
    return round(total_revenue, 2)


def region_wise_sales(transactions):
    region_data = {}
    total_sales = 0.0

    for tx in transactions:
        region = tx['Region']
        amount = tx['Quantity'] * tx['UnitPrice']

        if region not in region_data:
            region_data[region] = {
                'total_sales': 0.0,
                'transaction_count': 0
            }

        region_data[region]['total_sales'] += amount
        region_data[region]['transaction_count'] += 1
        total_sales += amount

    for region in region_data:
        region_data[region]['percentage'] = round(
            (region_data[region]['total_sales'] / total_sales) * 100, 2
        )

    return dict(
        sorted(region_data.items(), key=lambda x: x[1]['total_sales'], reverse=True)
    )


def top_selling_products(transactions, n=5):
    product_data = {}

    for tx in transactions:
        product = tx['ProductName']
        qty = tx['Quantity']
        revenue = qty * tx['UnitPrice']

        if product not in product_data:
            product_data[product] = {'qty': 0, 'revenue': 0.0}

        product_data[product]['qty'] += qty
        product_data[product]['revenue'] += revenue

    sorted_products = sorted(
        product_data.items(),
        key=lambda x: x[1]['qty'],
        reverse=True
    )

    return [
        (p, v['qty'], round(v['revenue'], 2))
        for p, v in sorted_products[:n]
    ]


def customer_analysis(transactions):
    customer_data = {}

    for tx in transactions:
        cust = tx['CustomerID']
        amount = tx['Quantity'] * tx['UnitPrice']
        product = tx['ProductName']

        if cust not in customer_data:
            customer_data[cust] = {
                'total_spent': 0.0,
                'purchase_count': 0,
                'products_bought': set()
            }

        customer_data[cust]['total_spent'] += amount
        customer_data[cust]['purchase_count'] += 1
        customer_data[cust]['products_bought'].add(product)

    for cust in customer_data:
        total = customer_data[cust]['total_spent']
        count = customer_data[cust]['purchase_count']

        customer_data[cust]['avg_order_value'] = round(total / count, 2)
        customer_data[cust]['total_spent'] = round(total, 2)
        customer_data[cust]['products_bought'] = list(
            customer_data[cust]['products_bought']
        )

    return dict(
        sorted(customer_data.items(), key=lambda x: x[1]['total_spent'], reverse=True)
    )


def daily_sales_trend(transactions):
    daily_data = {}

    for tx in transactions:
        date = tx['Date']
        amount = tx['Quantity'] * tx['UnitPrice']
        cust = tx['CustomerID']

        if date not in daily_data:
            daily_data[date] = {
                'revenue': 0.0,
                'transaction_count': 0,
                'customers': set()
            }

        daily_data[date]['revenue'] += amount
        daily_data[date]['transaction_count'] += 1
        daily_data[date]['customers'].add(cust)

    for date in daily_data:
        daily_data[date]['revenue'] = round(daily_data[date]['revenue'], 2)
        daily_data[date]['unique_customers'] = len(daily_data[date]['customers'])
        del daily_data[date]['customers']

    return dict(sorted(daily_data.items()))


def find_peak_sales_day(transactions):
    daily = {}

    for tx in transactions:
        date = tx['Date']
        amount = tx['Quantity'] * tx['UnitPrice']

        if date not in daily:
            daily[date] = {'revenue': 0.0, 'count': 0}

        daily[date]['revenue'] += amount
        daily[date]['count'] += 1

    peak = max(daily.items(), key=lambda x: x[1]['revenue'])

    return (
        peak[0],
        round(peak[1]['revenue'], 2),
        peak[1]['count']
    )


def low_performing_products(transactions, threshold=10):
    product_data = {}

    for tx in transactions:
        product = tx['ProductName']
        qty = tx['Quantity']
        revenue = qty * tx['UnitPrice']

        if product not in product_data:
            product_data[product] = {'qty': 0, 'revenue': 0.0}

        product_data[product]['qty'] += qty
        product_data[product]['revenue'] += revenue

    low_products = [
        (p, v['qty'], round(v['revenue'], 2))
        for p, v in product_data.items()
        if v['qty'] < threshold
    ]

    low_products.sort(key=lambda x: x[1])
    return low_products


def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    os.makedirs("output", exist_ok=True)

    total_tx = len(transactions)
    total_revenue = sum(tx['Quantity'] * tx['UnitPrice'] for tx in transactions)
    avg_order = total_revenue / total_tx if total_tx else 0

    dates = sorted(tx['Date'] for tx in transactions)
    start_date = dates[0]
    end_date = dates[-1]

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    region_data = region_wise_sales(transactions)
    top_products = top_selling_products(transactions)
    top_customers = list(customer_analysis(transactions).items())[:5]
    daily_data = daily_sales_trend(transactions)

    enriched_ok = [t for t in enriched_transactions if t.get('API_Match')]
    enriched_fail = [t for t in enriched_transactions if not t.get('API_Match')]
    success_rate = (len(enriched_ok) / len(enriched_transactions)) * 100 if enriched_transactions else 0

    failed_products = sorted(set(t['ProductName'] for t in enriched_fail))

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 50 + "\n")
        f.write("           SALES ANALYTICS REPORT\n")
        f.write(f"     Generated: {now}\n")
        f.write(f"     Records Processed: {total_tx}\n")
        f.write("=" * 50 + "\n\n")

        f.write("OVERALL SUMMARY\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total Revenue:        ₹{total_revenue:,.2f}\n")
        f.write(f"Total Transactions:  {total_tx}\n")
        f.write(f"Average Order Value: ₹{avg_order:,.2f}\n")
        f.write(f"Date Range:          {start_date} to {end_date}\n\n")

        f.write("REGION-WISE PERFORMANCE\n")
        f.write("-" * 50 + "\n")
        for r, v in region_data.items():
            f.write(
                f"{r:<10} ₹{v['total_sales']:>10,.2f}  "
                f"{v['percentage']:>6.2f}%  {v['transaction_count']}\n"
            )
        f.write("\n")

        f.write("TOP 5 PRODUCTS\n")
        f.write("-" * 50 + "\n")
        for i, p in enumerate(top_products, 1):
            f.write(f"{i}. {p[0]} | Qty: {p[1]} | Revenue: ₹{p[2]:,.2f}\n")
        f.write("\n")

        f.write("TOP 5 CUSTOMERS\n")
        f.write("-" * 50 + "\n")
        for i, (c, v) in enumerate(top_customers, 1):
            f.write(f"{i}. {c} | ₹{v['total_spent']:,.2f} | Orders: {v['purchase_count']}\n")
        f.write("\n")

        f.write("DAILY SALES TREND\n")
        f.write("-" * 50 + "\n")
        for d, v in daily_data.items():
            f.write(
                f"{d} | ₹{v['revenue']:,.2f} | "
                f"{v['transaction_count']} tx | {v['unique_customers']} customers\n"
            )
        f.write("\n")

        f.write("API ENRICHMENT SUMMARY\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total Enriched Records: {len(enriched_ok)}\n")
        f.write(f"Success Rate:           {success_rate:.2f}%\n")
        f.write("Products Not Enriched:\n")
        for p in failed_products:
            f.write(f" - {p}\n")

    print(f"Sales report generated at {output_file}")
