# 📚 Sistema de Gestão de Acervo Bibliotecário

Projeto prático desenvolvido para demonstração dos pilares de Programação Orientada a Objetos (POO) em Python: abstração, herança, polimorfismo, encapsulamento e tratamento de exceções.

**Projeto Computacional 2 (evolução do 1):** agora o sistema possui **interface gráfica (Tkinter)** e **persistência de dados (SQLite)**.

---

## 📌 Funcionalidades
- Cadastro de livros com controlo de estado (disponível/emprestado).
- Diferenciação de perfis (`Usuário` e `Bibliotecário`) a partir da classe abstrata `Pessoa`.
- Gestão de empréstimos com limite por leitor (máximo de 3 exemplares).
- Prazos automáticos de devolução (14 dias) e identificação de atrasos.
- Busca no acervo por título parcial ou ISBN exato.
- Utilização de decoradores para registo de operações concluídas com sucesso.
- **(Novo)** Interface gráfica com abas de Acervo, Usuários e Empréstimos (Tkinter).
- **(Novo)** Persistência em banco SQLite: livros, usuários e empréstimos continuam salvos ao fechar o programa.
- **(Novo)** CRUD completo de livros e usuários: cadastrar, listar/buscar, atualizar e excluir (excluir é bloqueado se houver empréstimo em aberto).
- **(Novo)** Bloqueio de cadastro duplicado (ISBN, matrícula e CPF únicos) com exceções próprias.

---

## 🛠️ Tecnologias e Bibliotecas
- **Python 3.10+**
- Módulos nativos da linguagem: `abc`, `datetime`, `functools`, `sqlite3` (persistência), `tkinter` (interface gráfica)

---

## 📐 Diagrama de Classes

```mermaid
classDiagram
    class Pessoa {
        <<abstract>>
        #_nome: str
        #_cpf: str
        +nome() str
        +cpf() str
        +atualizar_dados(nome, cpf) void
        +apresentar()* str
    }

    class Usuario {
        -_matricula: str
        -_livros_emprestados: list
        +matricula() str
        +livros_emprestados() list
        +pode_pegar_emprestado() bool
        +adicionar_livro(livro) void
        +remover_livro(livro) void
        +apresentar() str
    }

    class Bibliotecario {
        -_registro_funcional: str
        +registro_funcional() str
        +apresentar() str
    }

    class Livro {
        -_titulo: str
        -_autor: str
        -_isbn: str
        -_ano: int
        -_disponivel: bool
        +titulo() str
        +autor() str
        +isbn() str
        +ano() int
        +disponivel() bool
        +atualizar_dados(titulo, autor, ano) void
        +marcar_como_emprestado() void
        +marcar_como_disponivel() void
        +__eq__(other) bool
        +__str__() str
    }

    class Emprestimo {
        +livro: Livro
        +usuario: Usuario
        +data_emprestimo: date
        +data_prevista_devolucao: date
        +data_devolucao: date
        +registrar_devolucao() void
        +esta_atrasado() bool
        +__str__() str
    }

    class Biblioteca {
        +nome: str
        -_acervo: list
        -_usuarios: list
        -_emprestimos: list
        -_repositorio: RepositorioSQLite
        +com_banco(nome, caminho)$ Biblioteca
        +cadastrar_livro(livro) void
        +cadastrar_usuario(usuario) void
        +atualizar_livro(isbn, titulo, autor, ano) void
        +remover_livro(isbn) void
        +atualizar_usuario(matricula, nome, cpf) void
        +remover_usuario(matricula) void
        +buscar_livro_por_isbn(isbn) Livro
        +buscar_livro_por_titulo(titulo) list
        +buscar_usuario_por_matricula(matricula) Usuario
        +emprestar_livro(matricula, isbn) Emprestimo
        +devolver_livro(matricula, isbn) Emprestimo
        +carregar(livros, usuarios, emprestimos) void
    }

    class RepositorioSQLite {
        -_caminho: str
        +salvar_livro(livro) void
        +salvar_usuario(usuario) void
        +salvar_emprestimo(emprestimo) void
        +excluir_livro(isbn) void
        +excluir_usuario(matricula) void
        +carregar_tudo() tuple
    }

    class InterfaceBiblioteca {
        +biblioteca: Biblioteca
        +cadastrar_livro() void
        +cadastrar_usuario() void
        +atualizar_livro() void
        +excluir_livro() void
        +atualizar_usuario() void
        +excluir_usuario() void
        +emprestar() void
        +devolver() void
        +atualizar_tudo() void
        +executar() void
    }

    Pessoa <|-- Usuario
    Pessoa <|-- Bibliotecario
    Biblioteca "1" *-- "*" Livro
    Biblioteca "1" *-- "*" Usuario
    Biblioteca "1" *-- "*" Emprestimo
    Biblioteca --> RepositorioSQLite : usa
    InterfaceBiblioteca --> Biblioteca : controla
    Emprestimo "1" --> "1" Livro
    Emprestimo "1" --> "1" Usuario
```

---

## 🚀 Como Executar

```bash
cd projeto_computacional_02
python src/main.py
```

Dentro da pasta `v2`, abre a interface gráfica. Os dados são salvos no arquivo `biblioteca.db` (criado automaticamente na primeira execução).

Outros scripts em `src/`:
- `demo_console.py`: demonstração antiga em console (Projeto 1).
- `teste_persistencia.py`: teste automático da persistência.

> No Linux pode ser necessário instalar o Tkinter: `sudo apt install python3-tk`.

---

## 👥 Divisão de Tarefas

| Integrante | Atribuição / Responsabilidade |
| :--- | :--- |
| **Vinícius** *(Código)* | Implementação de toda a lógica e módulos do sistema (`Pessoa`, `Usuario`, `Bibliotecario`, `Livro`, `Emprestimo`, `Biblioteca`), regras de negócio, métodos especiais, decoradores, exceções e testes no `main.py`. |
| **Luan e Alexandre** *(GitHub/DevOps)* | Configuração do repositório no GitHub, estruturação da pasta modular `src/`, submissão e versionamento dos ficheiros, criação do `.gitignore` e configuração do `README.md` com o diagrama de classes. |
| **Alexandre** *(Documentação)* | Redação do relatório técnico, levantamento das justificativas do projeto, especificação das regras de negócio, mapeamento dos conceitos de POO aplicados e estruturação do documento para entrega. |
