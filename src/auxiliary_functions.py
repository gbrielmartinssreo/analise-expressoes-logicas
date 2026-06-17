from src.classes.Operator import Operator


def buscaOperator(token):
    for operator in list_operators:
        if operator.symbol == token:
            return operator
    return None


def func_and(*values):
    return values[0] and values[1]


def func_or(*values):
    return values[0] or values[1]


def func_neg(*values):
    return not values[0]


def func_cond(*values):
    return not (values[0] and not values[1])


def func_bicond(*values):
    return values[0] == values[1]

list_operators = [
        Operator("(",None,0,0),
        Operator(")",None,0,0),
        
        Operator("~",func_neg,5,1),
        Operator("^",func_and,4,2),
        Operator("v",func_or,3,2),
        Operator(">",func_cond,2,2),
        Operator("-",func_bicond,1,2), 
]
