class Store:
    rows = []

    def add(self, row):
        self.rows.append(row)
        return self

    def total(self):
        return sum(self.rows)
