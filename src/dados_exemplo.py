from biblioteca import Biblioteca
from livro import Livro
from usuario import Usuario
from excecoes import LivroDuplicadoException, UsuarioDuplicadoException

LIVROS = [
    ("Dom Casmurro", "Machado de Assis", "111", 1899),
    ("O Cortiço", "Aluísio Azevedo", "222", 1890),
    ("Capitães da Areia", "Jorge Amado", "333", 1937),
    ("Vidas Secas", "Graciliano Ramos", "444", 1938),
    ("A Hora da Estrela", "Clarice Lispector", "555", 1977),
]
USUARIOS = [
    ("Ana Souza", "111.111.111-11", "2024001"),
    ("Bruno Lima", "222.222.222-22", "2024002"),
]


def popular(caminho="biblioteca.db"):
    """Cadastra dados fictícios no banco (ignora os que já existem)."""
    b = Biblioteca.com_banco("Biblioteca Municipal", caminho)
    for t, a, i, ano in LIVROS:
        try:
            b.cadastrar_livro(Livro(t, a, i, ano))
        except LivroDuplicadoException:
            pass
    for n, c, m in USUARIOS:
        try:
            b.cadastrar_usuario(Usuario(n, c, m))
        except UsuarioDuplicadoException:
            pass
    print("Dados de exemplo cadastrados.")


if __name__ == "__main__":
    popular()
