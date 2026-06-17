from src.classes.Operator import Operator
from src.auxiliary_functions import buscaOperator


def resolve_expression(input_expression, booleanData_vector):
    holding_stack = []
    output = []
    solve_stack = []

    for token in input_expression:
        operator = buscaOperator(token)

        if not operator:
            found = False
            for item in booleanData_vector:
                if token == item.letter:
                    output.append(item.value)
                    found = True
                    break
            if not found:
                raise ValueError(f"Variável '{token}' não definida")

        elif operator.symbol == "(":
            holding_stack.append(operator)

        elif operator.symbol == ")":
            while holding_stack[-1].symbol != "(":
                output.append(holding_stack.pop())
            holding_stack.pop()

        elif len(holding_stack) == 0:
            holding_stack.append(operator)

        else:
            while (len(holding_stack) > 0
                    and holding_stack[-1].precedence >= operator.precedence
                    and holding_stack[-1].symbol != "("):
                output.append(holding_stack.pop())

            holding_stack.append(operator)

    while len(holding_stack) > 0:
        output.append(holding_stack.pop())

    for item in output:
        if isinstance(item, bool):
            solve_stack.append(item)

        elif isinstance(item, Operator):
            parameters = solve_stack[-item.parameters:]
            uni_resul = item.function(*parameters)

            for _ in range(item.parameters):
                solve_stack.pop()

            solve_stack.append(uni_resul)

        else:
            raise ValueError(f"Token inválido na saída pós-fixa: {item!r}")

    if not solve_stack:
        raise ValueError("Expressão vazia ou sem operandos válidos")

    return solve_stack[0]

