"""
Unit tests for the application of dependency rules.
"""
import pytest
from fnmatch import fnmatch
from sentinel.architecture.dependency_rules import RULES

def test_forbidden_dependency_rule_matching():
    rule = next(r for r in RULES if r.name == "AgentsCannotImportRuntime")
    
    # Match
    assert fnmatch("sentinel.agents.planner", rule.source_pattern)
    assert fnmatch("sentinel.tools.executor", rule.target_pattern)
    
    # No Match
    assert not fnmatch("sentinel.models.plan", rule.source_pattern)
    assert not fnmatch("sentinel.llm.provider", rule.target_pattern)
    
    assert rule.is_allowed is False

def test_forbidden_import_rule_matching():
    rule = next(r for r in RULES if r.name == "ForbidOSImportOutsideExecutor")
    
    # Match
    assert fnmatch("sentinel.agents.planner", rule.module_pattern)
    assert "os" == rule.forbidden_import
    
    # This rule is broad and would need an exclusion mechanism in a real validator
    # to be more useful, but the rule itself is defined correctly.
    assert rule.severity == "ERROR"
