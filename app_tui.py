import io
import sys
import re
from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.widgets import Header, Footer, Button, Input, Static, DataTable, Label
from textual.containers import Container, Vertical, Horizontal
from textual.reactive import reactive

from src.specificExpression import resolve_expression
from src.receive_input import validate_expression
from src.auxiliary_functions import list_operators
from src.classes.BooleanData import BooleanData


OPERATOR_SYMBOLS = {op.symbol for op in list_operators} - {"(", ")"}


def extract_variables(expression):
    all_letters = set(re.findall("[a-zA-Z]", expression))
    return sorted(all_letters - OPERATOR_SYMBOLS)


class TruthTableScreen(Screen):
    def compose(self):
        yield Header(show_clock=True)
        yield Container(
            Label("Digite a expressao logica:", classes="label"),
            Input(placeholder="Ex: A^B", id="expr-input"),
            Button("Gerar Tabela", variant="primary", id="generate-btn"),
            DataTable(id="table"),
            Button("Voltar", id="back-btn"),
        )
        yield Footer()

    def on_mount(self):
        table = self.query_one("#table", DataTable)
        table.cursor_type = "none"

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "back-btn":
            self.app.pop_screen()
        elif event.button.id == "generate-btn":
            self.generate_table()

    def generate_table(self):
        expr_input = self.query_one("#expr-input", Input)
        expression = expr_input.value.strip()
        if not expression:
            return

        try:
            validate_expression(expression)
        except ValueError as e:
            self.query_one("#table", DataTable).clear()
            return

        variables = extract_variables(expression)
        num_vars = len(variables)
        num_rows = 2 ** num_vars
        table = self.query_one("#table", DataTable)
        table.clear()

        columns = variables + [expression]
        table.add_columns(*columns)

        for i in range(num_rows):
            row_binary = bin(i)[2:].zfill(num_vars)
            values = [bit == "1" for bit in row_binary]
            boolean_data = [BooleanData(var, val) for var, val in zip(variables, values)]

            try:
                result = resolve_expression(expression, boolean_data)
                row = [str(val) for val in values] + [str(result)]
            except (IndexError, ValueError, TypeError) as e:
                row = [str(val) for val in values] + [f"Erro: {e}"]

            table.add_row(*row)


class EvaluateScreen(Screen):
    def compose(self):
        yield Header(show_clock=True)
        yield Container(
            Label("Digite a expressao logica:", classes="label"),
            Input(placeholder="Ex: A>B", id="expr-input"),
            Button("Confirmar Expressao", id="confirm-btn"),
            Vertical(id="vars-container"),
            Horizontal(
                Button("Calcular", variant="primary", id="calc-btn"),
                id="calc-row",
            ),
            Static(id="result-display"),
            Button("Voltar", id="back-btn"),
        )
        yield Footer()

    def on_mount(self):
        self.query_one("#calc-row").display = False
        self.query_one("#result-display").display = False

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "back-btn":
            self.app.pop_screen()
        elif event.button.id == "confirm-btn":
            self.confirm_expression()
        elif event.button.id == "calc-btn":
            self.calculate()

    def confirm_expression(self):
        expr_input = self.query_one("#expr-input", Input)
        expression = expr_input.value.strip()
        if not expression:
            return

        try:
            validate_expression(expression)
        except ValueError as e:
            return

        variables = extract_variables(expression)
        container = self.query_one("#vars-container", Vertical)
        container.remove_children()

        for var in variables:
            container.mount(
                Horizontal(
                    Label(f"{var}: ", classes="var-label"),
                    Input(placeholder="V ou F", id=f"var-{var}"),
                )
            )

        self.query_one("#calc-row").display = True
        self.query_one("#result-display").display = False

    def calculate(self):
        expr_input = self.query_one("#expr-input", Input)
        expression = expr_input.value.strip()

        variables = extract_variables(expression)
        boolean_data = []

        for var in variables:
            input_widget = self.query_one(f"#var-{var}", Input)
            raw = input_widget.value.strip()
            if not raw:
                return
            val = raw[0].upper()
            if val == "V":
                boolean_data.append(BooleanData(var, True))
            elif val == "F":
                boolean_data.append(BooleanData(var, False))
            else:
                return

        try:
            result = resolve_expression(expression, boolean_data)
            result_display = self.query_one("#result-display", Static)
            result_display.update(f"Resultado: {result}")
            result_display.display = True
        except (IndexError, ValueError, TypeError) as e:
            result_display = self.query_one("#result-display", Static)
            result_display.update(f"Erro: {e}")
            result_display.display = True


class InferenceScreen(Screen):
    def compose(self):
        yield Header(show_clock=True)
        yield Container(
            Label("Digite a expressao para prova:", classes="label"),
            Input(placeholder="Ex: (A>B)^A>B", id="expr-input"),
            Button("Provar", variant="primary", id="prove-btn"),
            Static(id="proof-display"),
            Button("Voltar", id="back-btn"),
        )
        yield Footer()

    def on_mount(self):
        self.query_one("#proof-display").display = False

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "back-btn":
            self.app.pop_screen()
        elif event.button.id == "prove-btn":
            self.prove()

    def prove(self):
        expr_input = self.query_one("#expr-input", Input)
        expression = expr_input.value.strip()
        if not expression:
            return

        try:
            validate_expression(expression)
        except ValueError as e:
            return

        captured = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = captured
        try:
            from src.inference_rules import prove_expression
            prove_expression(expression)
        except Exception as e:
            captured.write(f"Erro: {type(e).__name__}: {e}")
        finally:
            sys.stdout = old_stdout

        result_display = self.query_one("#proof-display", Static)
        result_display.update(captured.getvalue())
        result_display.display = True


class MainScreen(Screen):
    def compose(self):
        yield Header(show_clock=True)
        yield Container(
            Label("Bem-vindo ao Solucionador de Logica Proposicional!", id="welcome"),
            Label("Escolha uma opcao:", id="prompt"),
            Button("1. Gerar Tabela Verdade", id="tt-btn", variant="primary"),
            Button("2. Resolver Expressao", id="eval-btn"),
            Button("3. Provar por Inferencia", id="inf-btn"),
            Button("4. Sair", id="exit-btn"),
        )
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "tt-btn":
            self.app.push_screen(TruthTableScreen())
        elif event.button.id == "eval-btn":
            self.app.push_screen(EvaluateScreen())
        elif event.button.id == "inf-btn":
            self.app.push_screen(InferenceScreen())
        elif event.button.id == "exit-btn":
            self.app.exit()


class LogicApp(App):
    SCREENS = {
        "main": MainScreen,
        "truth_table": TruthTableScreen,
        "evaluate": EvaluateScreen,
        "inference": InferenceScreen,
    }
    CSS = """
    Screen {
        align: center top;
    }

    Container {
        width: 80%;
        max-width: 100;
        margin: 1;
    }

    .label {
        margin-top: 1;
        margin-bottom: 0;
        text-style: bold;
    }

    Input {
        margin-bottom: 1;
    }

    Button {
        margin: 0 1;
    }

    DataTable {
        height: auto;
        max-height: 80%;
        margin-top: 1;
        margin-bottom: 1;
    }

    #vars-container {
        margin-top: 1;
        margin-bottom: 1;
    }

    .var-label {
        width: 4;
        text-style: bold;
        padding-top: 1;
    }

    #calc-row {
        align: center top;
        margin-bottom: 1;
    }

    #result-display {
        margin-top: 1;
        margin-bottom: 1;
        text-style: bold;
        padding: 1;
        border: solid $primary;
    }

    #proof-display {
        margin-top: 1;
        margin-bottom: 1;
        padding: 1;
        border: solid $primary;
        overflow-y: auto;
        max-height: 60%;
    }

    #welcome {
        text-style: bold;
        content-align: center top;
        margin-top: 2;
        margin-bottom: 1;
    }

    #prompt {
        margin-bottom: 1;
    }

    #table {
        max-height: 60%;
    }
    """

    def on_mount(self):
        self.push_screen("main")


def main():
    app = LogicApp()
    app.run()


if __name__ == "__main__":
    main()
