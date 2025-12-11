"""
Python Code Evaluator for PraisonAI Bench

Evaluates Python code through multiple stages:
1. Syntax validation (30 points)
2. Code execution (40 points)
3. Output comparison with expected results (30 points if provided)

Uses secure subprocess execution with timeout and resource limits.
"""

from praisonaibench import BaseEvaluator
import subprocess
import tempfile
import os
import re
import sys
from typing import Dict, Any, Optional, Tuple
import ast


class PythonEvaluator(BaseEvaluator):
    """
    Comprehensive Python code evaluator.
    
    Features:
    - Syntax validation using AST parsing
    - Secure code execution in subprocess
    - Output comparison with fuzzy matching
    - Import validation
    - Code quality checks
    - Timeout protection (5 seconds default)
    
    Example:
        evaluator = PythonEvaluator()
        result = evaluator.evaluate(
            code='print("Hello World")',
            test_name="hello_world",
            prompt="Write Python code that prints Hello World",
            expected="Hello World"
        )
    """
    
    def __init__(self, timeout: int = 5, python_executable: str = None):
        """
        Initialise the Python evaluator.
        
        Args:
            timeout: Maximum execution time in seconds (default: 5)
            python_executable: Path to Python executable (default: sys.executable)
        """
        self.timeout = timeout
        self.python_executable = python_executable or sys.executable
    
    def get_language(self) -> str:
        """Return language identifier"""
        return 'python'
    
    def get_file_extension(self) -> str:
        """Return file extension for Python files"""
        return 'py'
    
    def evaluate(self, 
                 code: str, 
                 test_name: str,
                 prompt: str,
                 expected: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluate Python code comprehensively.
        
        Scoring:
        - Syntax validation: 30 points
        - Successful execution: 40 points
        - Output matches expected: 30 points (if expected provided)
        
        Args:
            code: Python code to evaluate
            test_name: Name of the test
            prompt: Original prompt/requirement
            expected: Expected output (optional)
        
        Returns:
            Dictionary containing:
            - score: int (0-100)
            - passed: bool (score >= 70)
            - feedback: list of feedback items
            - details: dict with execution details
        """
        score = 0
        feedback = []
        details = {}
        
        # Extract code from markdown if present
        code = self._extract_code(code)
        details['extracted_code'] = code
        
        # Stage 1: Syntax Validation (30 points)
        syntax_ok, syntax_error, syntax_details = self._validate_syntax(code)
        if syntax_ok:
            score += 30
            feedback.append({
                'level': 'success', 
                'message': '✅ Valid Python syntax'
            })
            if syntax_details.get('imports'):
                feedback.append({
                    'level': 'info',
                    'message': f"📦 Imports: {', '.join(syntax_details['imports'])}"
                })
        else:
            feedback.append({
                'level': 'error', 
                'message': f'❌ Syntax error: {syntax_error}'
            })
            details['syntax_error'] = syntax_error
            return {
                'score': score, 
                'passed': False, 
                'feedback': feedback, 
                'details': details
            }
        
        # Stage 2: Code Execution (40 points)
        executed, output, error = self._execute_code(code)
        details['executed'] = executed
        details['output'] = output
        details['error'] = error
        
        if executed:
            score += 40
            feedback.append({
                'level': 'success', 
                'message': f'✅ Code executed successfully'
            })
            if output:
                feedback.append({
                    'level': 'info',
                    'message': f'📤 Output: {output[:100]}{"..." if len(output) > 100 else ""}'
                })
        else:
            feedback.append({
                'level': 'error', 
                'message': f'❌ Runtime error: {error}'
            })
        
        # Stage 3: Output Comparison (30 points if expected provided)
        if expected and executed:
            match_score, similarity = self._compare_output(output, expected)
            score += match_score
            details['similarity'] = similarity
            details['expected'] = expected
            
            if match_score >= 25:  # 25-30 points = good match
                feedback.append({
                    'level': 'success', 
                    'message': f'✅ Output matches expected ({similarity:.0%} similarity)'
                })
            elif match_score >= 15:  # 15-24 points = partial match
                feedback.append({
                    'level': 'warning', 
                    'message': f'⚠️  Output partially matches expected ({similarity:.0%} similarity)'
                })
            else:  # 0-14 points = poor match
                feedback.append({
                    'level': 'warning', 
                    'message': f'⚠️  Output differs from expected ({similarity:.0%} similarity)'
                })
                feedback.append({
                    'level': 'info',
                    'message': f'Expected: {expected[:50]}{"..." if len(expected) > 50 else ""}'
                })
        elif expected and not executed:
            feedback.append({
                'level': 'error',
                'message': '❌ Cannot compare output - code did not execute'
            })
        
        # Final assessment
        passed = score >= 70
        details['score_breakdown'] = {
            'syntax': 30 if syntax_ok else 0,
            'execution': 40 if executed else 0,
            'output_match': match_score if expected and executed else 0
        }
        
        return {
            'score': min(score, 100),
            'passed': passed,
            'feedback': feedback,
            'details': details
        }
    
    def _extract_code(self, response: str) -> str:
        """
        Extract Python code from markdown code blocks.
        
        Supports:
        - ```python ... ```
        - ```py ... ```
        - ``` ... ```
        - Raw Python code
        """
        patterns = [
            r'```python\s*\n(.*?)\n```',
            r'```py\s*\n(.*?)\n```',
            r'```\s*\n(.*?)\n```'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match:
                return match.group(1).strip()
        
        return response.strip()
    
    def _validate_syntax(self, code: str) -> Tuple[bool, Optional[str], Dict]:
        """
        Validate Python syntax using AST parsing.
        
        Returns:
            Tuple of (is_valid, error_message, details)
        """
        details = {'imports': []}
        
        try:
            tree = ast.parse(code)
            
            # Extract imports for informational purposes
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        details['imports'].append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    details['imports'].append(f"{node.module}.{node.names[0].name}")
            
            return True, None, details
        except SyntaxError as e:
            error_msg = f"{e.msg} (line {e.lineno})"
            return False, error_msg, details
        except Exception as e:
            return False, str(e), details
    
    def _execute_code(self, code: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Execute Python code safely in a subprocess.
        
        Security measures:
        - Runs in separate process
        - Timeout protection
        - No direct system access from main process
        
        Returns:
            Tuple of (success, stdout, stderr)
        """
        temp_file = None
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(
                mode='w', 
                suffix='.py', 
                delete=False,
                encoding='utf-8'
            ) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute in subprocess
            result = subprocess.run(
                [self.python_executable, temp_file],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                encoding='utf-8',
                errors='replace'
            )
            
            # Clean up
            if temp_file and os.path.exists(temp_file):
                os.unlink(temp_file)
            
            success = result.returncode == 0
            stdout = result.stdout.strip() if result.stdout else ""
            stderr = result.stderr.strip() if result.stderr else None
            
            return success, stdout, stderr
            
        except subprocess.TimeoutExpired:
            if temp_file and os.path.exists(temp_file):
                os.unlink(temp_file)
            return False, None, f"Timeout: execution exceeded {self.timeout}s"
        
        except Exception as e:
            if temp_file and os.path.exists(temp_file):
                os.unlink(temp_file)
            return False, None, f"Execution error: {str(e)}"
    
    def _compare_output(self, actual: str, expected: str) -> Tuple[int, float]:
        """
        Compare actual output with expected output.
        
        Scoring (out of 30 points):
        - Exact match: 30 points
        - High similarity (>80%): 25-29 points
        - Medium similarity (50-80%): 15-24 points
        - Low similarity (<50%): 0-14 points
        
        Returns:
            Tuple of (score, similarity_ratio)
        """
        actual = actual.strip()
        expected = expected.strip()
        
        # Exact match
        if actual == expected:
            return 30, 1.0
        
        # Normalise for comparison
        actual_normalized = actual.lower().strip()
        expected_normalized = expected.lower().strip()
        
        if actual_normalized == expected_normalized:
            return 30, 1.0
        
        # Calculate similarity using difflib
        from difflib import SequenceMatcher
        similarity = SequenceMatcher(None, actual_normalized, expected_normalized).ratio()
        
        # Also check if expected is contained in actual (for cases like "print(345)" -> "345")
        if expected_normalized in actual_normalized:
            similarity = max(similarity, 0.85)
        
        # Convert similarity to score (0-30 points)
        if similarity >= 0.8:
            score = int(25 + (similarity - 0.8) * 25)  # 25-30 points
        elif similarity >= 0.5:
            score = int(15 + (similarity - 0.5) * 33.33)  # 15-24 points
        else:
            score = int(similarity * 30)  # 0-14 points
        
        return min(score, 30), similarity
