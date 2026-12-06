import sqlite3
from datetime import date

from livro import Livro
from usuario import Usuario
from emprestimo import Emprestimo


class RepositorioSQLite:
    """
    Responsável por salvar e carregar os dados da biblioteca em um banco
    SQLite (arquivo local). Assim os dados continuam existindo depois que
    o programa é fechado (persistência de dados).
    """

    def __init__(self, caminho="biblioteca.db"):
        self._caminho = caminho
        self._criar_tabelas()

    def _conectar(self):
        return sqlite3.connect(self._caminho)

    def _criar_tabelas(self):
        with self._conectar() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS livros (
                    isbn TEXT PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    ano INTEGER NOT NULL,
                    disponivel INTEGER NOT NULL DEFAULT 1
                );
                CREATE TABLE IF NOT EXISTS usuarios (
                    matricula TEXT PRIMARY KEY,
                    nome TEXT NOT NULL,
                    cpf TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS emprestimos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    isbn TEXT NOT NULL REFERENCES livros(isbn),
                    matricula TEXT NOT NULL REFERENCES usuarios(matricula),
                    data_emprestimo TEXT NOT NULL,
                    data_devolucao TEXT
                );
                """
            )

    # ---------- Gravação ----------

    def salvar_livro(self, livro):
        with self._conectar() as con:
            con.execute(
                "INSERT OR REPLACE INTO livros (isbn, titulo, autor, ano, disponivel) "
                "VALUES (?, ?, ?, ?, ?)",
                (livro.isbn, livro.titulo, livro.autor, livro.ano, int(livro.disponivel)),
            )

    def salvar_usuario(self, usuario):
        with self._conectar() as con:
            con.execute(
                "INSERT OR REPLACE INTO usuarios (matricula, nome, cpf) VALUES (?, ?, ?)",
                (usuario.matricula, usuario.nome, usuario.cpf),
            )

    def salvar_emprestimo(self, emprestimo):
        """Insere o empréstimo novo ou atualiza a data de devolução."""
        dev = emprestimo.data_devolucao.isoformat() if emprestimo.data_devolucao else None
        with self._conectar() as con:
            existente = con.execute(
                "SELECT id FROM emprestimos WHERE isbn = ? AND matricula = ? AND data_emprestimo = ?",
                (emprestimo.livro.isbn, emprestimo.usuario.matricula,
                 emprestimo.data_emprestimo.isoformat()),
            ).fetchone()
            if existente:
                con.execute("UPDATE emprestimos SET data_devolucao = ? WHERE id = ?",
                            (dev, existente[0]))
            else:
                con.execute(
                    "INSERT INTO emprestimos (isbn, matricula, data_emprestimo, data_devolucao) "
                    "VALUES (?, ?, ?, ?)",
                    (emprestimo.livro.isbn, emprestimo.usuario.matricula,
                     emprestimo.data_emprestimo.isoformat(), dev),
                )

    def excluir_livro(self, isbn):
        with self._conectar() as con:
            con.execute("DELETE FROM emprestimos WHERE isbn = ?", (isbn,))
            con.execute("DELETE FROM livros WHERE isbn = ?", (isbn,))

    def excluir_usuario(self, matricula):
        with self._conectar() as con:
            con.execute("DELETE FROM emprestimos WHERE matricula = ?", (matricula,))
            con.execute("DELETE FROM usuarios WHERE matricula = ?", (matricula,))

    # ---------- Leitura ----------

    def carregar_tudo(self):
        """Devolve (livros, usuarios, emprestimos) como objetos do sistema."""
        with self._conectar() as con:
            livros = [Livro(t, a, i, ano, bool(d)) for i, t, a, ano, d in
                      con.execute("SELECT isbn, titulo, autor, ano, disponivel FROM livros")]
            usuarios = [Usuario(n, c, m) for m, n, c in
                        con.execute("SELECT matricula, nome, cpf FROM usuarios")]
            linhas = con.execute(
                "SELECT isbn, matricula, data_emprestimo, data_devolucao FROM emprestimos ORDER BY id"
            ).fetchall()

        por_isbn = {l.isbn: l for l in livros}
        por_matricula = {u.matricula: u for u in usuarios}
        emprestimos = []
        for isbn, matricula, d_emp, d_dev in linhas:
            livro, usuario = por_isbn[isbn], por_matricula[matricula]
            emp = Emprestimo(livro, usuario, date.fromisoformat(d_emp),
                             date.fromisoformat(d_dev) if d_dev else None)
            emprestimos.append(emp)
            if d_dev is None:  # empréstimo em aberto: o livro volta para a lista do usuário
                usuario.adicionar_livro(livro)
        return livros, usuarios, emprestimos
