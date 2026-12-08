from datetime import date

from models.pessoa import Usuario, TIPOS, gerar_hash
from models.livro import Livro
from models.emprestimo import Emprestimo


class ErroBiblioteca(Exception):
    pass


class Biblioteca:
    def __init__(self, banco, hoje=date.today):
        self.banco = banco
        self.hoje = hoje

    def _exigir_funcionario(self, pessoa):
        if not pessoa.is_funcionario():
            raise ErroBiblioteca("Apenas funcionários podem fazer isso.")

    # ---------- todos
    def login(self, login, senha):
        pessoa = self.banco.pessoa_por_login(login.strip().lower())
        if pessoa is None or not pessoa.confere_senha(senha):
            raise ErroBiblioteca("Login ou senha inválidos.")
        return pessoa

    def livros(self, busca=""):
        return self.banco.listar_livros(busca)

    # ---------- usuário
    def alugar(self, usuario, livro_id):
        if not isinstance(usuario, Usuario):
            raise ErroBiblioteca("Somente usuários podem alugar livros.")
        livro = self.banco.livro_por_id(livro_id)
        if livro is None:
            raise ErroBiblioteca("Livro não encontrado.")
        if not livro.disponivel():
            raise ErroBiblioteca("Não há exemplares disponíveis.")

        ativos = self.banco.listar_emprestimos(usuario.id, so_ativos=True)
        if any(e.status(self.hoje()) == "Atrasado" for e in ativos):
            raise ErroBiblioteca("Você tem livros atrasados. Devolva-os primeiro.")
        if len(ativos) >= usuario.limite_livros():
            raise ErroBiblioteca(f"Limite de {usuario.limite_livros()} livros atingido.")
        if any(e.livro.id == livro.id for e in ativos):
            raise ErroBiblioteca("Você já está com este livro.")

        livro.retirar()
        self.banco.salvar_livro(livro)
        return self.banco.salvar_emprestimo(Emprestimo(usuario, livro, self.hoje()))

    def meus_emprestimos(self, usuario):
        return self.banco.listar_emprestimos(usuario.id)

    def devolver(self, pessoa, emprestimo_id):
        emp = self.banco.emprestimo_por_id(emprestimo_id)
        if emp is None:
            raise ErroBiblioteca("Empréstimo não encontrado.")
        if emp.usuario.id != pessoa.id and not pessoa.is_funcionario():
            raise ErroBiblioteca("Esse empréstimo não é seu.")
        try:
            multa = emp.devolver(self.hoje())
        except ValueError as erro:
            raise ErroBiblioteca(str(erro))
        self.banco.salvar_livro(emp.livro)
        self.banco.salvar_emprestimo(emp)
        return multa

    # ---------- funcionário
    def adicionar_livro(self, funcionario, titulo, autor, ano, quantidade):
        self._exigir_funcionario(funcionario)
        if not titulo.strip() or not autor.strip():
            raise ErroBiblioteca("Título e autor são obrigatórios.")
        try:
            livro = Livro(titulo.strip(), autor.strip(), ano, quantidade)
        except ValueError:
            raise ErroBiblioteca("Ano e quantidade devem ser números.")
        if livro.quantidade < 1:
            raise ErroBiblioteca("A quantidade deve ser pelo menos 1.")
        return self.banco.salvar_livro(livro)

    def remover_livro(self, funcionario, livro_id):
        self._exigir_funcionario(funcionario)
        livro = self.banco.livro_por_id(livro_id)
        if livro is None:
            raise ErroBiblioteca("Livro não encontrado.")
        if livro.disponiveis < livro.quantidade:
            raise ErroBiblioteca("Há exemplares emprestados deste livro.")
        self.banco.remover_livro(livro_id)

    def todos_emprestimos(self, funcionario, so_ativos=False):
        self._exigir_funcionario(funcionario)
        return self.banco.listar_emprestimos(so_ativos=so_ativos)

    def cadastrar_pessoa(self, funcionario, tipo, nome, login, senha):
        self._exigir_funcionario(funcionario)
        if tipo not in TIPOS:
            raise ErroBiblioteca("Tipo inválido.")
        login = login.strip().lower()
        if not nome.strip() or not login or not senha:
            raise ErroBiblioteca("Preencha todos os campos.")
        if self.banco.pessoa_por_login(login):
            raise ErroBiblioteca("Esse login já existe.")
        return self.banco.salvar_pessoa(TIPOS[tipo](nome.strip(), login, gerar_hash(senha)))

    def pessoas(self, funcionario):
        self._exigir_funcionario(funcionario)
        return self.banco.listar_pessoas()
