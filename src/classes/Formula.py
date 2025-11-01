class Formula:
    def __init__(self, value, children=None):
        self.value = value
        self.children = children if children is not None else []

    def __repr__(self):
        if not self.children:
            return str(self.value)
        return f"{self.value}{self.children}"

    def __eq__(self, other):
        if not isinstance(other, Formula):
            return NotImplemented
        return self.value == other.value and self.children == other.children
