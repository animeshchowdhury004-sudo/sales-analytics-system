# Sales Analytics System

## Overview
This project is a Python-based Sales Data Analytics System that reads, cleans,
validates, and analyzes sales transaction data from a messy input file.
It demonstrates file handling, data preprocessing, validation, and analytical
report generation using core Python concepts.

## Features
- Handles non-UTF-8 encoded files (utf-8, latin-1, cp1252)
- Cleans and validates messy sales transaction data
- Removes invalid records based on business rules
- Calculates total revenue
- Performs region-wise sales analysis
- Identifies top selling and low performing products
- Analyzes customer purchase behavior
- Generates date-based sales trends and peak sales day

## Project Structure
sales-analytics-system/
├── main.py
├── utils/
│ ├── file_handler.py
│ └── data_processor.py
├── data/
│ └── sales_data.txt
├── output/
└── README.md
## How to Run
1. Ensure Python 3 is installed on your system
2. Open a terminal and navigate to the project directory
3. Run the following command:

```bash
python3 main.py
Output
The program prints:

Data validation summary (total, invalid, valid records)

Total revenue

Region-wise sales statistics

Top selling products

Customer purchase analysis

Daily sales trends

Peak sales day

Low performing products

Notes
The dataset used is sales_data.txt located in the data/ folder

All analysis is performed using clean and validated transaction data

The project follows a modular structure for clarity and maintainability



