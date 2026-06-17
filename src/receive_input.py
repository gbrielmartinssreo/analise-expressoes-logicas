from src.classes.BooleanData import BooleanData
import re
from src.auxiliary_functions import list_operators


def validate_expression(expression):
    operator_symbols = {op.symbol for op in list_operators} - {"(", ")"}
    valid_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ()")
    valid_chars.update(operator_symbols)

    for char in expression:
        if char not in valid_chars:
            raise ValueError(f"Caractere inválido na expressão: '{char}'")

    depth = 0
    for char in expression:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if depth < 0:
            raise ValueError("Parêntese de fechamento sem abertura correspondente")

    if depth != 0:
        raise ValueError("Parêntese de abertura sem fechamento correspondente")


def read_boolean_value(prompt):
    while True:
        raw = input(prompt).strip()
        if not raw:
            continue
        value = raw[0].upper()
        if value == "V":
            return True
        elif value == "F":
            return False


def typeExpression(needValue):
    input_expression = input("Digite a expressao: ")
    validate_expression(input_expression)

    all_letters = set(re.findall("[a-zA-Z]", input_expression))
    operator_symbols = {op.symbol for op in list_operators}
    letters = sorted(list(all_letters - operator_symbols))

    booleanData_vector = []

    if needValue:
        for letter in letters:
            value = read_boolean_value(f"Digite o valor (V/F) de {letter}: ")
            booleanData_vector.append(BooleanData(letter, value))
    else:
        booleanData_vector = letters[:]

    return input_expression, booleanData_vector

