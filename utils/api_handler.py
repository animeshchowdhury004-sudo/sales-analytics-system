import requests

BASE_URL = "https://dummyjson.com/products"


def fetch_all_products():
    """
    Fetches all products from DummyJSON API
    Returns: list of product dictionaries
    """

    try:
        response = requests.get(f"{BASE_URL}?limit=100", timeout=10)
        response.raise_for_status()

        data = response.json()
        products = data.get("products", [])

        simplified_products = []
        for p in products:
            simplified_products.append({
                "id": p.get("id"),
                "title": p.get("title"),
                "category": p.get("category"),
                "brand": p.get("brand"),
                "price": p.get("price"),
                "rating": p.get("rating")
            })

        print(f"Fetched {len(simplified_products)} products from API")
        return simplified_products

    except Exception as e:
        print("Failed to fetch products from API:", e)
        return []

def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product information
    Returns: list of enriched transaction dictionaries
    """

    enriched_transactions = []

    for tx in transactions:
        enriched_tx = tx.copy()

        # Extract numeric product ID (P101 -> 101)
        try:
            numeric_id = int(''.join(filter(str.isdigit, tx['ProductID'])))
        except:
            numeric_id = None

        api_data = product_mapping.get(numeric_id)

        if api_data:
            enriched_tx['API_Category'] = api_data.get('category')
            enriched_tx['API_Brand'] = api_data.get('brand')
            enriched_tx['API_Rating'] = api_data.get('rating')
            enriched_tx['API_Match'] = True
        else:
            enriched_tx['API_Category'] = None
            enriched_tx['API_Brand'] = None
            enriched_tx['API_Rating'] = None
            enriched_tx['API_Match'] = False

        enriched_transactions.append(enriched_tx)

    return enriched_transactions

def save_enriched_data(enriched_transactions, filename='data/enriched_sales_data.txt'):
    """
    Saves enriched transactions back to a pipe-delimited file
    """

    if not enriched_transactions:
        print("No enriched data to save.")
        return

    headers = [
        'TransactionID', 'Date', 'ProductID', 'ProductName',
        'Quantity', 'UnitPrice', 'CustomerID', 'Region',
        'API_Category', 'API_Brand', 'API_Rating', 'API_Match'
    ]

    try:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write('|'.join(headers) + '\n')

            for tx in enriched_transactions:
                row = [
                    str(tx.get(h, '')) if tx.get(h) is not None else ''
                    for h in headers
                ]
                file.write('|'.join(row) + '\n')

        print(f"Enriched data saved to {filename}")

    except Exception as e:
        print("Failed to save enriched data:", e)

def create_product_mapping(api_products):
    """
    Creates a mapping of product IDs to product info
    """

    product_mapping = {}

    for product in api_products:
        pid = product.get("id")

        if pid is None:
            continue

        product_mapping[pid] = {
            "title": product.get("title"),
            "category": product.get("category"),
            "brand": product.get("brand"),
            "rating": product.get("rating")
        }

    return product_mapping
