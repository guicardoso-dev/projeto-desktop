class Livro:
    def __init__(self, titulo, autor, ano, quantidade, disponiveis=None, id=None):
        self.id = id
        self.titulo = titulo
        self.autor = autor
        self.ano = int(ano)
        self.quantidade = int(quantidade)
        self.disponiveis = self.quantidade if disponiveis is None else int(disponiveis)

    def disponivel(self):
        return self.disponiveis > 0

    def retirar(self):
        if not self.disponivel():
            raise ValueError("Livro indisponível.")
        self.disponiveis -= 1

    def devolver(self):
        self.disponiveis += 1

    def __str__(self):
        return f"{self.titulo} - {self.autor} ({self.ano})"
