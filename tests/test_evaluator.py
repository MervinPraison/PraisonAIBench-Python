"""
Unit tests for PythonEvaluator

Tests cover:
- Code extraction from markdown
- Syntax validation
- Code execution
- Output comparison
- Error handling
- Timeout protection
"""

import pytest
from praisonaibench_python import PythonEvaluator


class TestPythonEvaluator:
    """Test suite for PythonEvaluator class"""
    
    @pytest.fixture
    def evaluator(self):
        """Create a PythonEvaluator instance for testing"""
        return PythonEvaluator(timeout=3)
    
    def test_get_language(self, evaluator):
        """Test that get_language returns 'python'"""
        assert evaluator.get_language() == 'python'
    
    def test_get_file_extension(self, evaluator):
        """Test that get_file_extension returns 'py'"""
        assert evaluator.get_file_extension() == 'py'
    
    def test_extract_code_from_markdown(self, evaluator):
        """Test code extraction from markdown blocks"""
        # Python code block
        code_with_markdown = '```python\nprint("Hello")\n```'
        extracted = evaluator._extract_code(code_with_markdown)
        assert extracted == 'print("Hello")'
        
        # Py code block
        code_with_py = '```py\nprint("World")\n```'
        extracted = evaluator._extract_code(code_with_py)
        assert extracted == 'print("World")'
        
        # Generic code block
        code_generic = '```\nprint("Test")\n```'
        extracted = evaluator._extract_code(code_generic)
        assert extracted == 'print("Test")'
    
    def test_extract_code_raw(self, evaluator):
        """Test extraction of raw code without markdown"""
        raw_code = 'print("Hello World")'
        extracted = evaluator._extract_code(raw_code)
        assert extracted == raw_code
    
    def test_valid_syntax(self, evaluator):
        """Test syntax validation for valid Python code"""
        valid_code = 'print("Hello World")'
        is_valid, error, details = evaluator._validate_syntax(valid_code)
        assert is_valid is True
        assert error is None
    
    def test_invalid_syntax(self, evaluator):
        """Test syntax validation for invalid Python code"""
        invalid_code = 'print("Hello World"'  # Missing closing parenthesis
        is_valid, error, details = evaluator._validate_syntax(invalid_code)
        assert is_valid is False
        assert error is not None
        # Check for syntax error indicators
        assert any(keyword in error.lower() for keyword in ['eof', 'parenthesis', 'closed', '('])
    
    def test_syntax_with_imports(self, evaluator):
        """Test that imports are detected in syntax validation"""
        code_with_imports = '''
import os
import sys
from math import sqrt

print("Hello")
'''
        is_valid, error, details = evaluator._validate_syntax(code_with_imports)
        assert is_valid is True
        assert 'imports' in details
        assert 'os' in details['imports']
        assert 'sys' in details['imports']
    
    def test_execute_simple_code(self, evaluator):
        """Test execution of simple Python code"""
        code = 'print("Hello World")'
        success, output, error = evaluator._execute_code(code)
        assert success is True
        assert output == "Hello World"
        assert error is None
    
    def test_execute_code_with_calculation(self, evaluator):
        """Test execution of code with calculations"""
        code = 'result = 15 * 23\nprint(result)'
        success, output, error = evaluator._execute_code(code)
        assert success is True
        assert output == "345"
    
    def test_execute_code_with_error(self, evaluator):
        """Test execution of code that raises an error"""
        code = 'print(undefined_variable)'
        success, output, error = evaluator._execute_code(code)
        assert success is False
        assert error is not None
        assert 'undefined_variable' in error or 'NameError' in error
    
    def test_execute_code_timeout(self, evaluator):
        """Test that long-running code times out"""
        code = 'import time\ntime.sleep(10)'
        success, output, error = evaluator._execute_code(code)
        assert success is False
        assert 'Timeout' in error or 'timeout' in error.lower()
    
    def test_compare_output_exact_match(self, evaluator):
        """Test output comparison with exact match"""
        score, similarity = evaluator._compare_output("Hello World", "Hello World")
        assert score == 30
        assert similarity == 1.0
    
    def test_compare_output_case_insensitive(self, evaluator):
        """Test output comparison is case insensitive"""
        score, similarity = evaluator._compare_output("HELLO WORLD", "hello world")
        assert score == 30
        assert similarity == 1.0
    
    def test_compare_output_partial_match(self, evaluator):
        """Test output comparison with partial match"""
        score, similarity = evaluator._compare_output(
            "The answer is 345", 
            "345"
        )
        # Should have high similarity since expected is contained in actual
        assert score >= 20
        assert similarity >= 0.5
    
    def test_compare_output_no_match(self, evaluator):
        """Test output comparison with no match"""
        score, similarity = evaluator._compare_output("Hello", "Goodbye")
        assert score < 15
        assert similarity < 0.5
    
    def test_evaluate_valid_code(self, evaluator):
        """Test full evaluation of valid code"""
        code = 'print("Hello World")'
        result = evaluator.evaluate(
            code=code,
            test_name="test_hello",
            prompt="Write Python code that prints Hello World",
            expected="Hello World"
        )
        
        assert result['score'] == 100  # 30 + 40 + 30
        assert result['passed'] is True
        assert len(result['feedback']) > 0
        assert 'details' in result
    
    def test_evaluate_code_without_expected(self, evaluator):
        """Test evaluation without expected output"""
        code = 'print("Test")'
        result = evaluator.evaluate(
            code=code,
            test_name="test_no_expected",
            prompt="Write Python code"
        )
        
        assert result['score'] == 70  # 30 + 40 (no expected comparison)
        assert result['passed'] is True
    
    def test_evaluate_code_with_syntax_error(self, evaluator):
        """Test evaluation of code with syntax error"""
        code = 'print("Hello"'  # Missing closing parenthesis
        result = evaluator.evaluate(
            code=code,
            test_name="test_syntax_error",
            prompt="Write Python code"
        )
        
        assert result['score'] < 70
        assert result['passed'] is False
        # Should have error feedback
        error_feedback = [f for f in result['feedback'] if f['level'] == 'error']
        assert len(error_feedback) > 0
    
    def test_evaluate_code_with_runtime_error(self, evaluator):
        """Test evaluation of code with runtime error"""
        code = 'print(1/0)'  # Division by zero
        result = evaluator.evaluate(
            code=code,
            test_name="test_runtime_error",
            prompt="Write Python code"
        )
        
        assert result['score'] == 30  # Only syntax passes
        assert result['passed'] is False
    
    def test_evaluate_code_from_markdown(self, evaluator):
        """Test evaluation of code wrapped in markdown"""
        code = '```python\nprint("Hello World")\n```'
        result = evaluator.evaluate(
            code=code,
            test_name="test_markdown",
            prompt="Write Python code that prints Hello World",
            expected="Hello World"
        )
        
        assert result['score'] == 100
        assert result['passed'] is True
    
    def test_evaluate_factorial_function(self, evaluator):
        """Test evaluation of factorial function"""
        code = '''
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n-1)

print(factorial(5))
'''
        result = evaluator.evaluate(
            code=code,
            test_name="test_factorial",
            prompt="Write a Python function that calculates factorial",
            expected="120"
        )
        
        assert result['passed'] is True
        assert result['score'] >= 70
    
    def test_score_breakdown_in_details(self, evaluator):
        """Test that score breakdown is included in details"""
        code = 'print("Test")'
        result = evaluator.evaluate(
            code=code,
            test_name="test_breakdown",
            prompt="Write Python code"
        )
        
        assert 'details' in result
        assert 'score_breakdown' in result['details']
        breakdown = result['details']['score_breakdown']
        assert 'syntax' in breakdown
        assert 'execution' in breakdown
        assert 'output_match' in breakdown
