from src.classes.Operator import Operator
from src.auxiliary_functions import buscaOperator
from src.classes.Formula import Formula

def get_postfix_expression(input_expression):
    holding_stack = []
    output = []

    for token in input_expression:
        operator = buscaOperator(token)

        if not operator:
            output.append(token)
        
        elif (operator.symbol == "("):
            holding_stack.append(operator)
        
        elif (operator.symbol == ")"):
            while holding_stack and holding_stack[-1].symbol != "(":
                output.append(holding_stack.pop())
            if not holding_stack:
                raise ValueError("Parêntese de fechamento sem abertura correspondente")
            holding_stack.pop()
        
        else:
            while (len(holding_stack) > 0 and 
                   holding_stack[-1].precedence >= operator.precedence and
                   holding_stack[-1].symbol != "("):
                output.append(holding_stack.pop())
            holding_stack.append(operator)

    while len(holding_stack) > 0:
        output.append(holding_stack.pop())

    return output

def postfix_to_tree(postfix_expression):
    stack = []
    for token in postfix_expression:
        if isinstance(token, Operator):
            children = []
            for _ in range(token.parameters):
                if not stack:
                    raise ValueError("Expressão mal formada: operandos insuficientes")
                children.insert(0, stack.pop())
            node = Formula(token, children)
            stack.append(node)
        else:
            stack.append(Formula(token))
    if not stack:
        raise ValueError("Expressão vazia")
    return stack[0]

def prove_expression(expression):
    postfix_expression = get_postfix_expression(expression)
    expression_tree = postfix_to_tree(postfix_expression)

    if expression_tree.value.symbol == '>':
        conclusion = expression_tree.children[1]
        premises_node = expression_tree.children[0]

        if isinstance(premises_node.value, Operator) and premises_node.value.symbol == '^':
            premises = premises_node.children
        else:
            premises = [premises_node]

        known_formulas = premises[:]
        proof = premises[:]

        while True:
            new_formulas = modus_ponens(known_formulas)
            new_formulas.extend(modus_tollens(known_formulas))

            if not new_formulas:
                print("Could not prove the expression.")
                break

            known_formulas.extend(new_formulas)
            proof.extend(new_formulas)

            if conclusion in known_formulas:
                print("Successfully proved the expression:")
                for i, formula in enumerate(proof):
                    print(f"{i+1}. {formula}")
                break
    else:
        print("Invalid expression format for proof.")

def modus_ponens(known_formulas):
    new_formulas = []
    for f1 in known_formulas:
        for f2 in known_formulas:
            if isinstance(f1.value, Operator) and f1.value.symbol == '>':
                p = f1.children[0]
                q = f1.children[1]
                if p == f2:
                    if q not in known_formulas and q not in new_formulas:
                        new_formulas.append(q)
    return new_formulas

def modus_tollens(known_formulas):
    new_formulas = []
    for f1 in known_formulas:
        for f2 in known_formulas:
            if isinstance(f1.value, Operator) and f1.value.symbol == '>':
                p = f1.children[0]
                q = f1.children[1]
                if isinstance(f2.value, Operator) and f2.value.symbol == '~':
                    neg_q = f2.children[0]
                    if q == neg_q:
                        neg_p = Formula(buscaOperator('~'), [p])
                        if neg_p not in known_formulas and neg_p not in new_formulas:
                            new_formulas.append(neg_p)
    return new_formulas


