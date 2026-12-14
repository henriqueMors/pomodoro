"""
Sons de fim de fase — todos vêm dentro do app, na pasta assets/.

Qualquer arquivo .wav colocado em assets/ aparece na lista de sons
da tela de Ajustes. No Windows, tocamos com o módulo winsound (já vem
com o Python). Em outros sistemas, ou se algo der errado, usamos um
bipe simples (a função "ao_falhar", que o app passa).
"""

import re
from pathlib import Path

from core.caminhos import recurso

PASTA_SONS = recurso("assets")
SOM_PADRAO = "alarme.wav"


def sons_disponiveis(pasta=None) -> list[str]:
    """Nomes dos .wav da pasta assets, com o som padrão sempre em primeiro."""
    pasta = Path(pasta or PASTA_SONS)
    nomes = sorted(p.name for p in pasta.glob("*.wav"))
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


def tocar(arquivo, ao_falhar) -> None:
    """Toca o .wav sem travar a janela (assíncrono)."""
    try:
        import winsound   # só existe no Windows
        winsound.PlaySound(str(arquivo), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception:     # fora do Windows, ou arquivo inválido
        ao_falhar()
