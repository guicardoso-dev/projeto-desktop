from controllers.biblioteca import ErroBiblioteca


class MenuTerminal:
    def __init__(self, biblioteca):
        self.bib = biblioteca
        self.pessoa = None

    def iniciar(self):
        print("\n=== BIBLIOTECA ===")
        print("Contas de teste: admin/admin123, ana/123, carlos/123")
        while True:
            login = input("\nLogin (ou 'sair'): ")
            if login == "sair":
                break
            senha = input("Senha: ")
            try:
                self.pessoa = self.bib.login(login, senha)
            except ErroBiblioteca as erro:
                print(erro)
                continue
            self.menu()

    def opcoes(self):
        if self.pessoa.is_funcionario():
            return [
                ("Ver livros", self.ver_livros),
                ("Adicionar livro", self.adicionar_livro),
                ("Remover livro", self.remover_livro),
                ("Ver empréstimos", self.ver_todos_emprestimos),
                ("Registrar devolução", self.devolver),
                ("Cadastrar pessoa", self.cadastrar_pessoa),
                ("Ver pessoas", self.ver_pessoas),
            ]
        return [
            ("Ver livros", self.ver_livros),
            ("Alugar livro", self.alugar),
            ("Meus empréstimos", self.meus_emprestimos),
            ("Devolver livro", self.devolver),
        ]

    def menu(self):
        while True:
            print(f"\n--- {self.pessoa} ---")
            opcoes = self.opcoes()
            for i, (texto, _) in enumerate(opcoes, 1):
                print(f"{i}. {texto}")
            print("0. Sair")
            escolha = input("> ")
            if escolha == "0":
                return
            if not escolha.isdigit() or not 1 <= int(escolha) <= len(opcoes):
                print("Opção inválida.")
                continue
            try:
                opcoes[int(escolha) - 1][1]()
            except ErroBiblioteca as erro:
                print("Erro:", erro)

    def ler_id(self, texto):
        valor = input(texto)
        if not valor.isdigit():
            raise ErroBiblioteca("Digite um número.")
        return int(valor)

    def mostrar_emprestimos(self, emprestimos):
        hoje = self.bib.hoje()
        if not emprestimos:
            print("Nenhum empréstimo.")
        for e in emprestimos:
            texto = (f"#{e.id} {e.livro.titulo} | {e.usuario.nome} | "
                     f"devolver até {e.prazo.fim:%d/%m/%Y} | {e.status(hoje)}")
            if e.multa(hoje):
                texto += f" | multa R$ {e.multa(hoje):.2f}"
            print(texto)

    # ---------- ações
    def ver_livros(self):
        for l in self.bib.livros(input("Buscar (Enter = todos): ")):
            print(f"[{l.id}] {l} - {l.disponiveis}/{l.quantidade} disponíveis")

    def alugar(self):
        e = self.bib.alugar(self.pessoa, self.ler_id("ID do livro: "))
        print(f"Livro alugado! Devolva até {e.prazo.fim:%d/%m/%Y}.")

    def meus_emprestimos(self):
        self.mostrar_emprestimos(self.bib.meus_emprestimos(self.pessoa))

    def devolver(self):
        multa = self.bib.devolver(self.pessoa, self.ler_id("Número do empréstimo (#): "))
        print(f"Devolvido. Multa: R$ {multa:.2f}" if multa else "Devolvido sem multa.")

    def adicionar_livro(self):
        l = self.bib.adicionar_livro(self.pessoa, input("Título: "), input("Autor: "),
                                     input("Ano: "), input("Quantidade: "))
        print(f"Livro cadastrado com ID {l.id}.")

    def remover_livro(self):
        self.bib.remover_livro(self.pessoa, self.ler_id("ID do livro: "))
        print("Livro removido.")

    def ver_todos_emprestimos(self):
        self.mostrar_emprestimos(self.bib.todos_emprestimos(self.pessoa))

    def cadastrar_pessoa(self):
        tipo = input("Tipo (Estudante/Professor/Funcionario): ").strip().capitalize()
        p = self.bib.cadastrar_pessoa(self.pessoa, tipo, input("Nome: "),
                                      input("Login: "), input("Senha: "))
        print(f"{p} cadastrado.")

    def ver_pessoas(self):
        for p in self.bib.pessoas(self.pessoa):
            print(f"[{p.id}] {p} - login: {p.login}")
