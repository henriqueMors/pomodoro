"""
Sons de fim de fase — todos vêm dentro do app, na pasta assets/.

Qualquer arquivo .wav ou .mp3 colocado em assets/ aparece na lista de
sons da tela de Ajustes. No Windows:
  - .wav  -> winsound (nativo do Python, estável para WAV)
  - .mp3  -> MCI, o tocador de mídia embutido no Windows (via ctypes).
             Depois que o som termina, FECHAMOS o MCI: se ele fica aberto,
             alguns drivers repetem o último pedaço do áudio ("picota").
Em outros sistemas, ou se algo der errado, usamos um bipe simples
(a função "ao_falhar", que o app passa).
"""

import re
from pathlib import Path

from core.caminhos import recurso

PASTA_SONS = recurso("assets")
SOM_PADRAO = "alarme.wav"
FORMATOS = {".wav", ".mp3"}
_ALIAS = "pomodoro_som"      # nome interno que o MCI usa para o som aberto


def sons_disponiveis(pasta=None) -> list[str]:
    """Nomes dos .wav/.mp3 da pasta assets, com o som padrão sempre em primeiro."""
    pasta = Path(pasta or PASTA_SONS)
    nomes = sorted(p.name for p in pasta.iterdir()
                   if p.is_file() and p.suffix.lower() in FORMATOS)   # .MP3 também vale
    if SOM_PADRAO in nomes:
        nomes.remove(SOM_PADRAO)
        nomes.insert(0, SOM_PADRAO)
    return nomes


def nome_amigavel(arquivo: str) -> str:
    """'alarme.wav' -> 'Alarme (padrão)'   |   'sound003.wav' -> 'Som 3'"""
    if arquivo == SOM_PADRAO:
        return "Alarme (padrão)"
    nome = Path(arquivo).stem
    numero = re.fullmatch(r"sound(\d+)", nome, re.IGNORECASE)
    if numero:
        return f"Som {int(numero.group(1))}"
    return nome.replace("_", " ").capitalize()


def caminho_do_som(arquivo: str, pasta=None) -> Path:
    """Caminho completo do som escolhido; se não existir, o padrão."""
    pasta = Path(pasta or PASTA_SONS)
    caminho = pasta / (arquivo or SOM_PADRAO)
    return caminho if caminho.exists() else pasta / SOM_PADRAO


def eh_som(nome) -> bool:
    return isinstance(nome, str) and Path(nome).suffix.lower() in FORMATOS


def _mci(comando: str) -> tuple[int, str]:
    """Manda um comando de texto para o tocador do Windows.

    Devolve (código, resposta). Código 0 = deu certo.
    """
    import ctypes
    resposta = ctypes.create_unicode_buffer(64)
    codigo = ctypes.windll.winmm.mciSendStringW(comando, resposta, 64, 0)
    return codigo, resposta.value


_sessao = 0   # muda a cada som tocado; evita que um "fechar" antigo corte o som novo


def parar() -> None:
    """Para qualquer som que esteja tocando."""
    try:
        import winsound
        winsound.PlaySound(None, 0)
    except Exception:
        pass
    try:
        _mci(f"close {_ALIAS}")
    except Exception:
        pass


def _tocar_mp3(arquivo, agendar) -> None:
    global _sessao
    _sessao += 1
    minha_sessao = _sessao

    if _mci(f'open "{arquivo}" type mpegvideo alias {_ALIAS}')[0] != 0:
        raise OSError("não consegui abrir o som")
    _mci(f"set {_ALIAS} time format milliseconds")
    _, duracao = _mci(f"status {_ALIAS} length")
    if _mci(f"play {_ALIAS}")[0] != 0:
        raise OSError("não consegui tocar o som")

    def fechar_se_ainda_for_o_mesmo():
        if _sessao == minha_sessao:          # se outro som começou, não mexe
            _mci(f"close {_ALIAS}")

    if agendar and duracao.isdigit():
        agendar(int(duracao) + 200, fechar_se_ainda_for_o_mesmo)


def tocar(arquivo, ao_falhar, agendar=None) -> None:
    """Toca o som sem travar a janela.

    agendar: função (milissegundos, função) para fechar o MP3 quando ele
             terminar — no Tkinter, é o próprio janela.after.
    """
    arquivo = Path(arquivo)
    try:
        parar()                                   # corta o som anterior
        if arquivo.suffix.lower() == ".wav":
            import winsound                       # só existe no Windows
            winsound.PlaySound(str(arquivo), winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            _tocar_mp3(arquivo, agendar)
    except Exception:     # fora do Windows, ou arquivo com problema
        ao_falhar()
