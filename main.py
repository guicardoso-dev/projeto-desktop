import sys

from database.banco import Banco
from controllers.biblioteca import Biblioteca


def main():
    banco = Banco("biblioteca.db")
    biblioteca = Biblioteca(banco)
    banco.popular(biblioteca.hoje())

    if "--terminal" in sys.argv:
        from views.terminal import MenuTerminal
        MenuTerminal(biblioteca).iniciar()
    else:
        from views.gui import App
        App(biblioteca).mainloop()

    banco.fechar()


if __name__ == "__main__":
    main()
