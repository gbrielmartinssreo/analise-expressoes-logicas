import re
import io
import sys

from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.widgets import (
    Header, Footer, Button, Input, Static, DataTable, Label,
)
from textual.containers import Container, Vertical, Horizontal, Grid

from src.specificExpression import resolve_expression
from src.receive_input import validate_expression
from src.auxiliary_functions import list_operators
from src.classes.BooleanData import BooleanData


OPERATOR_SYMBOLS = {op.symbol for op in list_operators} - {"(", ")"}

DISPLAY_MAP = {
    "\u00ac": "~",
    "\u2227": "^",
    "\u2228": "v",
    "\u2192": ">",
    "\u2194": "-",
}

INTERNAL_MAP = {v: k for k, v in DISPLAY_MAP.items()}


def to_internal(expr):
    result = expr
    for d, i in DISPLAY_MAP.items():
        result = result.replace(d, i)
    result = result.replace("->", ">")
    result = result.replace("<->", "-")
    result = result.replace("&", "^")
    result = result.replace("|", "v")
    result = result.replace("!", "~")
    return result


def to_display(expr):
    for i, d in INTERNAL_MAP.items():
        expr = expr.replace(i, d)
    return expr


def extract_variables(expression):
    internal = to_internal(expression)
    all_letters = set(re.findall("[a-zA-Z]", internal))
    return sorted(all_letters - OPERATOR_SYMBOLS)


BUTTONS = {
    "lparen": "(",     "rparen": ")",
    "backspace": "\u2190", "clear": "CE",
    "not": "\u00ac",       "impl": "\u2192",
    "bicond": "\u2194",   "eval": "=",
    "and": "\u2227",       "or": "\u2228",
    "A": "A", "B": "B", "C": "C", "D": "D",
    "E": "E", "F": "F", "G": "G", "H": "H",
    "I": "I", "J": "J",
}

BUTTON_LAYOUT = [
    ["lparen", "rparen", "backspace", "clear"],
    ["not", "impl", "bicond", "eval"],
    ["and", "or", "A", "B"],
    ["C", "D", "E", "F"],
    ["G", "H", "I", "J"],
]


class CalculatorScreen(Screen):
    CSS = """
    #btn-grid {
        grid-size: 4;
        grid-gutter: 1;
        margin: 1 0;
    }
    #btn-grid Button {
        min-width: 5;
        height: 3;
    }
    .tab-row {
        align: center top;
        margin-bottom: 1;
    }
    .tab-row Button {
        min-width: 14;
        margin: 0 1;
    }
    #expr-input {
        margin: 1 0;
    }
    #result-area {
        height: auto;
        max-height: 45%;
        overflow-y: auto;
        margin: 1 0;
        border: solid $surface;
        padding: 0 1;
    }
    .var-row {
        height: auto;
        margin: 0;
    }
    .var-label {
        width: 4;
        padding-top: 1;
        text-style: bold;
    }
    .var-input {
        width: 8;
    }
    .legend {
        text-style: italic;
        color: $text-muted;
        text-align: center;
        margin-top: 1;
    }
    #btn-eval {
        background: $success;
        color: $text;
    }
    #btn-clear {
        background: $error 50%;
    }
    #btn-backspace {
        background: $warning 50%;
    }
    DataTable {
        height: auto;
        max-height: 100%;
    }
    """

    def __init__(self):
        super().__init__()
        self._mode = "table"
        self._awaiting_calc = False
        self._eval_vars = []
        self._eval_internal = ""

    def compose(self):
        yield Header(show_clock=True)
        yield Container(
            Horizontal(
                Button("Tabela", id="tab-table", variant="primary"),
                Button("Express\u00e3o", id="tab-evaluate"),
                Button("Prova", id="tab-prove"),
                classes="tab-row",
            ),
            Input(placeholder="Digite a expressao...", id="expr-input"),
            Vertical(id="result-area"),
            Grid(*self._build_buttons(), id="btn-grid"),
            Static(
                "\u00ac nao  \u2227 e  \u2228 ou  \u2192 se...entao  \u2194 se e somente se",
                classes="legend",
            ),
        )
        yield Footer()

    def _build_buttons(self):
        widgets = []
        for row in BUTTON_LAYOUT:
            for key in row:
                label = BUTTONS[key]
                widget = Button(label, id=f"btn-{key}")
                widgets.append(widget)
        return widgets

    def on_mount(self):
        self.query_one("#expr-input", Input).focus()

    def _append_to_expr(self, text):
        inp = self.query_one("#expr-input", Input)
        inp.value += text
        inp.cursor_position = len(inp.value)
        inp.focus()

    def on_button_pressed(self, event: Button.Pressed):
        btn = event.button
        bid = btn.id

        if bid in ("tab-table", "tab-evaluate", "tab-prove"):
            self._switch_mode(bid.replace("tab-", ""))
            return

        if bid == "btn-calc":
            self._do_calc()
            return

        if self._awaiting_calc:
            self._clear_result()
            self._awaiting_calc = False

        if bid == "btn-clear":
            self.query_one("#expr-input", Input).value = ""
            self.query_one("#expr-input", Input).focus()
        elif bid == "btn-backspace":
            inp = self.query_one("#expr-input", Input)
            if inp.value:
                inp.value = inp.value[:-1]
            inp.focus()
        elif bid == "btn-eval":
            self._evaluate()
        elif bid in (
            "btn-lparen", "btn-rparen",
            "btn-not", "btn-impl", "btn-bicond",
            "btn-and", "btn-or",
        ):
            self._append_to_expr(BUTTONS[bid.removeprefix("btn-")])
        elif bid.startswith("btn-"):
            ch = BUTTONS.get(bid.removeprefix("btn-"))
            if ch and ch.isalpha():
                self._append_to_expr(ch)

    def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "expr-input":
            self._evaluate()

    def _switch_mode(self, mode):
        self._mode = mode
        self._clear_result()
        self._awaiting_calc = False
        for m in ("table", "evaluate", "prove"):
            b = self.query_one(f"#tab-{m}", Button)
            b.variant = "primary" if m == mode else "default"
        self.query_one("#expr-input", Input).focus()

    def _clear_result(self):
        area = self.query_one("#result-area", Vertical)
        area.remove_children()

    def _show_result(self, text):
        area = self.query_one("#result-area", Vertical)
        area.remove_children()
        area.mount(Static(text))

    def _evaluate(self):
        inp = self.query_one("#expr-input", Input)
        raw = inp.value.strip()
        if not raw:
            return
        internal = to_internal(raw)
        try:
            validate_expression(internal)
        except ValueError as e:
            self._show_result(f"Erro: {e}")
            return
        if self._mode == "table":
            self._gen_table(internal, raw)
        elif self._mode == "evaluate":
            self._prep_eval(internal, raw)
        elif self._mode == "prove":
            self._do_prove(internal)

    def _gen_table(self, internal, raw_display):
        vars_ = extract_variables(internal)
        n_vars = len(vars_)
        n_rows = 2**n_vars
        area = self.query_one("#result-area", Vertical)
        area.remove_children()
        if n_vars == 0:
            try:
                r = resolve_expression(internal, [])
                area.mount(Static(f"Resultado: {r}"))
            except Exception as e:
                area.mount(Static(f"Erro: {e}"))
            return
        table = DataTable()
        cols = [to_display(v) for v in vars_] + [to_display(raw_display)]
        table.add_columns(*cols)
        for i in range(n_rows):
            bits = bin(i)[2:].zfill(n_vars)
            values = [b == "1" for b in bits]
            bdata = [BooleanData(v, x) for v, x in zip(vars_, values)]
            try:
                result = resolve_expression(internal, bdata)
                row = [str(x) for x in values] + [str(result)]
            except Exception as e:
                row = [str(x) for x in values] + [f"Erro: {e}"]
            table.add_row(*row)
        area.mount(table)

    def _prep_eval(self, internal, raw_display):
        vars_ = extract_variables(internal)
        area = self.query_one("#result-area", Vertical)
        area.remove_children()
        if not vars_:
            try:
                r = resolve_expression(internal, [])
                area.mount(Static(f"Resultado: {r}"))
            except Exception as e:
                area.mount(Static(f"Erro: {e}"))
            return
        area.mount(Static("Variaveis:"))
        for v in vars_:
            area.mount(
                Horizontal(
                    Label(f"{v}: ", classes="var-label"),
                    Input(placeholder="V/F", id=f"var-{v}", classes="var-input"),
                    classes="var-row",
                )
            )
        area.mount(Button("Calcular", id="btn-calc", variant="primary"))
        self._awaiting_calc = True
        self._eval_vars = vars_
        self._eval_internal = internal

    def _do_calc(self):
        bdata = []
        for v in self._eval_vars:
            inp = self.query_one(f"#var-{v}", Input)
            raw = inp.value.strip()
            if not raw:
                return
            c = raw[0].upper()
            if c == "V":
                bdata.append(BooleanData(v, True))
            elif c == "F":
                bdata.append(BooleanData(v, False))
            else:
                return
        try:
            r = resolve_expression(self._eval_internal, bdata)
            area = self.query_one("#result-area", Vertical)
            area.mount(Static(f"Resultado: {r}"))
        except Exception as e:
            self._show_result(f"Erro: {type(e).__name__}: {e}")

    def _do_prove(self, internal):
        captured = io.StringIO()
        old = sys.stdout
        sys.stdout = captured
        try:
            from src.inference_rules import prove_expression
            prove_expression(internal)
        except Exception as e:
            captured.write(f"Erro: {type(e).__name__}: {e}")
        finally:
            sys.stdout = old
        area = self.query_one("#result-area", Vertical)
        area.remove_children()
        area.mount(Static(captured.getvalue()))


class LogicApp(App):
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
    """

    def on_mount(self):
        self.push_screen(CalculatorScreen())


def main():
    app = LogicApp()
    app.run()


if __name__ == "__main__":
    main()
