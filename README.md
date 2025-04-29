# PostgreSQL Data Fragmentation Project

This project implements data partitioning approaches using PostgreSQL, focusing on horizontal fragmentation strategies including range and round-robin partitioning. The implementation is containerized using Docker for easy deployment and testing.

## Features

### 1. Range Partitioning
- Implements PostgreSQL's native range partitioning
- Handles country-based partitioning with proper range management
- Includes default partition for values outside defined ranges
- Automatically distributes data based on partition keys

### 2. Round-Robin Partitioning
- Custom implementation using PostgreSQL triggers
- Even distribution across multiple partitions
- Sequence-based distribution mechanism
- Unified view access to partitioned data

### 3. Data Loading
- Efficient CSV data loading
- Dynamic table creation based on CSV structure
- Transaction management and error handling
- Support for large datasets

## Project Structure

```
.
├── data/
│   └── customers.csv
├── assignment4.py
├── test_fragmentation.py
├── Dockerfile
├── Dockerfile.python
├── docker-compose.yml
├── init.sql
└── requirements.txt
```

## Setup Instructions

1. Prerequisites:
   - Docker
   - Docker Compose

2. Running the Project:
   ```bash
   # Clean up any existing containers
   docker-compose down -v

   # Build and start containers
   docker-compose up --build
   ```

## Implementation Details

### Range Partitioning
- Partitions data based on country names
- Range definitions:
  - A-E: First partition
  - F-L: Second partition
  - M-S: Third partition
  - T-Z: Fourth partition (including default)

### Round-Robin Partitioning
- Distributes data evenly across 4 partitions
- Uses triggers and sequences for distribution
- Maintains data balance across partitions

## Testing

The project includes comprehensive tests demonstrating:
- Data loading functionality
- Range partitioning operation
- Round-robin partitioning effectiveness
- Data distribution verification

## Environment Configuration

### PostgreSQL Container
- PostgreSQL 14
- Superuser permissions
- Health checks enabled
- Persistent volume storage

### Python Application Container
- Python 3.9
- Required dependencies via requirements.txt
- PostgreSQL client tools
- Automatic database connection management

## Development

To extend or modify the project:

1. Modify Partitioning Logic:
   - Update range definitions in test_fragmentation.py
   - Modify partition count in round-robin implementation

2. Add New Features:
   - Extend assignment4.py with new functions
   - Add corresponding tests in test_fragmentation.py

## Author and License

Developed by Chandrayee
Copyright © 2025

## Acknowledgments

Special thanks to the PostgreSQL community for the excellent documentation and support.
