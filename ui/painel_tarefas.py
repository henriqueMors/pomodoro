"""Painel de baixo: lista de tarefas, campo para adicionar e resumo."""

import tkinter as tk

from ui.componentes import Painel, botao, link, mudar
from ui.tema import APAGADO, FONTE, TEXTO


class PainelTarefas(Painel):
    def __init__(self, pai, lista, ao_mudar):
        """
        lista:    objeto ListaTarefas (a lógica)
        ao_mudar: função chamada depois de qualquer mudança na lista
        """
        super().__init__(pai, padx=12)
        self.lista = lista
        self.ao_mudar = ao_mudar
        self.paleta = None

        # cabeçalho
        cab = self.fundo(tk.Frame(self))
        cab.pack(fill="x", pady=(4, 6))
        self.fundo(tk.Label(cab, text="TAREFAS", font=(FONTE, 10, "bold"), fg=TEXTO)).pack(side="left")
        self.fundo(link(cab, "limpar concluídas", self.limpar)).pack(side="right")

        # linhas (recriadas a cada mudança)
        self.frame_linhas = self.fundo(tk.Frame(self))
        self.frame_linhas.pack(fill="x")

        # adicionar tarefa
        add = self.fundo(tk.Frame(self))
        add.pack(fill="x", pady=(8, 4))
        self.entrada = tk.Entry(add, font=(FONTE, 10), relief="flat", bg="#f2f2f2", fg="#222")
        self.entrada.pack(side="left", fill="x", expand=True, ipady=4)
        self.entrada.bind("<Return>", lambda evento: self.adicionar())
        self.estimativa = tk.Spinbox(add, from_=1, to=10, width=3, font=(FONTE, 10),
                                     relief="flat", justify="center")
        self.estimativa.pack(side="left", padx=4, ipady=3)
        self.btn_add = botao(add, "+", self.adicionar)
        self.btn_add.pack(side="left")

        self.fundo(tk.Label(self, text="nome da tarefa · nº de pomodoros",
                            font=(FONTE, 7), fg=APAGADO)).pack(anchor="w")

        self.lbl_resumo = self.fundo(tk.Label(self, font=(FONTE, 9, "bold"), fg=TEXTO))
        self.lbl_resumo.pack(pady=(6, 12))

    # ---------- ações ----------
    def adicionar(self):
        if self.lista.adicionar(self.entrada.get(), int(self.estimativa.get() or 1)):
            self.entrada.delete(0, "end")
            self.estimativa.delete(0, "end")
            self.estimativa.insert(0, "1")
            self._mudou()

    def limpar(self):
        self.lista.limpar_concluidas()
        self._mudou()

    def _acao(self, metodo, i):
        """Executa selecionar/concluir/remover na tarefa i."""
        metodo(i)
        self._mudou()

    def _mudou(self):
        self.desenhar(self.paleta)
        self.ao_mudar()

    # ---------- desenho ----------
    def atualizar_resumo(self, min_foco: int, min_pausa: int) -> None:
        feitos, estimados = self.lista.totais()
        texto = f"Pomos: {feitos}/{estimados}"
        fim = self.lista.previsao_termino(min_foco, min_pausa)
        if fim:
            texto += f"   ·   Término previsto: {fim:%H:%M}"
        mudar(self.lbl_resumo, text=texto)

    def desenhar(self, paleta) -> None:
        """Pinta o painel e recria as linhas da lista."""
        self.paleta = paleta
        self.pintar_fundo(paleta.fundo)
        self.btn_add.configure(bg=paleta.destaque, activebackground=paleta.destaque)

        for filho in self.frame_linhas.winfo_children():
            filho.destroy()

        if not self.lista.tarefas:
            tk.Label(self.frame_linhas, text="Nenhuma tarefa ainda. Adicione abaixo 👇",
                     font=(FONTE, 9), fg=APAGADO, bg=paleta.fundo).pack(pady=4)

        for i, tarefa in enumerate(self.lista.tarefas):
            self._desenhar_linha(i, tarefa, ativa=(i == self.lista.ativa))

    def _desenhar_linha(self, i, t, ativa):
        p = self.paleta
        linha = tk.Frame(self.frame_linhas, bg=p.linha)
        linha.pack(fill="x", pady=2)

        # faixa colorida à esquerda marca a tarefa ativa
        tk.Frame(linha, width=4, bg=p.destaque if ativa else p.linha).pack(side="left", fill="y")

        check = tk.Label(linha, text="☑" if t.concluida else "☐", font=(FONTE, 13),
                         fg=p.destaque if t.concluida else TEXTO, bg=p.linha, cursor="hand2")
        check.pack(side="left", padx=(6, 4))
        check.bind("<Button-1>", lambda e: self._acao(self.lista.alternar_concluida, i))

        if t.concluida:
            estilo = (FONTE, 10, "overstrike")
        else:
            estilo = (FONTE, 10, "bold" if ativa else "normal")
        titulo = tk.Label(linha, text=t.titulo, font=estilo, anchor="w", justify="left",
                          fg=APAGADO if t.concluida else TEXTO, bg=p.linha,
                          wraplength=170, cursor="hand2")
        titulo.pack(side="left", fill="x", expand=True, pady=5)

        remover = tk.Label(linha, text="✕", font=(FONTE, 9), fg=APAGADO, bg=p.linha, cursor="hand2")
        remover.pack(side="right", padx=(4, 8))
        remover.bind("<Button-1>", lambda e: self._acao(self.lista.remover, i))

        tk.Label(linha, text=f"{t.feitos}/{t.estimados}", font=(FONTE, 9),
                 fg=APAGADO, bg=p.linha).pack(side="right")

        # clicar na linha ou no título seleciona a tarefa
        for w in (linha, titulo):
            w.bind("<Button-1>", lambda e: self._acao(self.lista.selecionar, i))
