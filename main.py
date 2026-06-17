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
    print("4. Sair")
    
    return input("Digite o número da opção desejada: ")

def main():
    while True:
        choice = menu()

        if choice == "1":
            try:
                expression, values = typeExpression(False)
                truthTable_generator(expression, values)
            except (ValueError, IndexError) as e:
                print(f"Erro: {e}")
            continue

        elif choice == "2":
            try:
                expression, values = typeExpression(True)
                resul = resolve_expression(expression, values)
                print(resul)
            except (ValueError, IndexError) as e:
                print(f"Erro: {e}")
            continue

        elif choice == "3":
            try:
                expression, values = typeExpression(False)
                prove_expression(expression)
            except (ValueError, IndexError) as e:
                print(f"Erro: {e}")
            continue

        elif choice == "4":
            print("Até mais!")
            break

        else:
            print(f"Opção inválida: '{choice}'. Digite 1, 2, 3 ou 4.")

if __name__ == "__main__":
    main()
