"""
Lista de tarefas do Pomodoro — também sem nenhuma interface.

Cada tarefa tem uma estimativa de pomodoros. Uma delas fica "ativa":
quando um foco termina, o pomodoro é contado para ela.
Tudo é salvo num arquivo JSON, para não sumir ao fechar o app.
"""

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path


@dataclass
class Tarefa:
    titulo: str
    estimados: int = 1       # quantos pomodoros você acha que vai precisar
    feitos: int = 0          # quantos já fez
    concluida: bool = False


class ListaTarefas:
    def __init__(self, arquivo=None):
        self.tarefas: list[Tarefa] = []
        self.ativa: int | None = None          # índice da tarefa ativa
        self.arquivo = Path(arquivo) if arquivo else None
        self.carregar()

    # ---------- consultas ----------
    def tarefa_ativa(self) -> Tarefa | None:
        if self.ativa is None:
            return None
        return self.tarefas[self.ativa]

    def _primeira_pendente(self) -> int | None:
        for i, t in enumerate(self.tarefas):
            if not t.concluida:
                return i
        return None

    def totais(self) -> tuple[int, int]:
        """(pomodoros feitos, pomodoros estimados) somando todas as tarefas."""
        feitos = sum(t.feitos for t in self.tarefas)
        estimados = sum(t.estimados for t in self.tarefas)
        return feitos, estimados

    def pomodoros_restantes(self) -> int:
        return sum(max(0, t.estimados - t.feitos) for t in self.tarefas if not t.concluida)

    def previsao_termino(self, min_foco: int, min_pausa: int, agora=None) -> datetime | None:
        """Hora prevista para terminar tudo (focos + pausas curtas entre eles)."""
        n = self.pomodoros_restantes()
        if n == 0:
            return None
        agora = agora or datetime.now()
        return agora + timedelta(minutes=n * min_foco + (n - 1) * min_pausa)

    # ---------- ações ----------
    def adicionar(self, titulo: str, estimados: int = 1) -> Tarefa | None:
        titulo = titulo.strip()
        if not titulo:
            return None
        tarefa = Tarefa(titulo, max(1, int(estimados)))
        self.tarefas.append(tarefa)
        if self.ativa is None:
            self.ativa = len(self.tarefas) - 1
        self.salvar()
        return tarefa

    def remover(self, i: int) -> None:
        del self.tarefas[i]
        if self.ativa == i:
            self.ativa = self._primeira_pendente()
        elif self.ativa is not None and self.ativa > i:
            self.ativa -= 1          # a lista "andou" uma posição
        self.salvar()

    def editar(self, i: int, titulo: str | None = None, estimados: int | None = None) -> bool:
        """Muda o título e/ou a estimativa. Título vazio é recusado (devolve False)."""
        tarefa = self.tarefas[i]
        if titulo is not None:
            titulo = titulo.strip()
            if not titulo:
                return False
            tarefa.titulo = titulo
        if estimados is not None:
            tarefa.estimados = max(1, int(estimados))
        self.salvar()
        return True

    def mover(self, i: int, passo: int) -> int:
        """Move a tarefa i para cima (passo=-1) ou para baixo (passo=+1).

        Devolve a nova posição. Nas pontas da lista, não faz nada.
        """
        j = i + passo
        if not 0 <= j < len(self.tarefas):
            return i
        self.tarefas[i], self.tarefas[j] = self.tarefas[j], self.tarefas[i]
        # a tarefa ativa tem que continuar sendo a mesma, mesmo mudando de lugar
        if self.ativa == i:
            self.ativa = j
        elif self.ativa == j:
            self.ativa = i
        self.salvar()
        return j

    def selecionar(self, i: int) -> None:
        self.ativa = i
        self.salvar()

    def alternar_concluida(self, i: int) -> None:
        tarefa = self.tarefas[i]
        tarefa.concluida = not tarefa.concluida
        if tarefa.concluida and self.ativa == i:
            self.ativa = self._primeira_pendente()
        self.salvar()

    def registrar_pomodoro(self) -> None:
        """Chamar quando um foco termina."""
        tarefa = self.tarefa_ativa()
        if tarefa:
            tarefa.feitos += 1
            self.salvar()

    def limpar_concluidas(self) -> None:
        ativa = self.tarefa_ativa()
        self.tarefas = [t for t in self.tarefas if not t.concluida]
        # procura a tarefa ativa na lista nova (comparando o objeto, com "is")
        self.ativa = next((i for i, t in enumerate(self.tarefas) if t is ativa),
                          self._primeira_pendente())
        self.salvar()

    # ---------- arquivo JSON ----------
    def salvar(self) -> None:
        if not self.arquivo:
            return
        dados = {"ativa": self.ativa, "tarefas": [asdict(t) for t in self.tarefas]}
        self.arquivo.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    def carregar(self) -> None:
        if not self.arquivo or not self.arquivo.exists():
            return
        try:
            dados = json.loads(self.arquivo.read_text(encoding="utf-8"))
            self.tarefas = [Tarefa(**t) for t in dados["tarefas"]]
            self.ativa = dados.get("ativa")
            if self.ativa is not None and not 0 <= self.ativa < len(self.tarefas):
                self.ativa = self._primeira_pendente()
        except (json.JSONDecodeError, KeyError, TypeError):
            # arquivo corrompido: começa com a lista vazia em vez de travar
            self.tarefas, self.ativa = [], None
