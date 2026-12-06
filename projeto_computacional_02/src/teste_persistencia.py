import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from biblioteca import Biblioteca
from livro import Livro
from usuario import Usuario
from excecoes import *
db = os.path.join(tempfile.mkdtemp(), 't.db')
b = Biblioteca.com_banco("T", db)
for i in "1234": b.cadastrar_livro(Livro(f"Livro {i}", "A", i, 2000))
b.cadastrar_usuario(Usuario("Ana", "1", "M1"))
for e in (LivroDuplicadoException, UsuarioDuplicadoException):
    pass
try: b.cadastrar_livro(Livro("x","y","1",1)); assert 0
except LivroDuplicadoException: pass
b.emprestar_livro("M1","1"); b.emprestar_livro("M1","2"); b.emprestar_livro("M1","3")
try: b.emprestar_livro("M1","4"); assert 0
except LimiteEmprestimosExcedidoException: pass
b.devolver_livro("M1","2")
# reabre (simula fechar e abrir o programa)
b2 = Biblioteca.com_banco("T", db)
assert len(b2)==4
u = b2.buscar_usuario_por_matricula("M1")
assert sorted(l.isbn for l in u.livros_emprestados)==["1","3"], u.livros_emprestados
assert not b2.buscar_livro_por_isbn("1").disponivel and b2.buscar_livro_por_isbn("2").disponivel
assert len(b2.emprestimos)==3 and sum(1 for e in b2.emprestimos if e.data_devolucao)==1
b2.devolver_livro("M1","1")
b3 = Biblioteca.com_banco("T", db)
assert b3.buscar_livro_por_isbn("1").disponivel and len(b3.buscar_usuario_por_matricula("M1").livros_emprestados)==1
print("PERSISTENCIA OK")


# ---------- Teste do CRUD completo ----------
b = Biblioteca.com_banco("T", db)
b.atualizar_livro("3", "Novo Titulo", "Novo Autor", 2020)
b.cadastrar_usuario(Usuario("Bia", "2", "M2"))
try: b.cadastrar_usuario(Usuario("Clone", "2", "M3")); assert 0
except CpfDuplicadoException: pass
b.atualizar_usuario("M2", "Beatriz", "22")
try: b.remover_livro("3"); assert 0          # emprestado
except OperacaoNaoPermitidaException: pass
try: b.remover_usuario("M1"); assert 0       # tem livro em aberto
except OperacaoNaoPermitidaException: pass
b.remover_livro("4"); b.remover_usuario("M2")
b4 = Biblioteca.com_banco("T", db)
assert b4.buscar_livro_por_isbn("3").titulo == "Novo Titulo"
assert len(b4) == 3 and len(b4.usuarios) == 1
b4.devolver_livro("M1", "3"); b4.remover_livro("3")   # devolvido: pode excluir
assert len(Biblioteca.com_banco("T", db)) == 2
print("CRUD OK")
