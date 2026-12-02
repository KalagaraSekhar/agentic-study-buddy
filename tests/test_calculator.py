
import pytest

from study_buddy.calculator import calculator


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("10 + 5", "15"),
        ("20 - 8", "12"),
        ("6 * 7", "42"),
        ("20 / 4", "5.0"),
        ("2 ** 3", "8"),
        ("10 % 3", "1"),
        ("(10 + 5) * 2", "30"),
        ("-5 + 10", "5"),
        ("+5 + 5", "10"),
        ("2 ** 3 ** 2", "512"),
    ],
)
def test_calculator_valid_expressions(expression, expected):
    assert calculator.invoke({"expression": expression}) == expected


def test_calculator_decimal_expression():
    output = calculator.invoke({"expression": "2.5 * 4"})
    assert output == "10.0"


def test_calculator_division_by_zero():
    output = calculator.invoke({"expression": "10 / 0"})
    assert "Calculation error" in output


def test_calculator_invalid_expression():
    output = calculator.invoke({"expression": "10 +"})
    assert "Calculation error" in output


def test_calculator_rejects_unsupported_function():
    output = calculator.invoke({"expression": "sqrt(25)"})
    assert "Calculation error" in output


def test_calculator_rejects_python_import():
    output = calculator.invoke({
        "expression": "__import__('os').system('echo test')"
    })
    assert "Calculation error" in output


def test_calculator_rejects_string_expression():
    output = calculator.invoke({"expression": "'hello' + 'world'"})
    assert "Calculation error" in output


def test_calculator_rejects_boolean_expression():
    output = calculator.invoke({"expression": "True"})
    assert "Calculation error" in output


def test_calculator_rejects_empty_expression():
    output = calculator.invoke({"expression": ""})
    assert "Calculation error" in output
