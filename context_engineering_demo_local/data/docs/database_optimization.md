# Database Optimization Guide

## Introduction

Database optimization is crucial for application performance. A well-optimized database can handle more concurrent users, respond faster, and reduce infrastructure costs.

## Indexing Strategies

### When to Use Indexes
Indexes speed up read operations but slow down writes. Create indexes on:
- Primary keys (automatically indexed)
- Foreign keys for join operations
- Columns frequently used in WHERE clauses
- Columns used in ORDER BY or GROUP BY

### Index Types

**B-Tree Indexes** (Default)
- Best for equality and range queries
- Supports unique and non-unique indexes
- Example: `CREATE INDEX idx_user_email ON users(email)`

**Hash Indexes**
- Only for equality comparisons
- Faster than B-Tree for exact matches
- Not useful for range queries

**Full-Text Indexes**
- For text search operations
- Supports natural language queries
- Example: `CREATE FULLTEXT INDEX idx_content ON articles(content)`

**Composite Indexes**
- Index on multiple columns
- Order matters: most selective column first
- Example: `CREATE INDEX idx_user_status ON users(status, created_at)`

### Index Best Practices
- Don't over-index: each index adds write overhead
- Monitor index usage: remove unused indexes
- Keep indexes small: avoid indexing large text fields
- Update statistics regularly for optimal query plans

## Query Optimization

### Use EXPLAIN to Analyze Queries
```sql
EXPLAIN SELECT * FROM users WHERE email = 'user@example.com';
```

Look for:
- Table scans (bad) vs Index scans (good)
- High row counts being examined
- Nested loop joins on large tables

### Avoid SELECT *
Specify only needed columns:
```sql
-- Bad
SELECT * FROM users WHERE active = true;

-- Good
SELECT id, name, email FROM users WHERE active = true;
```

### Use Proper JOIN Types
- INNER JOIN: Most efficient when you need matching rows
- LEFT JOIN: Use when you need all left table rows
- Avoid CROSS JOIN unless necessary

### Optimize WHERE Clauses
```sql
-- Bad: Function on indexed column prevents index use
SELECT * FROM users WHERE YEAR(created_at) = 2024;

-- Good: Index can be used
SELECT * FROM users WHERE created_at >= '2024-01-01' 
AND created_at < '2025-01-01';
```

### Limit Result Sets
Always use LIMIT when you don't need all results:
```sql
SELECT * FROM products ORDER BY created_at DESC LIMIT 100;
```

## Database Design

### Normalization
Reduce data redundancy by organizing into related tables:

**3rd Normal Form (3NF)** is usually sufficient:
- No repeating groups
- All non-key columns depend on the primary key
- No transitive dependencies

### When to Denormalize
Sometimes denormalization improves performance:
- Read-heavy applications
- Complex joins become bottlenecks
- Calculated values used frequently

Store computed values:
```sql
-- Instead of calculating each time
ALTER TABLE orders ADD COLUMN total_amount DECIMAL(10,2);
```

### Use Appropriate Data Types
- Use smallest data type that fits your data
- INT vs BIGINT: 4 bytes vs 8 bytes
- VARCHAR vs TEXT: VARCHAR is faster for short strings
- DATE vs DATETIME vs TIMESTAMP: Choose precision needed

## Caching Strategies

### Query Result Caching
- Cache frequently accessed, rarely changing data
- Use Redis or Memcached
- Set appropriate TTL (Time To Live)

### Application-Level Caching
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_user_by_id(user_id):
    return db.query("SELECT * FROM users WHERE id = ?", user_id)
```

### Database Query Cache
Enable query caching in MySQL:
```sql
SET GLOBAL query_cache_size = 67108864; -- 64MB
SET GLOBAL query_cache_type = ON;
```

## Connection Pooling

Reuse database connections instead of creating new ones:

```python
# Using SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'postgresql://user:password@localhost/dbname',
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

Benefits:
- Reduced connection overhead
- Better resource utilization
- Controlled concurrency

## Partitioning

Split large tables into smaller pieces:

### Horizontal Partitioning (Sharding)
Split rows across multiple tables/databases:
- By date: old vs recent data
- By geography: US vs EU users
- By hash: user_id % 10

### Vertical Partitioning
Split columns into separate tables:
- Frequently vs rarely accessed columns
- Fixed vs variable-length columns

Example:
```sql
-- Partition by date range
CREATE TABLE orders_2024 PARTITION OF orders
FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

## Monitoring and Maintenance

### Regular Maintenance Tasks

**VACUUM (PostgreSQL)**
```sql
VACUUM ANALYZE users;
```

**OPTIMIZE TABLE (MySQL)**
```sql
OPTIMIZE TABLE users;
```

**Update Statistics**
```sql
ANALYZE TABLE users;
```

### Monitor Slow Queries

Enable slow query log:
```sql
-- MySQL
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2; -- seconds
```

Review regularly and optimize problem queries.

### Database Metrics to Monitor
- Query response time
- Connection pool utilization
- Cache hit ratio
- Disk I/O
- Lock waits and deadlocks
- Table/index sizes

## Scaling Strategies

### Vertical Scaling
Add more resources to existing server:
- More CPU, RAM, faster disks
- Limited by hardware constraints
- Simpler but has ceiling

### Horizontal Scaling

**Read Replicas**
- Offload read queries to replica servers
- Master handles writes, replicas handle reads
- Eventually consistent

**Sharding**
- Distribute data across multiple databases
- More complex application logic
- Nearly unlimited scaling

### Load Balancing
Distribute connections across multiple database servers:
- Round-robin
- Least connections
- Geographic proximity

## Transaction Optimization

### Use Appropriate Isolation Levels
- READ UNCOMMITTED: Fastest, least safe
- READ COMMITTED: Good balance (default for many DBs)
- REPEATABLE READ: Prevents non-repeatable reads
- SERIALIZABLE: Slowest, most safe

### Keep Transactions Short
```python
# Bad: Long transaction
with transaction:
    data = slow_api_call()  # Network call in transaction!
    db.insert(data)

# Good: Minimize transaction time
data = slow_api_call()
with transaction:
    db.insert(data)
```

### Batch Operations
```sql
-- Bad: Multiple individual inserts
INSERT INTO users (name) VALUES ('Alice');
INSERT INTO users (name) VALUES ('Bob');

-- Good: Batch insert
INSERT INTO users (name) VALUES ('Alice'), ('Bob'), ('Charlie');
```

## Backup and Recovery

### Backup Strategies
- **Full backup**: Complete database copy
- **Incremental backup**: Only changed data
- **Point-in-time recovery**: Restore to specific moment

### Test Your Backups
Regularly test restoration process:
- Verify backup integrity
- Measure recovery time
- Document recovery procedures

## Conclusion

Database optimization is an ongoing process. Start with proper indexing and query optimization, monitor performance metrics, and scale as needed. Always measure before and after optimization to ensure improvements.

Remember: Premature optimization is the root of all evil. Optimize based on actual bottlenecks, not assumptions.
