class Store:
    def __init__(self):
        self.rows = []

    def add(self, row):
        self.rows.append(row)
        return self

    def total(self):
        return sum(self.rows)
