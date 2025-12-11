"""
Integration tests for PythonEvaluator with PraisonAI Bench

Tests the plugin working with the actual PraisonAI Bench system.
"""

import pytest
from praisonaibench_python import PythonEvaluator


class TestIntegration:
    """Integration tests for PythonEvaluator plugin"""
    
    @pytest.fixture
    def evaluator(self):
        """Create evaluator instance"""
        return PythonEvaluator()
    
    def test_plugin_interface_compatibility(self, evaluator):
        """Test that plugin implements required BaseEvaluator interface"""
        # Check required methods exist
        assert hasattr(evaluator, 'get_language')
        assert hasattr(evaluator, 'get_file_extension')
        assert hasattr(evaluator, 'evaluate')
        
        # Check methods are callable
        assert callable(evaluator.get_language)
        assert callable(evaluator.get_file_extension)
        assert callable(evaluator.evaluate)
    
    def test_evaluate_return_format(self, evaluator):
        """Test that evaluate returns correct format"""
        result = evaluator.evaluate(
            code='print("test")',
            test_name="format_test",
            prompt="Test prompt"
        )
        
        # Check required keys
        assert 'score' in result
        assert 'passed' in result
        assert 'feedback' in result
        assert 'details' in result
        
        # Check types
        assert isinstance(result['score'], int)
        assert isinstance(result['passed'], bool)
        assert isinstance(result['feedback'], list)
        assert isinstance(result['details'], dict)
        
        # Check score range
        assert 0 <= result['score'] <= 100
    
    def test_feedback_format(self, evaluator):
        """Test that feedback items have correct format"""
        result = evaluator.evaluate(
            code='print("test")',
            test_name="feedback_test",
            prompt="Test prompt"
        )
        
        for feedback_item in result['feedback']:
            assert 'level' in feedback_item
            assert 'message' in feedback_item
            assert feedback_item['level'] in ['success', 'warning', 'error', 'info']
    
    def test_multiple_test_scenarios(self, evaluator):
        """Test multiple common scenarios"""
        scenarios = [
            {
                'name': 'hello_world',
                'code': 'print("Hello World")',
                'expected': 'Hello World',
                'should_pass': True
            },
            {
                'name': 'math_calculation',
                'code': 'print(15 * 23)',
                'expected': '345',
                'should_pass': True
            },
            {
                'name': 'fibonacci',
                'code': '''
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)
print(fib(7))
''',
                'expected': '13',
                'should_pass': True
            },
            {
                'name': 'syntax_error',
                'code': 'print("test"',
                'expected': 'test',
                'should_pass': False
            }
        ]
        
        for scenario in scenarios:
            result = evaluator.evaluate(
                code=scenario['code'],
                test_name=scenario['name'],
                prompt=f"Test: {scenario['name']}",
                expected=scenario.get('expected')
            )
            
            assert result['passed'] == scenario['should_pass'], \
                f"Scenario {scenario['name']} failed: expected passed={scenario['should_pass']}, got {result['passed']}"
    
    def test_pass_threshold(self, evaluator):
        """Test that pass threshold is at 70 points"""
        # Test case that should score exactly 70 (syntax + execution)
        result = evaluator.evaluate(
            code='print("test")',
            test_name="threshold_test",
            prompt="Print test",
            expected="completely_different_output_12345"  # Won't match at all
        )
        
        # Should get 30 (syntax) + 40 (execution) + minimal for output = ~70-75
        assert result['score'] >= 70
        assert result['score'] <= 80  # Some fuzzy matching may give a few points
        assert result['passed'] is True
    
    def test_concurrent_evaluations(self, evaluator):
        """Test that evaluator can handle multiple evaluations"""
        codes = [
            'print(1)',
            'print(2)',
            'print(3)'
        ]
        
        results = []
        for i, code in enumerate(codes):
            result = evaluator.evaluate(
                code=code,
                test_name=f"concurrent_{i}",
                prompt="Print number"
            )
            results.append(result)
        
        # All should succeed
        assert all(r['passed'] for r in results)
        assert len(results) == 3
    
    def test_large_output(self, evaluator):
        """Test handling of large output"""
        code = '''
for i in range(100):
    print(f"Line {i}")
'''
        result = evaluator.evaluate(
            code=code,
            test_name="large_output",
            prompt="Print 100 lines"
        )
        
        assert result['passed'] is True
        assert 'output' in result['details']
        # Output should be captured
        assert len(result['details']['output']) > 0
    
    def test_code_with_imports(self, evaluator):
        """Test code that uses standard library imports"""
        code = '''
import math
result = math.sqrt(144)
print(int(result))
'''
        result = evaluator.evaluate(
            code=code,
            test_name="with_imports",
            prompt="Calculate square root",
            expected="12"
        )
        
        assert result['passed'] is True
        assert result['score'] == 100
    
    def test_error_message_clarity(self, evaluator):
        """Test that error messages are clear and helpful"""
        # Syntax error
        result = evaluator.evaluate(
            code='if True',  # Missing colon
            test_name="syntax_clarity",
            prompt="Test"
        )
        
        error_messages = [f['message'] for f in result['feedback'] if f['level'] == 'error']
        assert len(error_messages) > 0
        assert any('syntax' in msg.lower() for msg in error_messages)
        
        # Runtime error
        result = evaluator.evaluate(
            code='print(undefined)',
            test_name="runtime_clarity",
            prompt="Test"
        )
        
        error_messages = [f['message'] for f in result['feedback'] if f['level'] == 'error']
        assert len(error_messages) > 0
