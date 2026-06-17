from src.specificExpression import resolve_expression
from src.receive_input import typeExpression
from src.truthTable import truthTable_generator
from src.inference_rules import prove_expression

def menu():
    print("Bem-vindo ao Solucionador de Lógica Proposicional!")
    print("Escolha uma das opções abaixo:")
    print("1. Gerar tabela verdade")
    print("2. Resolver expressão lógica com valores específicos")
    print("3. Resolver demonstrações com regras de inferência")
    print("4. Interface TUI")
    print("5. Sair")

    return input("Digite o número da opção desejada: ")

choice = menu()

if choice == "1":
    expression, values = typeExpression(False)
    truthTable_generator(expression, values)

elif choice == "2":
    expression, values = typeExpression(True)
    resul = resolve_expression(expression, values)
    print(resul)

elif choice == "3":
    expression, values = typeExpression(False)
    prove_expression(expression)

elif choice == "4":
    from app_tui import main as tui_main
    tui_main()

elif choice == "5":
    print("Até mais!")
    exit()

