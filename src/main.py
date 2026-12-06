from biblioteca import Biblioteca
from interface import InterfaceBiblioteca


def main():
    # Os dados ficam salvos no arquivo biblioteca.db (persistência com SQLite).
    biblioteca = Biblioteca.com_banco("Biblioteca Municipal", "biblioteca.db")
    InterfaceBiblioteca(biblioteca).executar()


if __name__ == "__main__":
    main()
