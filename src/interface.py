import tkinter as tk
from tkinter import ttk, messagebox

from livro import Livro
from usuario import Usuario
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

ERROS_DO_SISTEMA = (
    LivroIndisponivelException,
    LivroNaoEncontradoException,
    UsuarioNaoEncontradoException,
    LimiteEmprestimosExcedidoException,
    LivroDuplicadoException,
    UsuarioDuplicadoException,
    CpfDuplicadoException,
    OperacaoNaoPermitidaException,
)


class InterfaceBiblioteca:
    """
    Interface gráfica (Tkinter) do sistema. Ela só cuida da tela: toda a regra
    de negócio continua na classe Biblioteca.
    """

    def __init__(self, biblioteca):
        self.biblioteca = biblioteca
        self.janela = tk.Tk()
        self.janela.title(f"Sistema de Biblioteca - {biblioteca.nome}")
        self.janela.geometry("820x500")

        abas = ttk.Notebook(self.janela)
        abas.pack(fill="both", expand=True, padx=8, pady=8)

        self._montar_aba_acervo(abas)
        self._montar_aba_usuarios(abas)
        self._montar_aba_emprestimos(abas)

        self.atualizar_tudo()

    # ---------- Utilitários ----------

    def _campo(self, pai, rotulo, linha, coluna=0):
        ttk.Label(pai, text=rotulo).grid(row=linha, column=coluna, sticky="w", padx=4, pady=2)
        entrada = ttk.Entry(pai, width=28)
        entrada.grid(row=linha, column=coluna + 1, padx=4, pady=2)
        return entrada

    def _tabela(self, pai, colunas):
        tabela = ttk.Treeview(pai, columns=[c for c, _ in colunas], show="headings", height=10)
        for chave, titulo in colunas:
            tabela.heading(chave, text=titulo)
            tabela.column(chave, width=120)
        tabela.pack(fill="both", expand=True, padx=4, pady=4)
        return tabela

    def _executar(self, acao):
        """Roda uma ação da Biblioteca e mostra os erros de regra de negócio em uma janela."""
        try:
            acao()
            self.atualizar_tudo()
            return True
        except ERROS_DO_SISTEMA as erro:
            messagebox.showerror("Erro", str(erro))
        except ValueError:
            messagebox.showerror("Erro", "Preencha todos os campos corretamente.")
        return False

    # ---------- Aba Acervo ----------

    def _montar_aba_acervo(self, abas):
        aba = ttk.Frame(abas)
        abas.add(aba, text="Acervo")

        form = ttk.LabelFrame(aba, text="Cadastrar livro")
        form.pack(fill="x", padx=4, pady=4)
        self.e_titulo = self._campo(form, "Título", 0)
        self.e_autor = self._campo(form, "Autor", 1)
        self.e_isbn = self._campo(form, "ISBN", 0, 2)
        self.e_ano = self._campo(form, "Ano", 1, 2)
        botoes = ttk.Frame(form)
        botoes.grid(row=2, column=0, columnspan=4, pady=4)
        ttk.Button(botoes, text="Cadastrar", command=self.cadastrar_livro).pack(side="left", padx=4)
        ttk.Button(botoes, text="Atualizar (pelo ISBN)", command=self.atualizar_livro).pack(side="left", padx=4)
        ttk.Button(botoes, text="Excluir", command=self.excluir_livro).pack(side="left", padx=4)
        ttk.Button(botoes, text="Limpar campos", command=self._limpar_form_livro).pack(side="left", padx=4)

        busca = ttk.Frame(aba)
        busca.pack(fill="x", padx=4)
        ttk.Label(busca, text="Buscar por título:").pack(side="left")
        self.e_busca = ttk.Entry(busca, width=30)
        self.e_busca.pack(side="left", padx=4)
        ttk.Button(busca, text="Buscar", command=self.atualizar_acervo).pack(side="left")
        ttk.Button(busca, text="Limpar", command=self._limpar_busca).pack(side="left", padx=4)

        self.t_acervo = self._tabela(aba, [
            ("isbn", "ISBN"), ("titulo", "Título"), ("autor", "Autor"),
            ("ano", "Ano"), ("status", "Status"),
        ])
        self.t_acervo.bind("<<TreeviewSelect>>", self._selecionar_livro)

    def cadastrar_livro(self):
        def acao():
            livro = Livro(self.e_titulo.get().strip(), self.e_autor.get().strip(),
                          self.e_isbn.get().strip(), int(self.e_ano.get()))
            if not livro.titulo or not livro.autor or not livro.isbn:
                raise ValueError
            self.biblioteca.cadastrar_livro(livro)
        if self._executar(acao):
            for e in (self.e_titulo, self.e_autor, self.e_isbn, self.e_ano):
                e.delete(0, tk.END)

    def _ler_livro(self):
        livro = Livro(self.e_titulo.get().strip(), self.e_autor.get().strip(),
                      self.e_isbn.get().strip(), int(self.e_ano.get()))
        if not livro.titulo or not livro.autor or not livro.isbn:
            raise ValueError
        return livro

    def _selecionar_livro(self, _evento=None):
        sel = self.t_acervo.selection()
        if not sel:
            return
        isbn, titulo, autor, ano, _ = self.t_acervo.item(sel[0], "values")
        self._limpar_form_livro()
        for entrada, valor in ((self.e_titulo, titulo), (self.e_autor, autor),
                               (self.e_isbn, isbn), (self.e_ano, ano)):
            entrada.insert(0, valor)

    def _limpar_form_livro(self):
        for e in (self.e_titulo, self.e_autor, self.e_isbn, self.e_ano):
            e.delete(0, tk.END)

    def atualizar_livro(self):
        def acao():
            l = self._ler_livro()
            self.biblioteca.atualizar_livro(l.isbn, l.titulo, l.autor, l.ano)
        if self._executar(acao):
            self._limpar_form_livro()
            messagebox.showinfo("Pronto", "Livro atualizado.")

    def excluir_livro(self):
        isbn = self.e_isbn.get().strip()
        if not isbn:
            messagebox.showerror("Erro", "Selecione um livro na tabela.")
            return
        if messagebox.askyesno("Confirmar", f"Excluir o livro de ISBN {isbn}?"):
            if self._executar(lambda: self.biblioteca.remover_livro(isbn)):
                self._limpar_form_livro()

    def _limpar_busca(self):
        self.e_busca.delete(0, tk.END)
        self.atualizar_acervo()

    def atualizar_acervo(self):
        self.t_acervo.delete(*self.t_acervo.get_children())
        termo = self.e_busca.get().strip()
        livros = self.biblioteca.buscar_livro_por_titulo(termo) if termo else list(self.biblioteca)
        for l in livros:
            status = "Disponível" if l.disponivel else "Emprestado"
            self.t_acervo.insert("", tk.END, values=(l.isbn, l.titulo, l.autor, l.ano, status))

    # ---------- Aba Usuários ----------

    def _montar_aba_usuarios(self, abas):
        aba = ttk.Frame(abas)
        abas.add(aba, text="Usuários")

        form = ttk.LabelFrame(aba, text="Cadastrar usuário")
        form.pack(fill="x", padx=4, pady=4)
        self.e_nome = self._campo(form, "Nome", 0)
        self.e_cpf = self._campo(form, "CPF", 1)
        self.e_matricula = self._campo(form, "Matrícula", 0, 2)
        botoes = ttk.Frame(form)
        botoes.grid(row=2, column=0, columnspan=4, pady=4)
        ttk.Button(botoes, text="Cadastrar", command=self.cadastrar_usuario).pack(side="left", padx=4)
        ttk.Button(botoes, text="Atualizar (pela matrícula)", command=self.atualizar_usuario).pack(side="left", padx=4)
        ttk.Button(botoes, text="Excluir", command=self.excluir_usuario).pack(side="left", padx=4)
        ttk.Button(botoes, text="Limpar campos", command=self._limpar_form_usuario).pack(side="left", padx=4)

        self.t_usuarios = self._tabela(aba, [
            ("matricula", "Matrícula"), ("nome", "Nome"), ("cpf", "CPF"), ("livros", "Livros emprestados"),
        ])
        self.t_usuarios.bind("<<TreeviewSelect>>", self._selecionar_usuario)

    def cadastrar_usuario(self):
        def acao():
            usuario = Usuario(self.e_nome.get().strip(), self.e_cpf.get().strip(),
                              self.e_matricula.get().strip())
            if not usuario.nome or not usuario.cpf or not usuario.matricula:
                raise ValueError
            self.biblioteca.cadastrar_usuario(usuario)
        if self._executar(acao):
            for e in (self.e_nome, self.e_cpf, self.e_matricula):
                e.delete(0, tk.END)

    def _selecionar_usuario(self, _evento=None):
        sel = self.t_usuarios.selection()
        if not sel:
            return
        matricula, nome, cpf, _ = self.t_usuarios.item(sel[0], "values")
        self._limpar_form_usuario()
        for entrada, valor in ((self.e_nome, nome), (self.e_cpf, cpf), (self.e_matricula, matricula)):
            entrada.insert(0, valor)

    def _limpar_form_usuario(self):
        for e in (self.e_nome, self.e_cpf, self.e_matricula):
            e.delete(0, tk.END)

    def atualizar_usuario(self):
        def acao():
            nome, cpf, mat = (self.e_nome.get().strip(), self.e_cpf.get().strip(),
                              self.e_matricula.get().strip())
            if not nome or not cpf or not mat:
                raise ValueError
            self.biblioteca.atualizar_usuario(mat, nome, cpf)
        if self._executar(acao):
            self._limpar_form_usuario()
            messagebox.showinfo("Pronto", "Usuário atualizado.")

    def excluir_usuario(self):
        mat = self.e_matricula.get().strip()
        if not mat:
            messagebox.showerror("Erro", "Selecione um usuário na tabela.")
            return
        if messagebox.askyesno("Confirmar", f"Excluir o usuário de matrícula {mat}?"):
            if self._executar(lambda: self.biblioteca.remover_usuario(mat)):
                self._limpar_form_usuario()

    def atualizar_usuarios(self):
        self.t_usuarios.delete(*self.t_usuarios.get_children())
        for u in self.biblioteca.usuarios:
            self.t_usuarios.insert("", tk.END, values=(
                u.matricula, u.nome, u.cpf, len(u.livros_emprestados)))

    # ---------- Aba Empréstimos ----------

    def _montar_aba_emprestimos(self, abas):
        aba = ttk.Frame(abas)
        abas.add(aba, text="Empréstimos")

        form = ttk.LabelFrame(aba, text="Emprestar / Devolver")
        form.pack(fill="x", padx=4, pady=4)
        self.e_emp_matricula = self._campo(form, "Matrícula", 0)
        self.e_emp_isbn = self._campo(form, "ISBN", 1)
        ttk.Button(form, text="Emprestar", command=self.emprestar).grid(row=0, column=2, padx=8)
        ttk.Button(form, text="Devolver", command=self.devolver).grid(row=1, column=2, padx=8)

        self.t_emprestimos = self._tabela(aba, [
            ("livro", "Livro"), ("usuario", "Usuário"), ("data", "Empréstimo"),
            ("previsto", "Devolução prevista"), ("situacao", "Situação"),
        ])

    def emprestar(self):
        self._executar(lambda: self.biblioteca.emprestar_livro(
            self.e_emp_matricula.get().strip(), self.e_emp_isbn.get().strip()))

    def devolver(self):
        self._executar(lambda: self.biblioteca.devolver_livro(
            self.e_emp_matricula.get().strip(), self.e_emp_isbn.get().strip()))

    def atualizar_emprestimos(self):
        self.t_emprestimos.delete(*self.t_emprestimos.get_children())
        for e in self.biblioteca.emprestimos:
            if e.data_devolucao:
                situacao = "Devolvido" + (" com atraso" if e.esta_atrasado() else "")
            else:
                situacao = "ATRASADO" if e.esta_atrasado() else "Em aberto"
            self.t_emprestimos.insert("", tk.END, values=(
                e.livro.titulo, e.usuario.nome, e.data_emprestimo,
                e.data_prevista_devolucao, situacao))

    # ---------- Geral ----------

    def atualizar_tudo(self):
        self.atualizar_acervo()
        self.atualizar_usuarios()
        self.atualizar_emprestimos()

    def executar(self):
        self.janela.mainloop()
