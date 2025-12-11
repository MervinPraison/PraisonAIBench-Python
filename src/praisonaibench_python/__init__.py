"""
PraisonAI Bench Python Evaluator Plugin

A comprehensive Python code evaluation plugin for PraisonAI Bench.
Provides syntax checking, code execution, output comparison, and quality assessment.

Author: PraisonAI Community
License: MIT
"""

from .evaluator import PythonEvaluator
from .version import __version__

__all__ = ['PythonEvaluator', '__version__']
