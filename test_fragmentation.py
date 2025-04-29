import os
from assignment4 import (
    connect_to_database,
    load_data_from_csv,
    create_range_partitioned_table,
    create_round_robin_partitioned_table,
    drop_table
)

def test_data_loading():
    """Test loading data from CSV into PostgreSQL"""
    conn = connect_to_database()
    try:
        # Load customers data
        load_data_from_csv('data/customers.csv', 'customers', conn)
        
        # Verify data was loaded
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM customers")
        count = cur.fetchone()[0]
        print(f"Loaded {count} records into customers table")
        
        cur.close()
    finally:
        conn.close()

def test_range_partitioning():
    """Test range partitioning by country"""
    conn = connect_to_database()
    try:
        # Create range partitions based on country
        ranges = [
            ('', 'F'),    # Countries starting with A-E
            ('F', 'M'),   # Countries F-L
            ('M', 'T'),   # Countries M-S
            ('T', None)   # Countries T-Z and beyond (default partition)
        ]
        
        create_range_partitioned_table(
            source_table='customers',
            target_table='customers_by_country',
            partition_column='country',
            ranges=ranges,
            conn=conn
        )
        
        # Verify partitioning
        cur = conn.cursor()
        for i, (start, end) in enumerate(ranges):
            partition_name = f"customers_by_country_p{i}"
            cur.execute(f"""
                SELECT COUNT(*) FROM {partition_name}
            """)
            count = cur.fetchone()[0]
            end_display = end if end else 'end'
            start_display = start if start else 'start'
            print(f"Partition {partition_name} ({start_display}-{end_display}) has {count} records")
        
        cur.close()
    finally:
        conn.close()

def test_round_robin_partitioning():
    """Test round-robin partitioning"""
    conn = connect_to_database()
    try:
        # Create 4 round-robin partitions
        create_round_robin_partitioned_table(
            source_table='customers',
            target_table='customers_round_robin',
            num_partitions=4,
            conn=conn
        )
        
        # Verify partitioning
        cur = conn.cursor()
        for i in range(4):
            partition_name = f"customers_round_robin_{i}"
            cur.execute(f"""
                SELECT COUNT(*) FROM {partition_name}
            """)
            count = cur.fetchone()[0]
            print(f"Round-robin partition {partition_name} has {count} records")
        
        cur.close()
    finally:
        conn.close()

def cleanup():
    """Clean up test tables"""
    conn = connect_to_database()
    try:
        tables = ['customers', 'customers_by_country', 'customers_round_robin']
        for table in tables:
            drop_table(table, conn)
    finally:
        conn.close()

if __name__ == '__main__':
    # Clean up any existing tables
    cleanup()
    
    # Run tests
    print("\n=== Testing Data Loading ===")
    test_data_loading()
    
    print("\n=== Testing Range Partitioning ===")
    test_range_partitioning()
    
    print("\n=== Testing Round-Robin Partitioning ===")
    test_round_robin_partitioning()
    
    print("\n=== Cleaning Up ===")
    cleanup()
    print("Tests completed successfully!")