"""Cores, fontes e medidas do app. Para mudar o visual, mexa só aqui."""

from dataclasses import dataclass

from core.pomodoro import FOCO, PAUSA_CURTA, PAUSA_LONGA


@dataclass(frozen=True)
class Paleta:
    fundo: str       # fundo da janela
    destaque: str    # botões, título da fase, barra de progresso
    linha: str       # fundo das linhas da lista de tarefas


PALETAS = {
    FOCO: Paleta("#2b1d1d", "#e85d5d", "#3a2828"),
    PAUSA_CURTA: Paleta("#1c2b22", "#4fc28a", "#26392e"),
    PAUSA_LONGA: Paleta("#1b2433", "#5b9bf0", "#253145"),
}

TEXTO = "#f2f2f2"
APAGADO = "#9a9a9a"
FONTE = "Segoe UI"
LARGURA = 300
