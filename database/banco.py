import sqlite3
from datetime import date, timedelta

from models.pessoa import TIPOS, gerar_hash
from models.livro import Livro
from models.emprestimo import Emprestimo


class Banco:
    def __init__(self, caminho="biblioteca.db"):
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.executescript("""
            CREATE TABLE IF NOT EXISTS pessoas (
                id INTEGER PRIMARY KEY, tipo TEXT, nome TEXT, login TEXT UNIQUE, senha TEXT);
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY, titulo TEXT, autor TEXT, ano INTEGER,
                quantidade INTEGER, disponiveis INTEGER);
            CREATE TABLE IF NOT EXISTS emprestimos (
                id INTEGER PRIMARY KEY, usuario_id INTEGER, livro_id INTEGER,
                inicio TEXT, fim TEXT, devolvido_em TEXT);
        """)

    # ---------- pessoas
    def _pessoa(self, linha):
        if linha is None:
            return None
        classe = TIPOS[linha["tipo"]]
        return classe(linha["nome"], linha["login"], linha["senha"], linha["id"])

    def salvar_pessoa(self, p):
        cur = self.con.execute(
            "INSERT INTO pessoas (tipo, nome, login, senha) VALUES (?, ?, ?, ?)",
            (p.tipo(), p.nome, p.login, p.senha_hash))
        self.con.commit()
        p.id = cur.lastrowid
        return p

    def pessoa_por_login(self, login):
        return self._pessoa(self.con.execute(
            "SELECT * FROM pessoas WHERE login = ?", (login,)).fetchone())

    def pessoa_por_id(self, id):
        return self._pessoa(self.con.execute(
            "SELECT * FROM pessoas WHERE id = ?", (id,)).fetchone())

    def listar_pessoas(self):
        return [self._pessoa(l) for l in self.con.execute("SELECT * FROM pessoas ORDER BY nome")]

    # ---------- livros
    def _livro(self, linha):
        if linha is None:
            return None
        return Livro(linha["titulo"], linha["autor"], linha["ano"], linha["quantidade"],
                     linha["disponiveis"], linha["id"])

    def salvar_livro(self, l):
        if l.id is None:
            cur = self.con.execute(
                "INSERT INTO livros (titulo, autor, ano, quantidade, disponiveis) VALUES (?, ?, ?, ?, ?)",
                (l.titulo, l.autor, l.ano, l.quantidade, l.disponiveis))
            l.id = cur.lastrowid
        else:
            self.con.execute("UPDATE livros SET disponiveis = ? WHERE id = ?", (l.disponiveis, l.id))
        self.con.commit()
        return l

    def livro_por_id(self, id):
        return self._livro(self.con.execute("SELECT * FROM livros WHERE id = ?", (id,)).fetchone())

    def listar_livros(self, busca=""):
        termo = f"%{busca}%"
        linhas = self.con.execute(
            "SELECT * FROM livros WHERE titulo LIKE ? OR autor LIKE ? ORDER BY titulo", (termo, termo))
        return [self._livro(l) for l in linhas]

    def remover_livro(self, id):
        self.con.execute("DELETE FROM emprestimos WHERE livro_id = ?", (id,))
        self.con.execute("DELETE FROM livros WHERE id = ?", (id,))
        self.con.commit()

    # ---------- empréstimos
    def _emprestimo(self, linha):
        if linha is None:
            return None
        devolvido = linha["devolvido_em"]
        return Emprestimo(
            self.pessoa_por_id(linha["usuario_id"]), self.livro_por_id(linha["livro_id"]),
            date.fromisoformat(linha["inicio"]), date.fromisoformat(linha["fim"]),
            date.fromisoformat(devolvido) if devolvido else None, linha["id"])

    def salvar_emprestimo(self, e):
        devolvido = e.devolvido_em.isoformat() if e.devolvido_em else None
        if e.id is None:
            cur = self.con.execute(
                "INSERT INTO emprestimos (usuario_id, livro_id, inicio, fim, devolvido_em) VALUES (?, ?, ?, ?, ?)",
                (e.usuario.id, e.livro.id, e.prazo.inicio.isoformat(), e.prazo.fim.isoformat(), devolvido))
            e.id = cur.lastrowid
        else:
            self.con.execute("UPDATE emprestimos SET devolvido_em = ? WHERE id = ?", (devolvido, e.id))
        self.con.commit()
        return e

    def emprestimo_por_id(self, id):
        return self._emprestimo(self.con.execute(
            "SELECT * FROM emprestimos WHERE id = ?", (id,)).fetchone())

    def listar_emprestimos(self, usuario_id=None, so_ativos=False):
        sql = "SELECT * FROM emprestimos WHERE 1 = 1"
        params = []
        if usuario_id is not None:
            sql += " AND usuario_id = ?"
            params.append(usuario_id)
        if so_ativos:
            sql += " AND devolvido_em IS NULL"
        sql += " ORDER BY id DESC"
        return [self._emprestimo(l) for l in self.con.execute(sql, params)]

    # ---------- dados iniciais
    def popular(self, hoje):
        if self.listar_pessoas():
            return
        self.salvar_pessoa(TIPOS["Funcionario"]("Administrador", "admin", gerar_hash("admin123")))
        ana = self.salvar_pessoa(TIPOS["Estudante"]("Ana Souza", "ana", gerar_hash("123")))
        self.salvar_pessoa(TIPOS["Professor"]("Carlos Lima", "carlos", gerar_hash("123")))
        livros = [
            Livro("Dom Casmurro", "Machado de Assis", 1899, 3),
            Livro("O Cortiço", "Aluísio Azevedo", 1890, 2),
            Livro("Vidas Secas", "Graciliano Ramos", 1938, 2),
            Livro("A Hora da Estrela", "Clarice Lispector", 1977, 1),
            Livro("Código Limpo", "Robert C. Martin", 2008, 2),
            Livro("Python Fluente", "Luciano Ramalho", 2015, 2),
        ]
        for livro in livros:
            self.salvar_livro(livro)
        livros[0].retirar()
        self.salvar_livro(livros[0])
        self.salvar_emprestimo(Emprestimo(ana, livros[0], hoje - timedelta(days=10)))

    def fechar(self):
        self.con.close()
