import tkinter as tk
from tkinter import ttk, messagebox

from controllers.biblioteca import ErroBiblioteca

AZUL = "#1F3A5F"
AMBAR = "#B7791F"
VERMELHO = "#C53030"
FUNDO = "#F5F1E8"


def aplicar_estilo(raiz):
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    raiz.configure(bg=FUNDO)
    estilo.configure(".", background=FUNDO, font=("Segoe UI", 10))
    estilo.configure("Topo.TFrame", background=AZUL)
    estilo.configure("Topo.TLabel", background=AZUL, foreground="white", font=("Segoe UI", 12, "bold"))
    estilo.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"), foreground=AZUL)
    estilo.configure("TButton", padding=(12, 6), font=("Segoe UI", 10, "bold"))
    for nome, cor in (("Azul", AZUL), ("Ambar", AMBAR), ("Vermelho", VERMELHO)):
        estilo.configure(f"{nome}.TButton", background=cor, foreground="white")
        estilo.map(f"{nome}.TButton", background=[("active", cor)])
    estilo.configure("Treeview", rowheight=26)
    estilo.configure("Treeview.Heading", background=AZUL, foreground="white", font=("Segoe UI", 10, "bold"))
    estilo.configure("TNotebook.Tab", padding=(16, 6), font=("Segoe UI", 10, "bold"))


class Tabela(ttk.Treeview):
    def __init__(self, mestre, colunas):
        super().__init__(mestre, columns=colunas, show="headings", selectmode="browse")
        for c in colunas:
            self.heading(c, text=c)
            self.column(c, width=120)
        self.tag_configure("Atrasado", background="#FDE2E1")
        self.tag_configure("Devolvido", foreground="gray")

    def preencher(self, linhas):
        self.delete(*self.get_children())
        for id, valores, tag in linhas:
            self.insert("", "end", iid=str(id), values=valores, tags=(tag,))

    def selecionado(self):
        sel = self.selection()
        if not sel:
            raise ErroBiblioteca("Selecione um item na tabela.")
        return int(sel[0])


class Formulario(tk.Toplevel):
    def __init__(self, mestre, titulo, campos):
        super().__init__(mestre)
        self.title(titulo)
        self.resultado = None
        self.entradas = {}
        for i, campo in enumerate(campos):
            ttk.Label(self, text=campo).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            if campo == "Tipo":
                entrada = ttk.Combobox(self, values=["Estudante", "Professor", "Funcionario"], state="readonly")
                entrada.current(0)
            else:
                entrada = ttk.Entry(self, width=30, show="*" if campo == "Senha" else "")
            entrada.grid(row=i, column=1, padx=10, pady=5)
            self.entradas[campo] = entrada
        ttk.Button(self, text="Salvar", style="Ambar.TButton", command=self.salvar).grid(
            row=len(campos), column=1, pady=10, sticky="e", padx=10)
        self.transient(mestre)
        self.wait_visibility()
        self.grab_set()
        self.wait_window()

    def salvar(self):
        self.resultado = {c: e.get() for c, e in self.entradas.items()}
        self.destroy()


class App(tk.Tk):
    def __init__(self, biblioteca):
        super().__init__()
        self.bib = biblioteca
        self.pessoa = None
        self.title("Biblioteca")
        self.geometry("950x580")
        aplicar_estilo(self)
        self.tela = None
        self.tela_login()

    def trocar(self, frame):
        if self.tela:
            self.tela.destroy()
        self.tela = frame
        frame.pack(fill="both", expand=True)

    def acao(self, funcao, sucesso=None):
        try:
            resultado = funcao()
        except ErroBiblioteca as erro:
            messagebox.showerror("Erro", str(erro))
            return
        if sucesso:
            messagebox.showinfo("Pronto", sucesso(resultado) if callable(sucesso) else sucesso)
        self.atualizar()

    # ---------- login
    def tela_login(self):
        frame = ttk.Frame(self)
        caixa = ttk.Frame(frame, padding=30)
        caixa.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Label(caixa, text="📚 Biblioteca", style="Titulo.TLabel").pack(pady=(0, 15))
        ttk.Label(caixa, text="Login").pack(anchor="w")
        login = ttk.Entry(caixa, width=30)
        login.pack(pady=(0, 8))
        ttk.Label(caixa, text="Senha").pack(anchor="w")
        senha = ttk.Entry(caixa, width=30, show="*")
        senha.pack(pady=(0, 12))

        def entrar():
            try:
                self.pessoa = self.bib.login(login.get(), senha.get())
            except ErroBiblioteca as erro:
                messagebox.showerror("Erro", str(erro))
                return
            self.tela_principal()

        ttk.Button(caixa, text="Entrar", style="Azul.TButton", command=entrar).pack(fill="x")
        ttk.Label(caixa, text="admin/admin123 · ana/123 · carlos/123", foreground="gray").pack(pady=(12, 0))
        senha.bind("<Return>", lambda e: entrar())
        self.trocar(frame)
        login.focus()

    # ---------- tela principal
    def tela_principal(self):
        frame = ttk.Frame(self)
        topo = ttk.Frame(frame, style="Topo.TFrame", padding=10)
        topo.pack(fill="x")
        ttk.Label(topo, text=f"📚 Biblioteca — {self.pessoa}", style="Topo.TLabel").pack(side="left")
        ttk.Button(topo, text="Sair", command=self.tela_login).pack(side="right")

        abas = ttk.Notebook(frame)
        abas.pack(fill="both", expand=True, padx=10, pady=10)
        self.trocar(frame)

        self.aba_livros(abas)
        self.aba_emprestimos(abas)
        if self.pessoa.is_funcionario():
            self.aba_pessoas(abas)
        self.atualizar()

    def barra(self, aba):
        barra = ttk.Frame(aba)
        barra.pack(fill="x", pady=(0, 8))
        return barra

    def aba_livros(self, abas):
        aba = ttk.Frame(abas, padding=10)
        abas.add(aba, text="Livros")
        barra = self.barra(aba)
        self.busca = tk.StringVar()
        ttk.Entry(barra, textvariable=self.busca, width=30).pack(side="left")
        ttk.Button(barra, text="Buscar", command=self.atualizar).pack(side="left", padx=5)
        if self.pessoa.is_funcionario():
            ttk.Button(barra, text="Remover", style="Vermelho.TButton", command=self.remover_livro).pack(side="right")
            ttk.Button(barra, text="Adicionar", style="Ambar.TButton", command=self.adicionar_livro).pack(side="right", padx=5)
        else:
            ttk.Button(barra, text="Alugar", style="Ambar.TButton", command=self.alugar).pack(side="right")
        self.tabela_livros = Tabela(aba, ("Título", "Autor", "Ano", "Disponíveis"))
        self.tabela_livros.pack(fill="both", expand=True)

    def aba_emprestimos(self, abas):
        aba = ttk.Frame(abas, padding=10)
        abas.add(aba, text="Empréstimos" if self.pessoa.is_funcionario() else "Meus empréstimos")
        barra = self.barra(aba)
        ttk.Button(barra, text="Devolver", style="Ambar.TButton", command=self.devolver).pack(side="right")
        self.tabela_emp = Tabela(aba, ("#", "Livro", "Usuário", "Devolver até", "Situação", "Multa"))
        self.tabela_emp.pack(fill="both", expand=True)

    def aba_pessoas(self, abas):
        aba = ttk.Frame(abas, padding=10)
        abas.add(aba, text="Pessoas")
        barra = self.barra(aba)
        ttk.Button(barra, text="Cadastrar", style="Ambar.TButton", command=self.cadastrar_pessoa).pack(side="right")
        self.tabela_pessoas = Tabela(aba, ("Nome", "Login", "Tipo"))
        self.tabela_pessoas.pack(fill="both", expand=True)

    def atualizar(self):
        if self.pessoa is None or not hasattr(self, "tabela_livros"):
            return
        hoje = self.bib.hoje()
        self.tabela_livros.preencher(
            (l.id, (l.titulo, l.autor, l.ano, f"{l.disponiveis}/{l.quantidade}"), "")
            for l in self.bib.livros(self.busca.get()))

        if self.pessoa.is_funcionario():
            emprestimos = self.bib.todos_emprestimos(self.pessoa)
        else:
            emprestimos = self.bib.meus_emprestimos(self.pessoa)
        self.tabela_emp.preencher(
            (e.id, (e.id, e.livro.titulo, e.usuario.nome, f"{e.prazo.fim:%d/%m/%Y}",
                    e.status(hoje), f"R$ {e.multa(hoje):.2f}"), e.status(hoje))
            for e in emprestimos)

        if self.pessoa.is_funcionario():
            self.tabela_pessoas.preencher(
                (p.id, (p.nome, p.login, p.tipo()), "") for p in self.bib.pessoas(self.pessoa))

    # ---------- ações
    def alugar(self):
        self.acao(lambda: self.bib.alugar(self.pessoa, self.tabela_livros.selecionado()),
                  lambda e: f"Livro alugado! Devolva até {e.prazo.fim:%d/%m/%Y}.")

    def devolver(self):
        self.acao(lambda: self.bib.devolver(self.pessoa, self.tabela_emp.selecionado()),
                  lambda multa: f"Devolvido. Multa: R$ {multa:.2f}" if multa else "Devolvido sem multa.")

    def adicionar_livro(self):
        dados = Formulario(self, "Novo livro", ["Título", "Autor", "Ano", "Quantidade"]).resultado
        if dados:
            self.acao(lambda: self.bib.adicionar_livro(
                self.pessoa, dados["Título"], dados["Autor"], dados["Ano"], dados["Quantidade"]),
                "Livro adicionado.")

    def remover_livro(self):
        if messagebox.askyesno("Remover", "Remover o livro selecionado?"):
            self.acao(lambda: self.bib.remover_livro(self.pessoa, self.tabela_livros.selecionado()),
                      "Livro removido.")

    def cadastrar_pessoa(self):
        dados = Formulario(self, "Nova pessoa", ["Tipo", "Nome", "Login", "Senha"]).resultado
        if dados:
            self.acao(lambda: self.bib.cadastrar_pessoa(
                self.pessoa, dados["Tipo"], dados["Nome"], dados["Login"], dados["Senha"]),
                lambda p: f"{p} cadastrado.")
