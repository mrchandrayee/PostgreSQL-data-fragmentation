import psycopg2
import csv
import os
from typing import List, Optional, Tuple
from psycopg2.extensions import connection, cursor

def connect_to_database() -> connection:
    """
    Establishes connection to PostgreSQL database using environment variables
    Returns:
        connection: PostgreSQL database connection object
    """
    try:
        conn = psycopg2.connect(
            dbname=os.getenv('POSTGRES_DB', 'postgres'),
            user=os.getenv('POSTGRES_USER', 'postgres'),
            password=os.getenv('POSTGRES_PASSWORD', 'postgres'),
            host=os.getenv('POSTGRES_HOST', 'localhost'),
            port=os.getenv('POSTGRES_PORT', '5432')
        )
        return conn
    except psycopg2.Error as e:
        raise Exception(f"Failed to connect to database: {e}")

def load_data_from_csv(file_path: str, table_name: str, conn: connection) -> None:
    """
    Loads data from a CSV file into a PostgreSQL table
    Args:
        file_path (str): Path to the CSV file
        table_name (str): Name of the target table
        conn (connection): Database connection object
    """
    try:
        cur = conn.cursor()
        
        # Read CSV header to get column names
        with open(file_path, 'r') as f:
            csv_reader = csv.reader(f)
            headers = next(csv_reader)
            
        # Create table based on CSV structure
        columns = [
            f"{header.lower().replace(' ', '_')} TEXT"
            for header in headers
        ]
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            {', '.join(columns)}
        )
        """
        cur.execute(create_table_sql)
        
        # Copy data from CSV to table
        with open(file_path, 'r') as f:
            next(f)  # Skip header row
            cur.copy_expert(f"COPY {table_name} FROM STDIN WITH CSV", f)
            
        conn.commit()
        cur.close()
    except Exception as e:
        conn.rollback()
        raise Exception(f"Failed to load data from CSV: {e}")

def create_range_partitioned_table(
    source_table: str,
    target_table: str,
    partition_column: str,
    ranges: List[Tuple[Optional[str], Optional[str]]],
    conn: connection
) -> None:
    """
    Creates a range-partitioned table from a source table
    Args:
        source_table (str): Name of the source table
        target_table (str): Name of the target partitioned table
        partition_column (str): Column to partition on
        ranges (List[tuple]): List of (start, end) ranges for partitions. 
                            Use None for end to create a default partition
        conn (connection): Database connection object
    """
    try:
        cur = conn.cursor()
        
        # Get column definitions from source table
        cur.execute(f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = '{source_table}'
        """)
        columns = cur.fetchall()
        
        # Create partitioned table
        columns_def = [
            f"{col[0]} {col[1]}"
            for col in columns
        ]
        create_table_sql = f"""
        CREATE TABLE {target_table} (
            {', '.join(columns_def)}
        ) PARTITION BY RANGE ({partition_column})
        """
        cur.execute(create_table_sql)
        
        # Create partitions
        for i, (start_range, end_range) in enumerate(ranges):
            partition_name = f"{target_table}_p{i}"
            if end_range is None:
                # Create default partition for values that don't fit in other ranges
                cur.execute(f"""
                    CREATE TABLE {partition_name}
                    PARTITION OF {target_table}
                    FOR VALUES FROM ('{start_range}') TO (MAXVALUE)
                """)
            else:
                # Create regular range partition
                cur.execute(f"""
                    CREATE TABLE {partition_name}
                    PARTITION OF {target_table}
                    FOR VALUES FROM ({f"'{start_range}'" if start_range else 'MINVALUE'}) 
                    TO ('{end_range}')
                """)
        
        # Copy data from source table
        cur.execute(f"""
            INSERT INTO {target_table}
            SELECT * FROM {source_table}
        """)
        
        conn.commit()
        cur.close()
    except Exception as e:
        conn.rollback()
        raise Exception(f"Failed to create range-partitioned table: {e}")

def create_round_robin_partitioned_table(
    source_table: str,
    target_table: str,
    num_partitions: int,
    conn: connection
) -> None:
    """
    Creates round-robin partitioned tables using triggers
    Args:
        source_table (str): Name of the source table
        target_table (str): Base name for partitioned tables
        num_partitions (int): Number of partitions to create
        conn (connection): Database connection object
    """
    try:
        cur = conn.cursor()
        
        # Get column definitions from source table
        cur.execute(f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = '{source_table}'
        """)
        columns = cur.fetchall()
        columns_def = [f"{col[0]} {col[1]}" for col in columns]
        
        # Create partition tables
        for i in range(num_partitions):
            partition_name = f"{target_table}_{i}"
            create_table_sql = f"""
            CREATE TABLE {partition_name} (
                {', '.join(columns_def)}
            )
            """
            cur.execute(create_table_sql)
        
        # Create sequence for round-robin distribution
        cur.execute(f"""
            CREATE SEQUENCE IF NOT EXISTS {target_table}_seq
            CYCLE
            MAXVALUE {num_partitions}
            START 1
            INCREMENT BY 1
        """)
        
        # Create trigger function
        trigger_func_sql = f"""
        CREATE OR REPLACE FUNCTION {target_table}_trigger_func()
        RETURNS TRIGGER AS $$
        DECLARE
            partition_num int;
            target_partition text;
        BEGIN
            partition_num := nextval('{target_table}_seq');
            target_partition := '{target_table}_' || (partition_num - 1);
            
            EXECUTE format('INSERT INTO %I VALUES ($1.*)', target_partition)
            USING NEW;
            
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
        """
        cur.execute(trigger_func_sql)
        
        # Create view and trigger
        view_sql = f"""
        CREATE OR REPLACE VIEW {target_table} AS
        SELECT * FROM {target_table}_0
        """
        for i in range(1, num_partitions):
            view_sql += f"\nUNION ALL SELECT * FROM {target_table}_{i}"
        cur.execute(view_sql)
        
        trigger_sql = f"""
        CREATE TRIGGER {target_table}_insert_trigger
        INSTEAD OF INSERT ON {target_table}
        FOR EACH ROW
        EXECUTE FUNCTION {target_table}_trigger_func();
        """
        cur.execute(trigger_sql)
        
        # Copy data from source table
        cur.execute(f"""
            INSERT INTO {target_table}
            SELECT * FROM {source_table}
        """)
        
        conn.commit()
        cur.close()
    except Exception as e:
        conn.rollback()
        raise Exception(f"Failed to create round-robin partitioned table: {e}")

def drop_table(table_name: str, conn: connection) -> None:
    """
    Drops a table or view and its partitions if they exist
    Args:
        table_name (str): Name of the table or view to drop
        conn (connection): Database connection object
    """
    try:
        cur = conn.cursor()
        
        # Check if the object is a view
        cur.execute(f"""
            SELECT table_type 
            FROM information_schema.tables 
            WHERE table_name = '{table_name}'
        """)
        result = cur.fetchone()
        
        if result and result[0] == 'VIEW':
            # Drop the view
            cur.execute(f"DROP VIEW IF EXISTS {table_name} CASCADE")
            
            # Drop the individual partition tables
            cur.execute(f"""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_name LIKE '{table_name}_%' AND table_type='BASE TABLE'
            """)
            partitions = cur.fetchall()
            
            for partition in partitions:
                cur.execute(f"DROP TABLE IF EXISTS {partition[0]} CASCADE")
                
            # Drop the sequence if it exists
            cur.execute(f"DROP SEQUENCE IF EXISTS {table_name}_seq")
            
            # Drop the trigger function if it exists
            cur.execute(f"DROP FUNCTION IF EXISTS {table_name}_trigger_func()")
        else:
            # Drop as a regular table
            cur.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE")
            
        conn.commit()
        cur.close()
    except Exception as e:
        conn.rollback()
        raise Exception(f"Failed to drop table/view: {e}")