import re
import io
import sys

from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.widgets import Header, Footer, Button, Input, Static, DataTable, Label
from textual.containers import Container, Vertical, Horizontal

from src.specificExpression import resolve_expression
from src.receive_input import validate_expression
from src.auxiliary_functions import list_operators
from src.classes.BooleanData import BooleanData


OP_SIMB = {op.symbol for op in list_operators} - {"(", ")"}

MAPA_EXIB = {"~": "\u00ac", "^": "\u2227", "v": "\u2228", ">": "\u2192", "-": "\u2194"}
MAPA_INT = {"\u00ac": "~", "\u2227": "^", "\u2228": "v", "\u2192": ">", "\u2194": "-",
            "&": "^", "|": "v", "!": "~"}


def para_interno(expr):
    for d, i in MAPA_INT.items():
        expr = expr.replace(d, i)
    return expr.replace("->", ">").replace("<->", "-")


def para_exib(expr):
    for i, d in MAPA_EXIB.items():
        expr = expr.replace(i, d)
    return expr


def extrair_vars(expr):
    return sorted(set(re.findall("[a-zA-Z]", para_interno(expr))) - OP_SIMB)


ROTULOS = [
    ["A", "B", "C", "D"],
    ["E", "F", "G", "H"],
    ["(", ")", "\u2190", "CE"],
    ["\u00ac", "\u2227", "\u2228", "="],
    ["\u2192", "\u2194", "V", "F"],
]

LEGENDA = "\u00ac=nao  \u2227=e  \u2228=ou  \u2192=se...entao  \u2194=sse  V=verdadeiro  F=falso"

IDS_BOTOES = {
    "\u2190": "backspace",
    "CE": "clear",
    "=": "calc",
    "(": "parens",
    ")": "parens2",
    "\u00ac": "not",
    "\u2227": "and",
    "\u2228": "or",
    "\u2192": "impl",
    "\u2194": "bicond",
    "V": "true",
    "F": "false",
}

CLASSES_BOTOES = {
    "=": "verde",
    "CE": "vermelho",
    "\u2190": "laranja",
}


def id_do_botao(rotulo):
    return f"b_{IDS_BOTOES.get(rotulo, rotulo)}"


def classe_do_botao(rotulo):
    return CLASSES_BOTOES.get(rotulo, "")


class CalcScreen(Screen):
    CSS = """
    #painel {
        width: 90%;
        max-width: 72;
        margin: 0 1;
    }

    #display {
        background: $surface;
        color: $text;
        border: solid $primary;
        width: 100%;
        height: 5;
        padding: 1 2;
        margin: 0 0 1 0;
        text-style: bold;
    }

    .linha {
        height: auto;
        width: 100%;
        margin: 0 0 1 0;
    }

    .linha Button {
        width: 1fr;
        height: 3;
        min-width: 4;
        margin: 0 1;
    }

    #b_calc {
        background: $success;
        color: $text;
    }

    #b_clear {
        background: $error 50%;
    }

    #b_backspace {
        background: $warning 50%;
    }

    #b_true, #b_false {
        background: $accent 40%;
    }

    #modos {
        height: auto;
        margin: 0 0 1 0;
    }

    #modos Button {
        width: 1fr;
        height: 3;
        margin: 0 1;
    }

    #resultado {
        background: $surface;
        border: solid $primary 30%;
        width: 100%;
        height: auto;
        max-height: 20;
        overflow-y: auto;
        padding: 0 1;
        margin: 1 0 0 0;
    }

    #legenda {
        color: $text-muted;
        text-align: center;
        width: 100%;
        margin: 1 0;
    }

    DataTable {
        height: auto;
        max-height: 100%;
    }

    .var-input {
        width: 8;
    }

    .var-label {
        width: 4;
        text-style: bold;
    }
    """

    def __init__(self):
        super().__init__()
        self._modo = "tabela"
        self._aguardando = False
        self._vars_calc = []
        self._expr_calc = ""

    def compose(self):
        yield Header(show_clock=True)
        yield Vertical(
            Static(id="display"),
            Horizontal(
                Button("Tabela", id="m_tabela", variant="primary"),
                Button("Expressao", id="m_expressao"),
                Button("Prova", id="m_prova"),
                id="modos",
            ),
            *(self._linha(r) for r in ROTULOS),
            Static(id="resultado"),
            Static(LEGENDA, id="legenda"),
            id="painel",
        )
        yield Footer()

    def _linha(self, rotulos):
        btns = []
        for r in rotulos:
            b = Button(r, id=id_do_botao(r), classes=classe_do_botao(r))
            btns.append(b)
        return Horizontal(*btns, classes="linha")

    def on_mount(self):
        self._atualizar_display()

    def _expr(self):
        return self.query_one("#display").content or ""

    def _set_expr(self, val):
        self.query_one("#display").update(val or " ")
        self._atualizar_display()

    def _inserir(self, texto):
        self.query_one("#display").update(self._expr() + texto)
        self._atualizar_display()

    def _atualizar_display(self):
        d = self.query_one("#display")
        e = self._expr()
        d.update(e if e else " ")

    def _limpar_res(self):
        self.query_one("#resultado").remove_children()

    def _mostrar_res(self, texto):
        self._limpar_res()
        self.query_one("#resultado").mount(Static(texto))

    def on_button_pressed(self, event):
        bid = event.button.id

        if bid.startswith("m_"):
            m = bid.replace("m_", "")
            self._modo = m
            self._limpar_res()
            self._aguardando = False
            for nome in ("tabela", "expressao", "prova"):
                b = self.query_one(f"#m_{nome}")
                b.variant = "primary" if nome == m else "default"
            return

        if bid == "b_calc":
            self._avaliar()
            return

        if bid == "b_calcular":
            self._calcular()
            return

        if self._aguardando:
            self._limpar_res()
            self._aguardando = False

        if bid == "b_clear":
            self._set_expr("")
            return

        if bid == "b_backspace":
            e = self._expr()
            if e:
                self._set_expr(e[:-1])
            return

        if bid and bid.startswith("b_"):
            self._inserir(event.button.label.plain)

    def _avaliar(self):
        expr = self._expr().strip()
        if not expr:
            return
        interno = para_interno(expr)
        try:
            validate_expression(interno)
        except ValueError as e:
            self._mostrar_res(f"Erro: {e}")
            return

        if self._modo == "tabela":
            self._tabela(interno, expr)
        elif self._modo == "expressao":
            self._prep_expr(interno, expr)
        elif self._modo == "prova":
            self._prova(interno)

    def _tabela(self, interno, original):
        vars_ = extrair_vars(interno)
        area = self.query_one("#resultado")
        area.remove_children()
        if not vars_:
            try:
                r = resolve_expression(interno, [])
                area.mount(Static(f"Resultado: {r}"))
            except Exception as e:
                area.mount(Static(f"Erro: {e}"))
            return
        n = 2 ** len(vars_)
        tb = DataTable()
        tb.add_columns(*[para_exib(v) for v in vars_], para_exib(original))
        for i in range(n):
            bits = bin(i)[2:].zfill(len(vars_))
            vals = [b == "1" for b in bits]
            bd = [BooleanData(v, x) for v, x in zip(vars_, vals)]
            try:
                r = resolve_expression(interno, bd)
                tb.add_row(*[str(x) for x in vals], str(r))
            except Exception as e:
                tb.add_row(*[str(x) for x in vals], f"Erro: {e}")
        area.mount(tb)

    def _prep_expr(self, interno, original):
        vars_ = extrair_vars(interno)
        area = self.query_one("#resultado")
        area.remove_children()
        if not vars_:
            try:
                r = resolve_expression(interno, [])
                area.mount(Static(f"Resultado: {r}"))
            except Exception as e:
                area.mount(Static(f"Erro: {e}"))
            return
        area.mount(Static("Variaveis (V/F):"))
        self._vars_calc = vars_
        self._expr_calc = interno
        for v in vars_:
            inp = Input(placeholder="V/F", id=f"v_{v}", classes="var-input")
            area.mount(Horizontal(Label(f"{v}: ", classes="var-label"), inp, classes="var-row"))
        area.mount(Button("Calcular", id="b_calcular", variant="primary"))
        self._aguardando = True

    def _calcular(self):
        bd = []
        for v in self._vars_calc:
            inp = self.query_one(f"#v_{v}")
            raw = inp.value.strip()
            if not raw:
                return
            c = raw[0].upper()
            if c == "V":
                bd.append(BooleanData(v, True))
            elif c == "F":
                bd.append(BooleanData(v, False))
            else:
                return
        try:
            r = resolve_expression(self._expr_calc, bd)
            self.query_one("#resultado").mount(Static(f"Resultado: {r}"))
        except Exception as e:
            self._mostrar_res(f"Erro: {type(e).__name__}: {e}")

    def _prova(self, interno):
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        try:
            from src.inference_rules import prove_expression
            prove_expression(interno)
        except Exception as e:
            buf.write(f"Erro: {type(e).__name__}: {e}")
        finally:
            sys.stdout = old
        area = self.query_one("#resultado")
        area.remove_children()
        area.mount(Static(buf.getvalue()))


class LogicApp(App):
    def on_mount(self):
        self.push_screen(CalcScreen())


def main():
    LogicApp().run()


if __name__ == "__main__":
    main()
