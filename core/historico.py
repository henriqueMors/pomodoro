"""
Histórico de focos concluídos, num banco SQLite (historico.db).

O SQLite já vem com o Python (módulo sqlite3): é um banco de dados
inteiro dentro de um único arquivo, sem servidor. As consultas são SQL
normal — SELECT, WHERE, GROUP BY, COUNT, SUM — igual ao MySQL.
"""

import sqlite3
from datetime import date, datetime, timedelta

CRIAR_TABELA = """
CREATE TABLE IF NOT EXISTS sessoes (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    dia      TEXT    NOT NULL,   -- 'AAAA-MM-DD' (facilita o GROUP BY)
    inicio   TEXT    NOT NULL,   -- 'AAAA-MM-DD HH:MM:SS'
    fim      TEXT    NOT NULL,
    minutos  INTEGER NOT NULL,
    tarefa   TEXT                -- título da tarefa na hora (pode ser vazio)
)
"""

DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


class Historico:
    def __init__(self, arquivo=":memory:"):
        """arquivo=':memory:' cria um banco só na memória (usado nos testes)."""
        self.con = sqlite3.connect(str(arquivo))
        self.con.execute(CRIAR_TABELA)
        self.con.commit()

    # ---------- gravar ----------
    def registrar_foco(self, minutos: int, tarefa: str | None = None, agora=None) -> None:
        """Chamar quando um foco termina (não quando é pulado)."""
        fim = agora or datetime.now()
        inicio = fim - timedelta(minutes=minutos)
        self.con.execute(
            "INSERT INTO sessoes (dia, inicio, fim, minutos, tarefa) VALUES (?, ?, ?, ?, ?)",
            (fim.date().isoformat(), f"{inicio:%Y-%m-%d %H:%M:%S}",
             f"{fim:%Y-%m-%d %H:%M:%S}", minutos, tarefa),
        )
        self.con.commit()

    # ---------- consultas ----------
    def pomodoros_do_dia(self, dia: date) -> int:
        linha = self.con.execute("SELECT COUNT(*) FROM sessoes WHERE dia = ?",
                                 (dia.isoformat(),)).fetchone()
        return linha[0]

    def por_dia(self, inicio_semana: date) -> list[dict]:
        """Os 7 dias da semana, mesmo os que não tiveram nenhum foco."""
        fim_semana = inicio_semana + timedelta(days=6)
        linhas = self.con.execute(
            """SELECT dia, COUNT(*), SUM(minutos)
               FROM sessoes
               WHERE dia BETWEEN ? AND ?
               GROUP BY dia""",
            (inicio_semana.isoformat(), fim_semana.isoformat()),
        ).fetchall()
        achados = {dia: (qtd, minutos) for dia, qtd, minutos in linhas}

        semana = []
        for i in range(7):
            dia = inicio_semana + timedelta(days=i)
            qtd, minutos = achados.get(dia.isoformat(), (0, 0))
            semana.append({"dia": dia, "rotulo": DIAS_SEMANA[i],
                           "pomodoros": qtd, "minutos": minutos})
        return semana

    def por_tarefa(self, inicio: date, fim: date, limite: int = 5) -> list[dict]:
        """Tarefas que mais consumiram pomodoros no período."""
        linhas = self.con.execute(
            """SELECT COALESCE(NULLIF(tarefa, ''), '(sem tarefa)'), COUNT(*), SUM(minutos)
               FROM sessoes
               WHERE dia BETWEEN ? AND ?
               GROUP BY 1
               ORDER BY 2 DESC, 3 DESC
               LIMIT ?""",
            (inicio.isoformat(), fim.isoformat(), limite),
        ).fetchall()
        return [{"tarefa": t, "pomodoros": q, "minutos": m} for t, q, m in linhas]

    def sequencia(self, hoje: date) -> int:
        """Quantos dias seguidos com pelo menos 1 foco, terminando hoje.

        Se hoje ainda não teve foco, conta até ontem (a sequência não "quebra"
        só porque o dia ainda não acabou).
        """
        dias = {d for (d,) in self.con.execute("SELECT DISTINCT dia FROM sessoes")}
        atual = hoje if hoje.isoformat() in dias else hoje - timedelta(days=1)
        contador = 0
        while atual.isoformat() in dias:
            contador += 1
            atual -= timedelta(days=1)
        return contador


# ---------- ajudantes de formatação ----------
def inicio_da_semana(dia: date) -> date:
    """A segunda-feira da semana do dia."""
    return dia - timedelta(days=dia.weekday())


def formatar_minutos(minutos: int) -> str:
    """135 -> '2h15'   |   45 -> '45min'   |   120 -> '2h'"""
    horas, resto = divmod(int(minutos or 0), 60)
    if horas == 0:
        return f"{resto}min"
    return f"{horas}h{resto:02d}" if resto else f"{horas}h"


def rotulo_semana(inicio: date) -> str:
    """'8–14 dez'  ou  '29 dez – 4 jan' quando vira o mês."""
    fim = inicio + timedelta(days=6)
    if inicio.month == fim.month:
        return f"{inicio.day}–{fim.day} {MESES[fim.month - 1]}"
    return f"{inicio.day} {MESES[inicio.month - 1]} – {fim.day} {MESES[fim.month - 1]}"
