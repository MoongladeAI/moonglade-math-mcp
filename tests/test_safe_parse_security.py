import pytest

from mcp_math_engine.modules.basic_math import BasicMathModule
from mcp_math_engine.modules.scientific_math import ScientificMathModule


@pytest.mark.parametrize(
    "expr",
    [
        "Symbol.__new__.__globals__['__builtins__']['__import__']('os').system('id')",
        "Integer(1).__class__.__mro__[1].__subclasses__()",
        "__import__('os').system('id')",
        "open('/etc/passwd').read()",
        "(lambda: 1)()",
        "[x for x in range(3)]",
        "f'{1+1}'",
        "'os'",
        "x_1 + 1",
    ],
)
def test_basic_arithmetic_blocks_rce_and_unsafe_syntax(expr: str) -> None:
    with pytest.raises(ValueError):
        BasicMathModule.evaluate_arithmetic(expr)


@pytest.mark.parametrize(
    "expr",
    [
        "Symbol.__new__.__globals__['__builtins__']['__import__']('os').system('id')",
        "Integer(1).__class__.__mro__[1].__subclasses__()",
        "sin(x).__class__",
        "x[0]",
    ],
)
def test_scientific_symbolic_blocks_rce_and_unsafe_syntax(expr: str) -> None:
    with pytest.raises(ValueError):
        ScientificMathModule.symbolic_derivative(expr, variable="x")


def test_valid_arithmetic_and_symbolic_still_work() -> None:
    res = BasicMathModule.evaluate_arithmetic("3/7 + 5/9")
    assert res.exact_result == "62/63"
    pow_res = BasicMathModule.evaluate_arithmetic("100 * (1.05)^2")
    assert pow_res.exact_result == "441/4"
    deriv = ScientificMathModule.symbolic_derivative("sin(x)^2 + cos(x)^2", variable="x")
    assert deriv.exact_result is not None
