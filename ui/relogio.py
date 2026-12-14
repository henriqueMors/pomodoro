"""Painel de cima: fase, tempo, barra de progresso, botões e tarefa ativa."""

import tkinter as tk

from core.pomodoro import ROTULOS
from ui.componentes import Painel, botao, link
from ui.tema import APAGADO, FONTE, LARGURA, TEXTO

LARGURA_BARRA = 240


class PainelRelogio(Painel):
    def __init__(self, pai, ao_play, ao_reset, ao_pular, ao_fixar, ao_alternar_tarefas):
        super().__init__(pai, width=LARGURA)

        self.lbl_modo = self.fundo(tk.Label(self, font=(FONTE, 13, "bold")))
        self.lbl_modo.pack(pady=(14, 0))

        self.lbl_tempo = self.fundo(tk.Label(self, font=(FONTE, 44, "bold"), fg=TEXTO))
        self.lbl_tempo.pack()

        self.barra = self.fundo(tk.Canvas(self, width=LARGURA_BARRA, height=6, highlightthickness=0))
        self.barra.pack(pady=(0, 12))

        # botões
        linha_botoes = self.fundo(tk.Frame(self))
        linha_botoes.pack()
        self.btn_play = botao(linha_botoes, "▶  Iniciar", ao_play, largura=10)
        self.btn_reset = botao(linha_botoes, "⟲", ao_reset)
        self.btn_pular = botao(linha_botoes, "⏭", ao_pular)
        self.botoes = (self.btn_play, self.btn_reset, self.btn_pular)
        for b in self.botoes:
            b.pack(side="left", padx=4, ipady=3)

        # tarefa ativa
        self.lbl_ativa = self.fundo(tk.Label(self, font=(FONTE, 10), wraplength=LARGURA - 30))
        self.lbl_ativa.pack(pady=(12, 0))

        # rodapé
        self.lbl_contador = self.fundo(tk.Label(self, font=(FONTE, 9), fg=TEXTO))
        self.lbl_contador.pack(pady=(6, 0))

        opcoes = self.fundo(tk.Frame(self))
        opcoes.pack(pady=(0, 8))
        self.fixo = tk.BooleanVar(value=True)
        self.chk_topo = self.fundo(tk.Checkbutton(
            opcoes, text="Fixar no topo", variable=self.fixo,
            command=lambda: ao_fixar(self.fixo.get()),
            font=(FONTE, 8), bd=0, highlightthickness=0, fg=TEXTO, activeforeground=TEXTO,
        ))
        self.chk_topo.pack(side="left", padx=6)
        self.lnk_tarefas = self.fundo(link(opcoes, "☰ Tarefas ▴", ao_alternar_tarefas, cor=TEXTO))
        self.lnk_tarefas.pack(side="left", padx=6)

    def mostrar_seta_tarefas(self, aberto: bool) -> None:
        self.lnk_tarefas.configure(text="☰ Tarefas ▴" if aberto else "☰ Tarefas ▾")

    def atualizar(self, pomodoro, tarefa_ativa, paleta) -> None:
        """Redesenha tudo com o estado atual (chamado a cada segundo)."""
        self.pintar_fundo(paleta.fundo)
        self.chk_topo.configure(selectcolor=paleta.fundo, activebackground=paleta.fundo)

        self.lbl_modo.configure(text=ROTULOS[pomodoro.modo].upper(), fg=paleta.destaque)
        self.lbl_tempo.configure(text=pomodoro.texto())
        self.lbl_contador.configure(text=f"🍅 {pomodoro.pomodoros} pomodoro(s) concluído(s)")

        self.btn_play.configure(text="⏸  Pausar" if pomodoro.rodando else "▶  Iniciar")
        for b in self.botoes:
            b.configure(bg=paleta.destaque, activebackground=paleta.destaque)

        self.barra.delete("all")
        self.barra.create_rectangle(0, 0, LARGURA_BARRA, 6, fill="#444", width=0)
        self.barra.create_rectangle(0, 0, LARGURA_BARRA * pomodoro.progresso(), 6,
                                    fill=paleta.destaque, width=0)

        if tarefa_ativa:
            self.lbl_ativa.configure(text=f"🎯 {tarefa_ativa.titulo}", fg=TEXTO)
        else:
            self.lbl_ativa.configure(text="Nenhuma tarefa selecionada", fg=APAGADO)
