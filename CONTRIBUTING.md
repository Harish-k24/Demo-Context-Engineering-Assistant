# Contributing to Context Engineering Assistant

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## 🌟 Ways to Contribute

- 🐛 **Report Bugs** - Found an issue? Let us know!
- ✨ **Suggest Features** - Have ideas? We'd love to hear them!
- 📝 **Improve Documentation** - Help make our docs better
- 🔧 **Submit Code** - Fix bugs or add features
- 🧪 **Write Tests** - Increase test coverage
- 🎨 **Enhance UI** - Make the interface better

## 🚀 Getting Started

### 1. Fork the Repository

Click the "Fork" button at the top right of the repository page.

### 2. Clone Your Fork

```powershell
git clone https://github.com/your-username/context_engineering_demo_local.git
cd context_engineering_demo_local
```

### 3. Set Up Development Environment

```powershell
# Create virtual environment
py -m venv .venv
.\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest black flake8 mypy

# Start Milvus
docker-compose up -d
```

### 4. Create a Branch

```powershell
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

## 📝 Development Guidelines

### Code Style

We follow **PEP 8** Python style guide:

```powershell
# Format code with Black
black .

# Check style with flake8
flake8 .

# Type checking with mypy
mypy .
```

### Coding Standards

- Use **type hints** for function parameters and returns
- Write **docstrings** for all functions and classes
- Keep functions **small and focused** (< 50 lines)
- Use **meaningful variable names**
- Add **comments** for complex logic
- Follow **DRY principle** (Don't Repeat Yourself)

### Example Function

```python
def process_query(query: str, user_id: str = "default") -> dict:
    """
    Process a user query and return results with sources.
    
    Args:
        query: Natural language question from user
        user_id: Unique identifier for user context
        
    Returns:
        Dictionary containing answer, sources, and metadata
        
    Raises:
        ValueError: If query is empty
        ConnectionError: If Milvus is unreachable
    """
    if not query.strip():
        raise ValueError("Query cannot be empty")
    
    # Implementation here...
    return {"answer": "...", "sources": [...]}
```

### Testing

All new features must include tests:

```powershell
# Run all tests
pytest

# Run specific test file
pytest tests/test_your_feature.py

# Run with coverage
pytest --cov=. --cov-report=html
```

**Test Structure:**

```python
import pytest

def test_process_query_success():
    """Test successful query processing"""
    result = process_query("What is machine learning?")
    assert "answer" in result
    assert len(result["sources"]) > 0

def test_process_query_empty():
    """Test empty query raises error"""
    with pytest.raises(ValueError):
        process_query("")
```

## 📁 Project Structure

When adding new features, follow this structure:

```
context_engineering_demo_local/
├── ingestors/          # Data source integrations
├── agents/             # AI agent implementations
├── vector/             # Vector database operations
├── memory/             # Memory storage systems
├── app/                # FastAPI endpoints
├── tests/              # Test files (mirror structure)
└── docs/               # Documentation
```

## 🎯 Contribution Workflow

### 1. Make Changes

- Edit code following style guidelines
- Add tests for new functionality
- Update documentation as needed

### 2. Test Your Changes

```powershell
# Run tests
pytest

# Check code style
black .
flake8 .

# Test manually
py test_api_keys.py
.\start_all.ps1
```

### 3. Commit Changes

Use **conventional commits**:

```powershell
# Format: <type>: <description>
git commit -m "feat: add new arXiv paper filtering"
git commit -m "fix: resolve Milvus connection timeout"
git commit -m "docs: update API keys guide"
git commit -m "test: add tests for filter agent"
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style (formatting, etc.)
- `refactor` - Code refactoring
- `test` - Adding tests
- `chore` - Maintenance tasks

### 4. Push to Your Fork

```powershell
git push origin feature/your-feature-name
```

### 5. Create Pull Request

1. Go to your fork on GitHub
2. Click "New Pull Request"
3. Select your branch
4. Fill out the PR template:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement

## Testing
- [ ] Tests pass locally
- [ ] Added new tests
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No breaking changes
```

## 🐛 Reporting Bugs

### Before Reporting

1. **Search existing issues** - Check if it's already reported
2. **Update dependencies** - Make sure you're using latest version
3. **Test configuration** - Run `py test_api_keys.py`

### Bug Report Template

```markdown
## Bug Description
Clear description of the bug

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- OS: Windows 11
- Python: 3.10.5
- Milvus: 2.4.0
- Browser: Chrome 120

## Logs
```
Paste relevant logs here
```

## Screenshots
If applicable
```

## ✨ Suggesting Features

### Feature Request Template

```markdown
## Feature Description
Clear description of the feature

## Use Case
Why is this needed? Who benefits?

## Proposed Solution
How it could work

## Alternatives Considered
Other approaches you've thought about

## Additional Context
Screenshots, examples, etc.
```

## 📚 Documentation

### Updating Documentation

When changing functionality:

1. Update relevant docs in `docs/` folder
2. Update README.md if needed
3. Add inline code comments
4. Update API documentation

### Documentation Standards

- Use **Markdown** for all docs
- Include **code examples**
- Add **screenshots** for UI changes
- Keep **tone professional but friendly**
- Use **consistent formatting**

## 🎨 UI/UX Contributions

### Streamlit UI Guidelines

- Maintain **cyberpunk theme** consistency
- Use **emoji icons** for visual clarity
- Add **loading indicators** for async operations
- Include **error messages** that guide users
- Test on **different screen sizes**

### Color Scheme

```python
# Primary colors
PRIMARY = "#00ffff"      # Cyan
SECONDARY = "#ff00ff"    # Magenta
ACCENT = "#00ff88"       # Green
BACKGROUND = "#0a0015"   # Dark purple
```

## 🔒 Security

### Reporting Security Issues

**DO NOT** create public issues for security vulnerabilities.

Instead:
1. Email: security@example.com
2. Include detailed description
3. Wait for response before disclosure

### Security Best Practices

- Never commit API keys or secrets
- Use `.env` for sensitive data
- Validate all user inputs
- Sanitize outputs
- Keep dependencies updated

## 📋 Pull Request Checklist

Before submitting your PR:

- [ ] Code follows style guidelines (Black, PEP 8)
- [ ] All tests pass (`pytest`)
- [ ] New tests added for features
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] No merge conflicts
- [ ] PR description is complete
- [ ] Screenshots added (if UI changes)
- [ ] Breaking changes noted

## 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Given credit in documentation

## 💬 Questions?

- **Documentation:** Check [docs/README.md](docs/README.md)
- **Discussions:** Use GitHub Discussions
- **Chat:** Join our community (link TBD)

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Context Engineering Assistant! 🎉
