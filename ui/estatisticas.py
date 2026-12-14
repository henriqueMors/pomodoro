"""Janela de estatísticas: gráfico da semana, totais, sequência e tarefas."""

import tkinter as tk
from datetime import date, timedelta

from core.historico import formatar_minutos, inicio_da_semana, rotulo_semana
from ui.componentes import link
from ui.tema import APAGADO, FONTE, TEXTO

LARGURA_GRAFICO = 300
ALTURA_GRAFICO = 150


def misturar(cor1: str, cor2: str, t: float) -> str:
    """Mistura duas cores '#rrggbb' (t=0 -> cor1, t=1 -> cor2)."""
    a = [int(cor1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(cor2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


class JanelaEstatisticas(tk.Toplevel):
    def __init__(self, pai, historico, paleta):
        super().__init__(pai, bg=paleta.fundo, padx=16, pady=12)
        self.historico = historico
        self.paleta = paleta
        self.hoje = date.today()
        self.semana = inicio_da_semana(self.hoje)

        self.title("Estatísticas")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.transient(pai)
        self.bind("<Escape>", lambda e: self.destroy())

        self._montar()
        self.desenhar()

    # ---------- montagem ----------
    def _lbl(self, pai, texto="", tamanho=10, estilo="normal", cor=TEXTO, **opcoes):
        return tk.Label(pai, text=texto, font=(FONTE, tamanho, estilo), fg=cor,
                        bg=self.paleta.fundo, **opcoes)

    def _montar(self):
        # navegação entre semanas
        nav = tk.Frame(self, bg=self.paleta.fundo)
        nav.pack(fill="x")
        self.btn_anterior = self._lbl(nav, "◀", 11, cursor="hand2")
        self.btn_anterior.pack(side="left")
        self.btn_anterior.bind("<Button-1>", lambda e: self.mudar_semana(-1))
        self.btn_proxima = self._lbl(nav, "▶", 11, cursor="hand2")
        self.btn_proxima.pack(side="right")
        self.btn_proxima.bind("<Button-1>", lambda e: self.mudar_semana(+1))
        self.lbl_semana = self._lbl(nav, tamanho=11, estilo="bold", cor=self.paleta.destaque)
        self.lbl_semana.pack()

        # três "cartões" com números
        cartoes = tk.Frame(self, bg=self.paleta.fundo)
        cartoes.pack(fill="x", pady=(10, 6))
        self.cartoes = {}
        for coluna, (chave, titulo) in enumerate((("total", "na semana"),
                                                  ("media", "média/dia"),
                                                  ("sequencia", "sequência"))):
            caixa = tk.Frame(cartoes, bg=self.paleta.linha, padx=6, pady=6)
            caixa.grid(row=0, column=coluna, sticky="nsew", padx=3)
            valor = tk.Label(caixa, font=(FONTE, 14, "bold"), fg=TEXTO, bg=self.paleta.linha)
            valor.pack()
            detalhe = tk.Label(caixa, font=(FONTE, 8), fg=APAGADO, bg=self.paleta.linha)
            detalhe.pack()
            tk.Label(caixa, text=titulo, font=(FONTE, 8), fg=APAGADO, bg=self.paleta.linha).pack()
            self.cartoes[chave] = (valor, detalhe)
            cartoes.columnconfigure(coluna, weight=1, uniform="cartao")

        # gráfico de barras
        self.grafico = tk.Canvas(self, width=LARGURA_GRAFICO, height=ALTURA_GRAFICO,
                                 bg=self.paleta.fundo, highlightthickness=0)
        self.grafico.pack(pady=(6, 4))

        # tarefas
        self._lbl(self, "ONDE FOI O TEMPO", 9, "bold", self.paleta.destaque).pack(anchor="w", pady=(8, 4))
        self.frame_tarefas = tk.Frame(self, bg=self.paleta.fundo)
        self.frame_tarefas.pack(fill="x")

        fechar = link(self, "fechar", self.destroy, tamanho=9)
        fechar.configure(bg=self.paleta.fundo)
        fechar.pack(anchor="e", pady=(10, 0))

    # ---------- ações ----------
    def mudar_semana(self, passo):
        nova = self.semana + timedelta(weeks=passo)
        if nova > inicio_da_semana(self.hoje):
            return                                  # não existe semana no futuro
        self.semana = nova
        self.desenhar()

    # ---------- desenho ----------
    def desenhar(self):
        dias = self.historico.por_dia(self.semana)
        fim_semana = self.semana + timedelta(days=6)
        eh_atual = self.semana == inicio_da_semana(self.hoje)

        self.lbl_semana.configure(text=("Esta semana · " if eh_atual else "") + rotulo_semana(self.semana))
        self.btn_proxima.configure(fg=self.paleta.fundo if eh_atual else TEXTO,
                                   cursor="" if eh_atual else "hand2")

        # cartões
        total_pomos = sum(d["pomodoros"] for d in dias)
        total_min = sum(d["minutos"] for d in dias)
        # média: na semana atual, divide só pelos dias que já passaram
        dias_contados = (self.hoje - self.semana).days + 1 if eh_atual else 7
        media_min = total_min / dias_contados
        media_pomos = total_pomos / dias_contados
        seq = self.historico.sequencia(self.hoje)

        self._cartao("total", formatar_minutos(total_min), f"{total_pomos} 🍅")
        self._cartao("media", formatar_minutos(round(media_min)), f"{media_pomos:.1f} 🍅")
        self._cartao("sequencia", f"{seq}", "dia" if seq == 1 else "dias")

        self._desenhar_grafico(dias)
        self._desenhar_tarefas(self.historico.por_tarefa(self.semana, fim_semana))

    def _cartao(self, chave, valor, detalhe):
        lbl_valor, lbl_detalhe = self.cartoes[chave]
        lbl_valor.configure(text=valor)
        lbl_detalhe.configure(text=detalhe)

    def _desenhar_grafico(self, dias):
        c = self.grafico
        c.delete("all")
        topo, base = 18, ALTURA_GRAFICO - 22        # espaço para números e dias
        largura_coluna = LARGURA_GRAFICO / 7
        largura_barra = largura_coluna * 0.55
        maior = max([d["pomodoros"] for d in dias] + [1])
        cor_outros = misturar(self.paleta.destaque, self.paleta.fundo, 0.45)

        c.create_line(0, base, LARGURA_GRAFICO, base, fill=misturar(TEXTO, self.paleta.fundo, 0.75))
        for i, d in enumerate(dias):
            centro = largura_coluna * i + largura_coluna / 2
            eh_hoje = d["dia"] == self.hoje
            altura = (base - topo) * d["pomodoros"] / maior
            if d["pomodoros"]:
                c.create_rectangle(centro - largura_barra / 2, base - altura,
                                   centro + largura_barra / 2, base,
                                   fill=self.paleta.destaque if eh_hoje else cor_outros, width=0)
                c.create_text(centro, base - altura - 8, text=str(d["pomodoros"]),
                              fill=TEXTO, font=(FONTE, 9, "bold"))
            c.create_text(centro, base + 11, text=d["rotulo"],
                          fill=TEXTO if eh_hoje else APAGADO,
                          font=(FONTE, 9, "bold" if eh_hoje else "normal"))

        if not any(d["pomodoros"] for d in dias):
            c.create_text(LARGURA_GRAFICO / 2, (topo + base) / 2,
                          text="Nenhum foco concluído nesta semana", fill=APAGADO, font=(FONTE, 9))

    def _desenhar_tarefas(self, tarefas):
        for filho in self.frame_tarefas.winfo_children():
            filho.destroy()
        if not tarefas:
            self._lbl(self.frame_tarefas, "—", 9, cor=APAGADO).pack(anchor="w")
            return

        maior = tarefas[0]["pomodoros"]
        for t in tarefas:
            linha = tk.Frame(self.frame_tarefas, bg=self.paleta.fundo)
            linha.pack(fill="x", pady=2)
            titulo = t["tarefa"] if len(t["tarefa"]) <= 28 else t["tarefa"][:27] + "…"
            self._lbl(linha, titulo, 9, anchor="w").pack(side="left")
            self._lbl(linha, f"{t['pomodoros']} 🍅 · {formatar_minutos(t['minutos'])}", 9,
                      cor=APAGADO).pack(side="right")
            # barrinha proporcional embaixo do nome
            barra = tk.Canvas(self.frame_tarefas, height=4, width=LARGURA_GRAFICO,
                              bg=self.paleta.fundo, highlightthickness=0)
            barra.pack(fill="x")
            barra.create_rectangle(0, 0, LARGURA_GRAFICO * t["pomodoros"] / maior, 4,
                                   fill=self.paleta.destaque, width=0)
