# Python Best Practices

## Code Style and Formatting

### PEP 8 Guidelines
Follow PEP 8, Python's official style guide. Key principles:
- Use 4 spaces for indentation (never tabs)
- Limit lines to 79 characters for code, 72 for comments
- Use blank lines to separate functions and classes
- Use descriptive variable names: `user_count` not `uc`

### Naming Conventions
- **Functions and variables**: lowercase_with_underscores
- **Classes**: CapitalizedWords (PascalCase)
- **Constants**: UPPER_CASE_WITH_UNDERSCORES
- **Private methods**: _leading_underscore
- **Dunder methods**: __double_leading_and_trailing__

## Project Structure

```
my_project/
├── src/
│   ├── __init__.py
│   ├── main.py
│   └── utils.py
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── docs/
├── requirements.txt
├── setup.py
└── README.md
```

## Virtual Environments

Always use virtual environments to isolate project dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Unix/MacOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Error Handling

### Use Specific Exceptions
```python
# Bad
try:
    value = my_dict['key']
except:
    pass

# Good
try:
    value = my_dict['key']
except KeyError:
    value = default_value
    logger.warning(f"Key not found, using default: {default_value}")
```

### Context Managers
Use context managers for resource management:
```python
# Good - automatically closes file
with open('data.txt', 'r') as f:
    data = f.read()

# Also works for databases, network connections, locks
```

## Type Hints

Use type hints for better code documentation and IDE support:

```python
def process_data(items: list[str], threshold: float = 0.5) -> dict[str, int]:
    """Process items and return counts above threshold."""
    result: dict[str, int] = {}
    for item in items:
        if len(item) > threshold:
            result[item] = len(item)
    return result
```

## Documentation

### Docstrings
Always document functions, classes, and modules:

```python
def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate cosine similarity between two text strings.
    
    Args:
        text1: First text string
        text2: Second text string
        
    Returns:
        Similarity score between 0 and 1
        
    Raises:
        ValueError: If either text is empty
    """
    if not text1 or not text2:
        raise ValueError("Text strings cannot be empty")
    # Implementation here
```

## Testing

### Write Tests
Use pytest for testing:

```python
import pytest

def test_process_data():
    result = process_data(['hello', 'world'], threshold=3.0)
    assert 'hello' in result
    assert result['hello'] == 5

def test_invalid_input():
    with pytest.raises(ValueError):
        process_data([], threshold=-1)
```

### Test Coverage
Aim for high test coverage, especially for critical paths:
```bash
pytest --cov=src --cov-report=html
```

## Performance Optimization

### Use Built-in Functions
Built-ins are optimized in C:
```python
# Slow
result = []
for x in data:
    result.append(x * 2)

# Fast
result = [x * 2 for x in data]

# Even faster for large data
result = list(map(lambda x: x * 2, data))
```

### Profile Before Optimizing
Use profilers to find bottlenecks:
```python
import cProfile
cProfile.run('my_function()')
```

### Use Generators for Large Data
```python
# Memory efficient
def read_large_file(filename):
    with open(filename) as f:
        for line in f:
            yield line.strip()

# Instead of loading entire file
```

## Security Best Practices

1. **Never hardcode secrets**: Use environment variables or secret management
2. **Validate user input**: Always sanitize and validate
3. **Use parameterized queries**: Prevent SQL injection
4. **Keep dependencies updated**: Regularly update packages for security patches
5. **Use secrets module**: For cryptographically secure random numbers

```python
import os
import secrets

# Good
api_key = os.environ.get('API_KEY')

# Bad
api_key = "sk-1234567890abcdef"

# Secure random token
token = secrets.token_urlsafe(32)
```

## Logging

Use proper logging instead of print statements:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

logger.info("Processing started")
logger.warning("Unusual condition detected")
logger.error("Failed to process item", exc_info=True)
```

## Dependency Management

### requirements.txt
Pin your dependencies for reproducibility:
```
requests==2.31.0
pandas>=2.0.0,<3.0.0
numpy~=1.24.0
```

### Use Poetry or Pipenv
Modern tools for better dependency management:
```bash
# Poetry
poetry add requests
poetry install

# Pipenv
pipenv install requests
pipenv lock
```

## Code Quality Tools

Use automated tools to maintain quality:

- **black**: Code formatter
- **flake8**: Linting
- **mypy**: Type checking
- **pylint**: Advanced linting
- **isort**: Import sorting
- **bandit**: Security linting

```bash
black src/
flake8 src/
mypy src/
isort src/
```

## Conclusion

Following these best practices will make your Python code more maintainable, readable, and professional. Remember: code is read more often than it's written, so prioritize clarity and consistency.
