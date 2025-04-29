# PostgreSQL Data Fragmentation Project

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-blue)
![Python](https://img.shields.io/badge/Python-3.9-green)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![License](https://img.shields.io/badge/License-Custom-yellow)

A sophisticated implementation of horizontal data fragmentation techniques in PostgreSQL, focusing on range and round-robin partitioning strategies. This project demonstrates advanced database partitioning concepts in a containerized environment.

## 🚀 Features

### Range Partitioning
- Leverages PostgreSQL's native range partitioning capabilities
- Implements country-based partitioning with precise range boundaries
- Includes intelligent default partition handling
- Optimizes query performance through partition pruning

### Round-Robin Partitioning
- Custom implementation using PostgreSQL triggers and sequences
- Ensures balanced data distribution across multiple partitions
- Provides transparent access through unified view
- Maintains data integrity with transaction management

### Data Management
- Streamlined CSV data ingestion pipeline
- Dynamic schema adaptation based on input data
- Comprehensive error handling and logging
- Support for large-scale datasets

## 📂 Project Structure

```
.
├── data/
│   └── customers.csv
├── assignment4.py          # Core implementation of fragmentation logic
├── test_fragmentation.py   # Test suite for verification
├── Dockerfile              # PostgreSQL container configuration
├── Dockerfile.python       # Python application container
├── docker-compose.yml      # Multi-container orchestration
├── init.sql                # Database initialization script
└── requirements.txt        # Python dependencies
```

## 🔧 Setup & Installation

### Prerequisites
- Docker Engine (20.10+)
- Docker Compose (2.0+)

### Deployment
```bash
# Stop any existing containers and remove volumes
docker-compose down -v

# Build and start the containers
docker-compose up --build
```

## 💻 Implementation Details

### Range Partitioning Strategy
Data is partitioned based on country names with the following ranges:
- **Partition 1**: Countries A-E
- **Partition 2**: Countries F-L
- **Partition 3**: Countries M-S
- **Partition 4**: Countries T-Z and any outliers

### Round-Robin Distribution
- Evenly distributes records across 4 balanced partitions
- Uses a sequence-based assignment algorithm
- Maintains consistent access performance regardless of partition

## 🧪 Testing & Verification

The included test suite demonstrates:
- Data loading functionality and integrity
- Range partition boundary handling
- Round-robin distribution balance
- Cross-partition query performance

## ⚙️ Configuration Options

### Database Environment
- PostgreSQL 14 with optimized configuration
- Persistent volume storage for data durability
- Health monitoring for reliability

### Application Environment
- Python 3.9 runtime
- Dependency management via requirements.txt
- Connection pooling for efficient database access

## 🛠️ Development Guidelines

### Extending Functionality
1. Modify partition definitions in test_fragmentation.py
2. Update core functionality in assignment4.py
3. Run tests to verify changes

### Contributing
Contributions are welcome! Please refer to our contribution guidelines.

## 👤 Author

Developed by Chandrayee  
© 2025 All Rights Reserved

## 📜 License

This project is licensed under a custom license - see the [LICENSE.txt](LICENSE.txt) file for details.

## 🙏 Acknowledgments

Special thanks to the PostgreSQL community for their excellent documentation and support.
