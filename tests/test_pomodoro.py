"""Testes da lógica (sem abrir janela).  Rode com:  pytest"""
from core.pomodoro import FOCO, PAUSA_CURTA, PAUSA_LONGA, Pomodoro


class RelogioFalso:
    """Relógio que só anda quando a gente manda."""
    def __init__(self):
        self.agora = 0.0

    def __call__(self):
        return self.agora


def criar():
    relogio = RelogioFalso()
    return Pomodoro(relogio=relogio), relogio


def test_comeca_em_foco_com_25_minutos():
    p, _ = criar()
    assert p.modo == FOCO
    assert p.texto() == "25:00"


def test_tempo_corre_e_pausa_congela():
    p, relogio = criar()
    p.iniciar()
    relogio.agora += 65
    assert p.texto() == "23:55"
    p.pausar()
    relogio.agora += 100          # pausado: não pode mudar
    assert p.texto() == "23:55"


def test_fim_do_foco_vai_para_pausa_curta():
    p, relogio = criar()
    p.iniciar()
    relogio.agora += 25 * 60
    assert p.verificar_fim() is True
    assert p.modo == PAUSA_CURTA
    assert p.pomodoros == 1


def test_pular_nao_conta_pomodoro():
    p, _ = criar()
    p.avancar(concluiu=False)
    assert p.modo == PAUSA_CURTA
    assert p.pomodoros == 0


def test_pausa_longa_depois_de_4_focos():
    p, _ = criar()
    p.pomodoros = 3
    p.avancar(concluiu=True)
    assert p.pomodoros == 4
    assert p.modo == PAUSA_LONGA
