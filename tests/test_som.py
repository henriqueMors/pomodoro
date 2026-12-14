"""Testes do tocador de MP3, com um MCI "de mentira" (roda em qualquer sistema)."""
from core import som


class MCIFalso:
    def __init__(self):
        self.comandos = []

    def __call__(self, comando):
        self.comandos.append(comando)
        return (0, "1500") if "status" in comando else (0, "")


class AgendaFalsa:
    def __init__(self):
        self.tarefas = []

    def __call__(self, ms, funcao):
        self.tarefas.append((ms, funcao))


def test_mp3_agenda_fechar_depois_da_duracao(monkeypatch):
    mci, agenda = MCIFalso(), AgendaFalsa()
    monkeypatch.setattr(som, "_mci", mci)
    som.tocar("assets/sound001.mp3", ao_falhar=lambda: None, agendar=agenda)

    assert any(c.startswith("play") for c in mci.comandos)
    ms, fechar = agenda.tarefas[0]
    assert ms == 1700                       # 1500 ms do som + 200 de folga
    fechar()
    assert mci.comandos[-1].startswith("close")


def test_fechar_antigo_nao_corta_o_som_novo(monkeypatch):
    mci, agenda = MCIFalso(), AgendaFalsa()
    monkeypatch.setattr(som, "_mci", mci)
    som.tocar("a.mp3", ao_falhar=lambda: None, agendar=agenda)
    som.tocar("b.mp3", ao_falhar=lambda: None, agendar=agenda)

    fechar_do_primeiro = agenda.tarefas[0][1]
    total = len(mci.comandos)
    fechar_do_primeiro()                    # chega atrasado, depois do 2º som começar
    assert len(mci.comandos) == total       # não mandou nenhum "close"


def test_sem_windows_usa_o_bipe(monkeypatch):
    def mci_quebrado(comando):
        raise AttributeError("sem windll")
    monkeypatch.setattr(som, "_mci", mci_quebrado)
    bipou = []
    som.tocar("a.mp3", ao_falhar=lambda: bipou.append(True))
    assert bipou == [True]
