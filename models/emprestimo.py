from datetime import timedelta


class Prazo:
    def __init__(self, inicio, dias=None, fim=None):
        self.inicio = inicio
        self.fim = fim or inicio + timedelta(days=dias)

    def dias_atraso(self, data):
        return max(0, (data - self.fim).days)


class Emprestimo:
    def __init__(self, usuario, livro, inicio, fim=None, devolvido_em=None, id=None):
        self.id = id
        self.usuario = usuario
        self.livro = livro
        # Composição: o Prazo é criado aqui e só existe dentro do empréstimo
        self.prazo = Prazo(inicio, usuario.prazo_dias(), fim)
        self.devolvido_em = devolvido_em

    def ativo(self):
        return self.devolvido_em is None

    def status(self, hoje):
        if not self.ativo():
            return "Devolvido"
        return "Atrasado" if self.prazo.dias_atraso(hoje) > 0 else "Em dia"

    def multa(self, hoje):
        data = self.devolvido_em or hoje
        return self.prazo.dias_atraso(data) * self.usuario.multa_por_dia()

    def devolver(self, hoje):
        if not self.ativo():
            raise ValueError("Empréstimo já devolvido.")
        self.devolvido_em = hoje
        self.livro.devolver()
        return self.multa(hoje)
