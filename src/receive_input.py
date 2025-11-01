from src.classes.BooleanData import BooleanData
import re
from src.auxiliary_functions import list_operators

def typeExpression(needValue):
    
    input_expression = input("Digite a expressao: "); 

    all_letters = set(re.findall("[a-zA-Z]", input_expression))
    operator_symbols = {op.symbol for op in list_operators}
    letters = sorted(list(all_letters - operator_symbols))

    booleanData_vector = []

      
    if needValue == True:
        
        booleanData_qnt = len(letters) 

        for i in range(0,booleanData_qnt):

            value = input(f"Digite o valor (V/F) de {letters[i]}: ")[0];
        
            if value.upper() == "V":
                value=True;
            elif value.upper() == "F":
                value=False;

            booleanData_vector.append(BooleanData(letters[i],value));    
    
    else:
        booleanData_vector = letters[:]

    return input_expression,booleanData_vector;

