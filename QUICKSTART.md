# Quick Start Guide - PraisonAI Bench Python Plugin

## ✅ Installation Complete!

Your Python evaluator plugin is fully set up and ready to use.

## 📂 Project Structure

```
praisonaibench-python/
├── src/praisonaibench_python/    # Plugin source code
│   ├── __init__.py               # Plugin exports
│   ├── evaluator.py              # Main evaluator class
│   └── version.py                # Version info
├── tests/                        # Comprehensive tests (31 tests, all passing)
│   ├── test_evaluator.py         # Unit tests
│   └── test_integration.py       # Integration tests
├── examples/                     # Example test suites
│   ├── simple_tests.yaml         # Basic Python tests
│   ├── advanced_tests.yaml       # Complex challenges
│   └── algorithm_tests.yaml      # Algorithm tests
├── .env                          # Configuration (API key included)
├── .env.example                  # Configuration template
├── pyproject.toml                # Project config (uv compatible)
├── README.md                     # Full documentation
├── LICENSE                       # MIT License
└── .gitignore                    # Git ignore rules
```

## 🚀 Quick Test

### 1. Run Example Tests

```bash
cd /Users/praison/praisonaibench-python

# Run simple tests
praisonaibench --suite examples/simple_tests.yaml --model gpt-4o-mini

# Run advanced tests
praisonaibench --suite examples/advanced_tests.yaml --model gpt-4o-mini

# Run algorithm tests
praisonaibench --suite examples/algorithm_tests.yaml --model gpt-4o-mini
```

### 2. Run Unit Tests

```bash
cd /Users/praison/praisonaibench-python

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=praisonaibench_python --cov-report=html
```

### 3. Test Programmatically

```python
from praisonaibench_python import PythonEvaluator

# Create evaluator
evaluator = PythonEvaluator()

# Evaluate code
result = evaluator.evaluate(
    code='print("Hello World")',
    test_name="hello",
    prompt="Print Hello World",
    expected="Hello World"
)

print(f"Score: {result['score']}/100")
print(f"Passed: {result['passed']}")
```

## 📊 Test Results

✅ **All 31 Tests Passing!**

- Unit Tests: 22/22 ✅
- Integration Tests: 9/9 ✅
- Coverage: Comprehensive

## 🔑 Configuration

Your `.env` file is already configured with:
- ✅ OpenAI API Key
- ✅ Default Model: gpt-4o-mini
- ✅ Execution Timeout: 5 seconds

## 🎯 What's Included

### Core Features
- ✅ Syntax validation (AST-based)
- ✅ Safe code execution (subprocess with timeout)
- ✅ Output comparison (fuzzy matching)
- ✅ Detailed feedback and scoring

### Security
- ✅ Subprocess isolation
- ✅ Timeout protection
- ✅ Resource limits
- ✅ Error handling

### Testing
- ✅ 31 comprehensive tests
- ✅ Unit and integration tests
- ✅ Multiple test scenarios
- ✅ Edge case coverage

### Documentation
- ✅ Comprehensive README
- ✅ API documentation
- ✅ Usage examples
- ✅ Integration guide

## 📝 Example Test Suite

Create `my_tests.yaml`:

```yaml
tests:
  - name: "hello_world"
    language: "python"
    prompt: "Write Python code that prints 'Hello World'"
    expected: "Hello World"
  
  - name: "fibonacci"
    language: "python"
    prompt: "Calculate the 10th Fibonacci number"
    expected: "55"
```

Run it:

```bash
praisonaibench --suite my_tests.yaml --model gpt-4o-mini
```

## 🔧 Customisation

### Custom Timeout

```python
evaluator = PythonEvaluator(timeout=10)
```

### Custom Python Executable

```python
evaluator = PythonEvaluator(
    python_executable="/path/to/python3.11"
)
```

## 📚 Next Steps

1. **Read the full README**: `README.md` for detailed documentation
2. **Explore examples**: Check `examples/` for more test suites
3. **Run tests**: `pytest tests/ -v` to see all tests in action
4. **Create your tests**: Write custom test suites for your needs

## 🎉 Success Indicators

✅ Plugin installed successfully  
✅ All 31 tests passing  
✅ Plugin discovered by PraisonAI Bench  
✅ Ready for production use  

## 📞 Support

- **Documentation**: See `README.md`
- **Examples**: Check `examples/` directory
- **Tests**: Run `pytest tests/ -v`
- **Issues**: Report on GitHub

---

**Your Python evaluator plugin is fully operational! 🚀**
