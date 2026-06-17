class Operator:
    def __init__(self, symbol, function, precedence, parameters):
        self.symbol = symbol
        self.function = function
        self.precedence = precedence
        self.parameters = parameters

    def __repr__(self):
        return self.symbol


