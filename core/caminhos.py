"""
Onde ficam os arquivos do app — funciona tanto rodando o .py quanto no .exe.

Rodando com "python app.py": tudo fica na pasta do projeto.
Rodando o .exe (PyInstaller): o código é extraído numa pasta temporária
que é apagada ao fechar. Por isso os DADOS vão para a pasta do usuário
(%APPDATA%\\PomodoroFocus) e os RECURSOS (ícone) são lidos de sys._MEIPASS.
"""

import os
import sys
from pathlib import Path

NOME_APP = "PomodoroFocus"
EMPACOTADO = getattr(sys, "frozen", False)     # True quando roda como .exe
RAIZ_PROJETO = Path(__file__).resolve().parent.parent


def pasta_dados() -> Path:
    """Pasta onde salvamos tarefas.json (criada se não existir)."""
    if EMPACOTADO:
        base = Path(os.environ.get("APPDATA", Path.home())) / NOME_APP
    else:
        base = RAIZ_PROJETO
    base.mkdir(parents=True, exist_ok=True)
    return base


def recurso(caminho_relativo: str) -> Path:
    """Arquivo que vai junto com o app (ex.: 'assets/pomodoro.ico')."""
    base = Path(getattr(sys, "_MEIPASS", RAIZ_PROJETO))
    return base / caminho_relativo
