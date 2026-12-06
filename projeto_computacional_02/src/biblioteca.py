from excecoes import (
    LivroIndisponivelException,
    LivroNaoEncontradoException,
    UsuarioNaoEncontradoException,
    LimiteEmprestimosExcedidoException,
    LivroDuplicadoException,
    UsuarioDuplicadoException,
    CpfDuplicadoException,
    OperacaoNaoPermitidaException,
)
from emprestimo import Emprestimo
from decoradores import avisar_operacao


class Biblioteca:
    """
    Classe responsável por gerenciar o acervo de livros, os usuários
    cadastrados e os empréstimos feitos. Ninguém deve mexer diretamente
    nas listas internas por fora dessa classe (encapsulamento).
    """

    def __init__(self, nome, repositorio=None):
        self.nome = nome
        # Repositório opcional: se existir, tudo é gravado no banco (persistência).
        self._repositorio = repositorio
        self._acervo = []       # lista de objetos Livro
        self._usuarios = []     # lista de objetos Usuario
        self._emprestimos = []  # lista de objetos Emprestimo

    # ---------- Cadastro ----------

    def cadastrar_livro(self, livro):
        if any(l.isbn == livro.isbn for l in self._acervo):
            raise LivroDuplicadoException(livro.isbn)
        self._acervo.append(livro)
        if self._repositorio:
            self._repositorio.salvar_livro(livro)

    def cadastrar_usuario(self, usuario):
        if any(u.matricula == usuario.matricula for u in self._usuarios):
            raise UsuarioDuplicadoException(usuario.matricula)
        if any(u.cpf == usuario.cpf for u in self._usuarios):
            raise CpfDuplicadoException(usuario.cpf)
        self._usuarios.append(usuario)
        if self._repositorio:
            self._repositorio.salvar_usuario(usuario)

    # ---------- Atualização e exclusão ----------

    def atualizar_livro(self, isbn, titulo, autor, ano):
        livro = self.buscar_livro_por_isbn(isbn)
        livro.atualizar_dados(titulo, autor, ano)
        if self._repositorio:
            self._repositorio.salvar_livro(livro)

    def remover_livro(self, isbn):
        livro = self.buscar_livro_por_isbn(isbn)
        if not livro.disponivel:
            raise OperacaoNaoPermitidaException(
                f"Não é possível excluir '{livro.titulo}': o livro está emprestado.")
        self._acervo.remove(livro)
        self._emprestimos = [e for e in self._emprestimos if e.livro != livro]
        if self._repositorio:
            self._repositorio.excluir_livro(isbn)

    def atualizar_usuario(self, matricula, nome, cpf):
        usuario = self.buscar_usuario_por_matricula(matricula)
        if any(u.cpf == cpf and u is not usuario for u in self._usuarios):
            raise CpfDuplicadoException(cpf)
        usuario.atualizar_dados(nome, cpf)
        if self._repositorio:
            self._repositorio.salvar_usuario(usuario)

    def remover_usuario(self, matricula):
        usuario = self.buscar_usuario_por_matricula(matricula)
        if usuario.livros_emprestados:
            raise OperacaoNaoPermitidaException(
                f"Não é possível excluir {usuario.nome}: há livros emprestados em aberto.")
        self._usuarios.remove(usuario)
        self._emprestimos = [e for e in self._emprestimos if e.usuario is not usuario]
        if self._repositorio:
            self._repositorio.excluir_usuario(matricula)

    # ---------- Buscas ----------

    def buscar_livro_por_isbn(self, isbn):
        for livro in self._acervo:
            if livro.isbn == isbn:
                return livro
        raise LivroNaoEncontradoException(isbn)

    def buscar_livro_por_titulo(self, titulo):
        encontrados = [livro for livro in self._acervo if titulo.lower() in livro.titulo.lower()]
        return encontrados

    def buscar_usuario_por_matricula(self, matricula):
        for usuario in self._usuarios:
            if usuario.matricula == matricula:
                return usuario
        raise UsuarioNaoEncontradoException(matricula)

    # ---------- Empréstimo e devolução ----------

    @avisar_operacao
    def emprestar_livro(self, matricula_usuario, isbn_livro):
        usuario = self.buscar_usuario_por_matricula(matricula_usuario)
        livro = self.buscar_livro_por_isbn(isbn_livro)

        if not livro.disponivel:
            raise LivroIndisponivelException(livro.titulo)

        if not usuario.pode_pegar_emprestado():
            raise LimiteEmprestimosExcedidoException(usuario.nome, 3)

        livro.marcar_como_emprestado()
        usuario.adicionar_livro(livro)
        if self._repositorio:
            self._repositorio.salvar_livro(livro)

        emprestimo = Emprestimo(livro, usuario)
        self._emprestimos.append(emprestimo)
        if self._repositorio:
            self._repositorio.salvar_emprestimo(emprestimo)
        return emprestimo

    @avisar_operacao
    def devolver_livro(self, matricula_usuario, isbn_livro):
        usuario = self.buscar_usuario_por_matricula(matricula_usuario)
        livro = self.buscar_livro_por_isbn(isbn_livro)

        emprestimo = self._encontrar_emprestimo_em_aberto(usuario, livro)
        emprestimo.registrar_devolucao()

        livro.marcar_como_disponivel()
        usuario.remover_livro(livro)

        if self._repositorio:
            self._repositorio.salvar_livro(livro)
            self._repositorio.salvar_emprestimo(emprestimo)
        return emprestimo

    def _encontrar_emprestimo_em_aberto(self, usuario, livro):
        for emprestimo in self._emprestimos:
            if (
                emprestimo.usuario == usuario
                and emprestimo.livro == livro
                and emprestimo.data_devolucao is None
            ):
                return emprestimo
        raise LivroNaoEncontradoException(
            f"empréstimo em aberto de '{livro.titulo}' para {usuario.nome}"
        )

    @classmethod
    def com_banco(cls, nome, caminho="biblioteca.db"):
        """Cria uma Biblioteca ligada a um banco SQLite, já carregando os dados salvos."""
        from repositorio import RepositorioSQLite
        repo = RepositorioSQLite(caminho)
        biblioteca = cls(nome, repo)
        biblioteca.carregar(*repo.carregar_tudo())
        return biblioteca

    # ---------- Listagens (usadas pela interface gráfica) ----------

    @property
    def usuarios(self):
        return list(self._usuarios)

    @property
    def emprestimos(self):
        return list(self._emprestimos)

    def carregar(self, livros, usuarios, emprestimos):
        """Preenche as listas internas com dados vindos do banco (sem regravar)."""
        self._acervo = livros
        self._usuarios = usuarios
        self._emprestimos = emprestimos

    # ---------- Recursos extras de POO ----------

    def __iter__(self):
        # Permite fazer: for livro in biblioteca:
        return iter(self._acervo)

    def __len__(self):
        return len(self._acervo)

    def __str__(self):
        return f"Biblioteca '{self.nome}' com {len(self._acervo)} livro(s) no acervo."
