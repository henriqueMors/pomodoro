"""Testes do histórico (banco SQLite na memória)."""
from datetime import date, datetime

from core.historico import (Historico, formatar_minutos, inicio_da_semana,
                            rotulo_semana)


def em(dia, hora=10):
    return datetime(2026, 12, dia, hora, 0)


def test_registrar_e_contar_no_dia():
    h = Historico()
    h.registrar_foco(25, "Estudar", agora=em(14))
    h.registrar_foco(25, "Estudar", agora=em(14, 11))
    h.registrar_foco(25, None, agora=em(13))
    assert h.pomodoros_do_dia(date(2026, 12, 14)) == 2


def test_por_dia_traz_os_7_dias_mesmo_vazios():
    h = Historico()
    h.registrar_foco(25, "A", agora=em(8))     # segunda
    h.registrar_foco(50, "A", agora=em(8, 15))
    h.registrar_foco(25, "B", agora=em(10))    # quarta
    semana = h.por_dia(date(2026, 12, 8))
    assert [d["rotulo"] for d in semana] == ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    assert [d["pomodoros"] for d in semana] == [2, 0, 1, 0, 0, 0, 0]
    assert semana[0]["minutos"] == 75


def test_semana_nao_mistura_com_a_anterior():
    h = Historico()
    h.registrar_foco(25, "A", agora=em(7))     # domingo da semana anterior
    assert sum(d["pomodoros"] for d in h.por_dia(date(2026, 12, 8))) == 0


def test_por_tarefa_ordena_pela_mais_usada():
    h = Historico()
    for _ in range(3):
        h.registrar_foco(25, "Relatório", agora=em(9))
    h.registrar_foco(25, "E-mails", agora=em(9))
    h.registrar_foco(25, "", agora=em(9))
    resultado = h.por_tarefa(date(2026, 12, 8), date(2026, 12, 14))
    assert resultado[0]["tarefa"] == "Relatório"
    assert {r["tarefa"] for r in resultado[1:]} == {"E-mails", "(sem tarefa)"}
    assert resultado[0]["pomodoros"] == 3 and resultado[0]["minutos"] == 75


def test_sequencia_de_dias():
    h = Historico()
    for dia in (10, 11, 12, 14):               # 13 ficou sem foco
        h.registrar_foco(25, "A", agora=em(dia))
    assert h.sequencia(date(2026, 12, 14)) == 1
    assert h.sequencia(date(2026, 12, 12)) == 3


def test_sequencia_nao_quebra_se_hoje_ainda_nao_teve_foco():
    h = Historico()
    for dia in (12, 13):
        h.registrar_foco(25, "A", agora=em(dia))
    assert h.sequencia(date(2026, 12, 14)) == 2


def test_banco_em_arquivo_guarda_entre_aberturas(tmp_path):
    arquivo = tmp_path / "historico.db"
    Historico(arquivo).registrar_foco(25, "A", agora=em(14))
    assert Historico(arquivo).pomodoros_do_dia(date(2026, 12, 14)) == 1


def test_ajudantes_de_formatacao():
    assert inicio_da_semana(date(2026, 12, 14)) == date(2026, 12, 14)   # segunda
    assert inicio_da_semana(date(2026, 12, 20)) == date(2026, 12, 14)   # domingo
    assert formatar_minutos(45) == "45min"
    assert formatar_minutos(120) == "2h"
    assert formatar_minutos(135) == "2h15"
    assert rotulo_semana(date(2026, 12, 14)) == "14–20 dez"
    assert rotulo_semana(date(2026, 12, 28)) == "28 dez – 3 jan"
