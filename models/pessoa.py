from abc import ABC, abstractmethod
import hashlib


def gerar_hash(senha):
    return hashlib.sha256(senha.encode()).hexdigest()


class Pessoa(ABC):
    def __init__(self, nome, login, senha_hash, id=None):
        self.id = id
        self.nome = nome
        self.login = login
        self.senha_hash = senha_hash

    def confere_senha(self, senha):
        return self.senha_hash == gerar_hash(senha)

    def is_funcionario(self):
        return False

    @abstractmethod
    def tipo(self):
        pass

    def __str__(self):
        return f"{self.nome} ({self.tipo()})"


class Usuario(Pessoa):
    @abstractmethod
    def prazo_dias(self):
        pass

    @abstractmethod
    def limite_livros(self):
        pass

    @abstractmethod
    def multa_por_dia(self):
        pass


class Estudante(Usuario):
    def tipo(self):
        return "Estudante"

    def prazo_dias(self):
        return 7

    def limite_livros(self):
        return 3

    def multa_por_dia(self):
        return 1.0


class Professor(Usuario):
    def tipo(self):
        return "Professor"

    def prazo_dias(self):
        return 14

    def limite_livros(self):
        return 5

    def multa_por_dia(self):
        return 0.5


class Funcionario(Pessoa):
    def tipo(self):
        return "Funcionario"

    def is_funcionario(self):
        return True


TIPOS = {"Estudante": Estudante, "Professor": Professor, "Funcionario": Funcionario}
