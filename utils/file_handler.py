

def read_sales_data(filename):
    encodings = ['utf-8', 'latin-1', 'cp1252']
    lines = []

    for encoding in encodings:
        try:
            with open(filename, 'r', encoding=encoding) as file:
                lines = file.readlines()
            break
        except UnicodeDecodeError:
            continue
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []

    if not lines:
        return []

    cleaned_lines = []
    for line in lines[1:]:
        line = line.strip()
        if line:
            cleaned_lines.append(line)

    return cleaned_lines

def parse_transactions(raw_lines):
    """
    Parses raw transaction lines into clean dictionaries
    Returns: list of transaction dictionaries
    """

    transactions = []

    for line in raw_lines:
        parts = line.split('|')

        # Skip rows with incorrect number of fields
        if len(parts) != 8:
            continue

        try:
            transaction = {
                'TransactionID': parts[0].strip(),
                'Date': parts[1].strip(),
                'ProductID': parts[2].strip(),
                'ProductName': parts[3].replace(',', '').strip(),
                'Quantity': int(parts[4].replace(',', '').strip()),
                'UnitPrice': float(parts[5].replace(',', '').strip()),
                'CustomerID': parts[6].strip(),
                'Region': parts[7].strip()
            }

            transactions.append(transaction)

        except ValueError:
            # Skip rows with invalid numeric data
            continue

    return transactions

def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters
    Returns: (valid_transactions, invalid_count, summary)
    """

    valid_transactions = []
    invalid_count = 0

    available_regions = set()
    amounts = []

    # ---- Validation ----
    for tx in transactions:
        try:
            if (
                not tx['TransactionID'].startswith('T') or
                not tx['ProductID'].startswith('P') or
                not tx['CustomerID'].startswith('C') or
                tx['Quantity'] <= 0 or
                tx['UnitPrice'] <= 0
            ):
                invalid_count += 1
                continue

            amount = tx['Quantity'] * tx['UnitPrice']
            tx['Amount'] = amount

            available_regions.add(tx['Region'])
            amounts.append(amount)

            valid_transactions.append(tx)

        except KeyError:
            invalid_count += 1

    # ---- Display info ----
    print("Available Regions:", sorted(available_regions))
    if amounts:
        print(f"Transaction Amount Range: {min(amounts)} - {max(amounts)}")

    # ---- Filtering ----
    filtered_transactions = valid_transactions[:]
    filtered_by_region = 0
    filtered_by_amount = 0

    if region:
        before = len(filtered_transactions)
        filtered_transactions = [
            t for t in filtered_transactions if t['Region'] == region
        ]
        filtered_by_region = before - len(filtered_transactions)
        print(f"After region filter: {len(filtered_transactions)}")

    if min_amount is not None:
        before = len(filtered_transactions)
        filtered_transactions = [
            t for t in filtered_transactions if t['Amount'] >= min_amount
        ]
        filtered_by_amount += before - len(filtered_transactions)

    if max_amount is not None:
        before = len(filtered_transactions)
        filtered_transactions = [
            t for t in filtered_transactions if t['Amount'] <= max_amount
        ]
        filtered_by_amount += before - len(filtered_transactions)

    summary = {
        'total_input': len(transactions),
        'invalid': invalid_count,
        'filtered_by_region': filtered_by_region,
        'filtered_by_amount': filtered_by_amount,
        'final_count': len(filtered_transactions)
    }

    return filtered_transactions, invalid_count, summary
