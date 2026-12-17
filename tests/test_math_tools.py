import pytest
from backend import math_tools as mt


def test_safe_eval_basic():
    assert mt.safe_eval("2^3 + sqrt(16)*3") == 20


def test_safe_eval_blocks_dangerous_code():
    with pytest.raises(Exception):
        mt.safe_eval('__import__("os")')


def test_binomial_known_value():
    assert "0.117188" in mt.binomial(10, 3, 0.5)


def test_poisson_known_value():
    assert "0.180447" in mt.poisson(2, 3)


def test_normal_one_sigma():
    assert "0.841345" in mt.normal(50, 10, 60)


def test_mean_and_variance():
    result = mt.discrete_mean_variance([0, 1, 2], [0.2, 0.5, 0.3])
    assert "Var(X) = E[X^2] - E[X]^2 = 0.490000" in result


def test_rejects_bad_probabilities():
    assert "add up to 1" in mt.discrete_mean_variance([0, 1], [0.3, 0.3])