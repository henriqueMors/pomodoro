"""
Som de fim de fase.

No Windows usamos o módulo winsound (já vem com o Python) e ele toca
arquivos .wav. Em outros sistemas, ou se algo der errado, usamos um
bipe simples (a função "ao_falhar", que o app passa).
"""

import shutil
import wave
from pathlib import Path

from core.caminhos import pasta_dados, recurso

SOM_PADRAO = recurso("assets/alarme.wav")


def caminho_do_som(som_arquivo: str) -> Path:
    """O som escolhido pelo usuário, ou o padrão se não houver/ tiver sumido."""
    if som_arquivo and Path(som_arquivo).exists():
        return Path(som_arquivo)
    return SOM_PADRAO


def eh_wav_valido(arquivo) -> bool:
    try:
        with wave.open(str(arquivo), "rb") as w:
            return w.getnframes() > 0
    except (wave.Error, EOFError, OSError):
        return False


def importar(origem, pasta_destino=None) -> Path:
    """Copia um .wav para a pasta de dados do app e devolve o novo caminho.

    Copiamos para o som continuar funcionando mesmo se o arquivo
    original for movido ou apagado.
    """
    origem = Path(origem)
    if not eh_wav_valido(origem):
        raise ValueError("O arquivo não é um .wav válido.")
    destino = Path(pasta_destino or pasta_dados() / "sons")
    destino.mkdir(parents=True, exist_ok=True)
    copia = destino / origem.name
    if origem.resolve() != copia.resolve():
        shutil.copyfile(origem, copia)
    return copia


def tocar(arquivo, ao_falhar) -> None:
    """Toca o .wav sem travar a janela (assíncrono)."""
    try:
        import winsound   # só existe no Windows
        winsound.PlaySound(str(arquivo), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception:     # fora do Windows, ou arquivo inválido
        ao_falhar()
