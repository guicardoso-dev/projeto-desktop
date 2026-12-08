import unittest
from datetime import date, timedelta

from database.banco import Banco
from controllers.biblioteca import Biblioteca, ErroBiblioteca
from models.pessoa import Pessoa, Estudante, Professor, Funcionario


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.data = date(2026, 3, 1)
        self.banco = Banco(":memory:")
        self.bib = Biblioteca(self.banco, hoje=lambda: self.data)
        self.banco.popular(self.data)
        self.admin = self.bib.login("admin", "admin123")
        self.ana = self.bib.login("ana", "123")
        self.carlos = self.bib.login("carlos", "123")

    def test_heranca_e_polimorfismo(self):
        self.assertIsInstance(self.ana, Estudante)
        self.assertIsInstance(self.carlos, Professor)
        self.assertIsInstance(self.admin, Funcionario)
        self.assertEqual(self.ana.prazo_dias(), 7)
        self.assertEqual(self.carlos.prazo_dias(), 14)
        with self.assertRaises(TypeError):
            Pessoa("x", "x", "x")

    def test_login_errado(self):
        with self.assertRaises(ErroBiblioteca):
            self.bib.login("ana", "errada")

    def test_alugar(self):
        e = self.bib.alugar(self.carlos, 2)
        self.assertEqual(e.prazo.fim, self.data + timedelta(days=14))
        self.assertEqual(self.banco.livro_por_id(2).disponiveis, 1)

    def test_bloqueia_com_atraso(self):
        with self.assertRaises(ErroBiblioteca):
            self.bib.alugar(self.ana, 2)

    def test_devolver_com_multa(self):
        emp = self.bib.meus_emprestimos(self.ana)[0]
        self.assertEqual(self.bib.devolver(self.ana, emp.id), 3.0)
        self.assertEqual(self.bib.meus_emprestimos(self.ana)[0].status(self.data), "Devolvido")

    def test_nao_devolve_emprestimo_de_outro(self):
        emp = self.bib.meus_emprestimos(self.ana)[0]
        with self.assertRaises(ErroBiblioteca):
            self.bib.devolver(self.carlos, emp.id)

    def test_limite(self):
        for livro_id in (2, 3, 4, 5, 6):
            self.bib.alugar(self.carlos, livro_id)
        novo = self.bib.adicionar_livro(self.admin, "Novo", "Autor", 2020, 1)
        with self.assertRaises(ErroBiblioteca):
            self.bib.alugar(self.carlos, novo.id)

    def test_funcionario_gerencia_acervo(self):
        livro = self.bib.adicionar_livro(self.admin, "Teste", "Autor", 2024, 2)
        self.assertEqual(len(self.bib.livros("Teste")), 1)
        self.bib.remover_livro(self.admin, livro.id)
        self.assertEqual(self.bib.livros("Teste"), [])
        with self.assertRaises(ErroBiblioteca):
            self.bib.adicionar_livro(self.ana, "X", "Y", 2000, 1)

    def test_nao_remove_livro_emprestado(self):
        with self.assertRaises(ErroBiblioteca):
            self.bib.remover_livro(self.admin, 1)

    def test_cadastrar_pessoa(self):
        self.bib.cadastrar_pessoa(self.admin, "Professor", "Bia", "bia", "123")
        self.assertIsInstance(self.bib.login("bia", "123"), Professor)
        with self.assertRaises(ErroBiblioteca):
            self.bib.cadastrar_pessoa(self.admin, "Estudante", "Outra", "bia", "123")


if __name__ == "__main__":
    unittest.main()
