from __future__ import annotations

import argparse
import ast
import math
from typing import Callable


def add(left: float, right: float) -> float:
    return left + right


def subtract(left: float, right: float) -> float:
    return left - right


def multiply(left: float, right: float) -> float:
    return left * right


def divide(left: float, right: float) -> float:
    if right == 0:
        raise ZeroDivisionError("No se puede dividir entre cero")
    return left / right


OPERATIONS: dict[str, Callable[[float, float], float]] = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
}

SAFE_CONSTANTS: dict[str, float] = {
    "e": math.e,
    "pi": math.pi,
}

SAFE_FUNCTIONS: dict[str, Callable[..., float]] = {
    "abs": abs,
    "cos": math.cos,
    "exp": math.exp,
    "log": math.log,
    "sin": math.sin,
    "sqrt": math.sqrt,
    "tan": math.tan,
}

MENU_OPTIONS = {
    "1": ("Suma", "+"),
    "2": ("Resta", "-"),
    "3": ("Multiplicación", "*"),
    "4": ("División", "/"),
    "5": ("Integral definida", "int"),
    "6": ("Salir", None),
}


def parse_number(value: str) -> float:
    try:
        return float(value)
    except ValueError as error:
        raise ValueError(f"Valor no numérico: {value}") from error


def calculate(left: float, operator: str, right: float) -> float:
    if operator not in OPERATIONS:
        raise ValueError(f"Operación no válida: {operator}")
    return OPERATIONS[operator](left, right)


def evaluate_expression(expression: str, x_value: float) -> float:
    try:
        node = ast.parse(expression, mode="eval")
    except SyntaxError as error:
        raise ValueError(f"Expresión no válida: {expression}") from error

    def evaluate(current_node: ast.AST) -> float:
        if isinstance(current_node, ast.Expression):
            return evaluate(current_node.body)

        if isinstance(current_node, ast.Constant) and isinstance(current_node.value, (int, float)):
            return float(current_node.value)

        if isinstance(current_node, ast.Name):
            if current_node.id == "x":
                return float(x_value)
            if current_node.id in SAFE_CONSTANTS:
                return SAFE_CONSTANTS[current_node.id]
            raise ValueError(f"Variable o constante no válida: {current_node.id}")

        if isinstance(current_node, ast.BinOp):
            left_value = evaluate(current_node.left)
            right_value = evaluate(current_node.right)
            if isinstance(current_node.op, ast.Add):
                return left_value + right_value
            if isinstance(current_node.op, ast.Sub):
                return left_value - right_value
            if isinstance(current_node.op, ast.Mult):
                return left_value * right_value
            if isinstance(current_node.op, ast.Div):
                return left_value / right_value
            if isinstance(current_node.op, ast.Pow):
                return left_value ** right_value
            raise ValueError("Operador no permitido en la expresión")

        if isinstance(current_node, ast.UnaryOp):
            operand_value = evaluate(current_node.operand)
            if isinstance(current_node.op, ast.UAdd):
                return operand_value
            if isinstance(current_node.op, ast.USub):
                return -operand_value
            raise ValueError("Operador unario no permitido en la expresión")

        if isinstance(current_node, ast.Call) and isinstance(current_node.func, ast.Name):
            function_name = current_node.func.id
            function = SAFE_FUNCTIONS.get(function_name)
            if function is None:
                raise ValueError(f"Función no permitida: {function_name}")
            if current_node.keywords:
                raise ValueError("No se permiten argumentos con nombre en la expresión")
            arguments = [evaluate(argument) for argument in current_node.args]
            return float(function(*arguments))

        raise ValueError("Expresión no permitida")

    return evaluate(node)


def integrate(expression: str, lower: float, upper: float, steps: int = 10000) -> float:
    if steps <= 0:
        raise ValueError("Los pasos deben ser mayores que cero")

    width = (upper - lower) / steps
    total = 0.0

    for index in range(steps + 1):
        x_value = lower + (width * index)
        weight = 0.5 if index == 0 or index == steps else 1.0
        total += weight * evaluate_expression(expression, x_value)

    return total * width


def read_value(prompt: str) -> float:
    return parse_number(input(prompt).strip())


def format_number(value: float) -> str:
    return str(int(value)) if value.is_integer() else str(value)


def show_menu() -> None:
    print("\n=== Calculadora ===")
    for key, (label, _) in MENU_OPTIONS.items():
        print(f"{key}) {label}")


def interactive_mode() -> int:
    while True:
        show_menu()
        option = input("Elige una opción: ").strip()
        if option == "6":
            print("Hasta luego")
            return 0

        selected = MENU_OPTIONS.get(option)
        if selected is None:
            print("Error: opción no válida")
            continue

        _, operator = selected

        try:
            if operator == "int":
                expression = input("Expresión en x (ej. x**2): ").strip()
                lower = read_value("Límite inferior: ")
                upper = read_value("Límite superior: ")
                result = integrate(expression, lower, upper)
            else:
                left = read_value("Primer número: ")
                right = read_value("Segundo número: ")
                result = calculate(left, operator, right)
        except (ValueError, ZeroDivisionError) as error:
            print(f"Error: {error}")
            continue

        print(f"Resultado: {format_number(result)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculadora aritmética de consola")
    parser.add_argument("left", nargs="?", help="Primer número")
    parser.add_argument("operator", nargs="?", help="Operación: +, -, * o /")
    parser.add_argument("right", nargs="?", help="Segundo número")
    args = parser.parse_args()

    if args.left is None and args.operator is None and args.right is None:
        return interactive_mode()

    if args.left is None or args.operator is None or args.right is None:
        print("Error: usa los tres argumentos o sin argumentos para modo interactivo")
        return 1

    try:
        left = parse_number(args.left)
        operator = args.operator
        right = parse_number(args.right)
        result = calculate(left, operator, right)
    except (ValueError, ZeroDivisionError) as error:
        print(f"Error: {error}")
        return 1

    print(format_number(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
