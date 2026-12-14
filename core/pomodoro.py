"""
Lógica do Pomodoro — sem nenhuma interface.

Esta classe não sabe nada de Tkinter, Streamlit ou botões. Ela só cuida
das regras: quanto tempo falta, qual é a próxima fase e quantos pomodoros
foram feitos. Assim a mesma lógica serve para qualquer tela (e é fácil de testar).
"""

import time

FOCO = "foco"
PAUSA_CURTA = "pausa_curta"
PAUSA_LONGA = "pausa_longa"

ROTULOS = {
    FOCO: "Foco",
    PAUSA_CURTA: "Pausa curta",
    PAUSA_LONGA: "Pausa longa",
}


class Pomodoro:
    def __init__(self, foco=25, pausa_curta=5, pausa_longa=15, ciclos_ate_longa=4,
                 relogio=time.monotonic):
        # durações em segundos
        self.duracoes = {
            FOCO: foco * 60,
            PAUSA_CURTA: pausa_curta * 60,
            PAUSA_LONGA: pausa_longa * 60,
        }
        self.ciclos_ate_longa = ciclos_ate_longa
        self._relogio = relogio      # função que devolve "agora" (trocável nos testes)

        self.modo = FOCO
        self.rodando = False
        self.pomodoros = 0
        self._fim = None             # momento em que a fase acaba
        self._restante = None        # segundos guardados ao pausar

    # ---------- consultas ----------
    def duracao(self) -> int:
        return self.duracoes[self.modo]

    def segundos_restantes(self) -> int:
        if self.rodando:
            return max(0, round(self._fim - self._relogio()))
        if self._restante is not None:
            return self._restante
        return self.duracao()

    def progresso(self) -> float:
        """De 0.0 (começou) a 1.0 (terminou)."""
        valor = 1 - self.segundos_restantes() / self.duracao()
        return max(0.0, min(1.0, valor))      # nunca sai da faixa 0–1

    def texto(self) -> str:
        """Tempo formatado: 125 -> '02:05'."""
        m, s = divmod(self.segundos_restantes(), 60)
        return f"{m:02d}:{s:02d}"

    def proximo_modo(self) -> str:
        if self.modo == FOCO:
            if self.pomodoros > 0 and self.pomodoros % self.ciclos_ate_longa == 0:
                return PAUSA_LONGA
            return PAUSA_CURTA
        return FOCO

    # ---------- configuração ----------
    def aplicar_config(self, foco, pausa_curta, pausa_longa, ciclos_ate_longa) -> None:
        """Troca os tempos. Se a fase está parada no início, o relógio já mostra o tempo novo."""
        self.duracoes = {
            FOCO: foco * 60,
            PAUSA_CURTA: pausa_curta * 60,
            PAUSA_LONGA: pausa_longa * 60,
        }
        self.ciclos_ate_longa = ciclos_ate_longa
        # se estava pausado com mais tempo do que a nova duração, corta
        if self._restante is not None:
            self._restante = min(self._restante, self.duracao())

    # ---------- ações ----------
    def iniciar(self) -> None:
        if not self.rodando:
            self._fim = self._relogio() + self.segundos_restantes()
            self.rodando = True

    def pausar(self) -> None:
        if self.rodando:
            self._restante = self.segundos_restantes()
            self.rodando = False

    def alternar(self) -> None:
        """Iniciar se parado, pausar se rodando (um botão só)."""
        self.pausar() if self.rodando else self.iniciar()

    def resetar(self) -> None:
        self.rodando = False
        self._fim = None
        self._restante = None

    def avancar(self, concluiu: bool = True) -> None:
        if self.modo == FOCO and concluiu:
            self.pomodoros += 1
        self.modo = self.proximo_modo()
        self.resetar()

    def verificar_fim(self) -> bool:
        """Chamar a cada segundo. Se a fase acabou, avança e devolve True."""
        if self.rodando and self.segundos_restantes() == 0:
            self.avancar(concluiu=True)
            return True
        return False
