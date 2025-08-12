import sqlite3
from multiprocessing import Pool
import os

# --- Configuration ---
DB_FILE = 'products.db'
TABLE_NAME = 'results'

def setup_database():
    """Connects to the DB and creates the table if it doesn't exist."""
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE) # Start with a fresh database each time
        print(f"Removed existing database file: {DB_FILE}")
        
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create the table with the specified columns
    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY,
            product INTEGER NOT NULL,
            digit_sum INTEGER NOT NULL,
            is_sum_nine BOOLEAN NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database '{DB_FILE}' and table '{TABLE_NAME}' are ready.")

def calculate_product_data(i):
    """
    Calculates all required data for a single number 'i'.
    Returns a tuple formatted for database insertion.
    """
    product = i * 9
    
    # Fast, math-based digit summation
    sum_of_digits = 0
    temp_product = product
    while temp_product > 0:
        sum_of_digits += temp_product % 10
        temp_product //= 10
        
    is_nine = (sum_of_digits == 9)
    
    return (i, product, sum_of_digits, is_nine)

def analyze_and_save(n):
    """
    Analyzes numbers up to 'n' in parallel and saves them to the SQLite DB.
    """
    # 1. Set up the database and table
    setup_database()

    # 2. Perform all calculations in parallel for maximum speed
    print(f"Calculating data for numbers from 1 to {n-1} using multiple cores...")
    with Pool() as p:
        # p.map runs the function on every number in the range
        all_data = p.map(calculate_product_data, range(1, n))
    
    # 3. Save all results to the database
    print("Calculation complete. Saving results to database...")
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Use executemany for a fast, bulk insert
    cursor.executemany(
        f'INSERT INTO {TABLE_NAME} (id, product, digit_sum, is_sum_nine) VALUES (?, ?, ?, ?)', 
        all_data
    )
    
    conn.commit()
    conn.close()
    
    print(f"Success! All {n-1} records have been saved to '{DB_FILE}'.")


if __name__ == '__main__':
    # Set the upper limit for the calculation
    N_LIMIT = 100_000 # Let's do 100,000 for this example
    analyze_and_save(N_LIMIT)