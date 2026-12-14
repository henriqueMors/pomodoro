"""Testes da lista de tarefas.  Rode com:  pytest"""
from datetime import datetime

from core.tarefas import ListaTarefas


def test_primeira_tarefa_vira_ativa():
    lista = ListaTarefas()
    lista.adicionar("Estudar Python", 2)
    lista.adicionar("Ler artigo")
    assert lista.tarefa_ativa().titulo == "Estudar Python"


def test_titulo_vazio_e_ignorado():
    lista = ListaTarefas()
    assert lista.adicionar("   ") is None
    assert lista.tarefas == []


def test_pomodoro_conta_na_tarefa_ativa():
    lista = ListaTarefas()
    lista.adicionar("A")
    lista.adicionar("B")
    lista.selecionar(1)
    lista.registrar_pomodoro()
    assert lista.tarefas[1].feitos == 1
    assert lista.tarefas[0].feitos == 0


def test_concluir_ativa_passa_para_proxima_pendente():
    lista = ListaTarefas()
    lista.adicionar("A")
    lista.adicionar("B")
    lista.alternar_concluida(0)
    assert lista.tarefa_ativa().titulo == "B"


def test_remover_ajusta_indice_da_ativa():
    lista = ListaTarefas()
    for nome in "ABC":
        lista.adicionar(nome)
    lista.selecionar(2)
    lista.remover(0)
    assert lista.tarefa_ativa().titulo == "C"


def test_limpar_concluidas_mantem_ativa():
    lista = ListaTarefas()
    for nome in "ABC":
        lista.adicionar(nome)
    lista.selecionar(2)
    lista.alternar_concluida(0)
    lista.limpar_concluidas()
    assert [t.titulo for t in lista.tarefas] == ["B", "C"]
    assert lista.tarefa_ativa().titulo == "C"


def test_previsao_de_termino():
    lista = ListaTarefas()
    lista.adicionar("A", 2)
    lista.adicionar("B", 1)          # 3 pomodoros = 75 min de foco + 2 pausas de 5
    agora = datetime(2026, 12, 14, 15, 0)
    assert lista.previsao_termino(25, 5, agora) == datetime(2026, 12, 14, 16, 25)


def test_salva_e_carrega_do_json(tmp_path):
    arquivo = tmp_path / "tarefas.json"
    lista = ListaTarefas(arquivo)
    lista.adicionar("Relatório mensal", 3)
    lista.registrar_pomodoro()

    nova = ListaTarefas(arquivo)       # simula fechar e abrir o app
    assert nova.tarefas[0].titulo == "Relatório mensal"
    assert nova.tarefas[0].feitos == 1
    assert nova.ativa == 0


def test_json_corrompido_nao_trava(tmp_path):
    arquivo = tmp_path / "tarefas.json"
    arquivo.write_text("isso não é json")
    assert ListaTarefas(arquivo).tarefas == []


def test_editar_titulo_e_estimativa_mantem_feitos():
    lista = ListaTarefas()
    lista.adicionar("Estudr Python", 2)
    lista.registrar_pomodoro()
    assert lista.editar(0, titulo="Estudar Python", estimados=4) is True
    t = lista.tarefas[0]
    assert (t.titulo, t.estimados, t.feitos) == ("Estudar Python", 4, 1)


def test_editar_com_titulo_vazio_e_recusado():
    lista = ListaTarefas()
    lista.adicionar("A")
    assert lista.editar(0, titulo="   ") is False
    assert lista.tarefas[0].titulo == "A"


def test_mover_para_cima_e_para_baixo():
    lista = ListaTarefas()
    for nome in "ABC":
        lista.adicionar(nome)
    assert lista.mover(2, -1) == 1
    assert [t.titulo for t in lista.tarefas] == ["A", "C", "B"]
    assert lista.mover(0, +1) == 1
    assert [t.titulo for t in lista.tarefas] == ["C", "A", "B"]


def test_mover_nas_pontas_nao_faz_nada():
    lista = ListaTarefas()
    for nome in "AB":
        lista.adicionar(nome)
    assert lista.mover(0, -1) == 0
    assert lista.mover(1, +1) == 1
    assert [t.titulo for t in lista.tarefas] == ["A", "B"]


def test_mover_mantem_a_mesma_tarefa_ativa():
    lista = ListaTarefas()
    for nome in "ABC":
        lista.adicionar(nome)
    lista.selecionar(0)                 # A ativa
    lista.mover(0, +1)                  # A desce
    assert lista.tarefa_ativa().titulo == "A"
    lista.mover(0, +1)                  # B desce, passando pela A
    assert lista.tarefa_ativa().titulo == "A"
