"""Painel de cima: fase, tempo, barra de progresso, botões e tarefa ativa."""

import tkinter as tk

from core.pomodoro import FOCO, ROTULOS
from ui.componentes import Painel, botao, link, mudar
from ui.tema import APAGADO, FONTE, LARGURA, TEXTO

LARGURA_BARRA = 240


class PainelRelogio(Painel):
    def __init__(self, pai, ao_play, ao_reset, ao_pular, ao_fixar, ao_alternar_tarefas,
                 ao_configurar, ao_estatisticas):
        super().__init__(pai, width=LARGURA)

        # no topo: nome da tarefa (durante o foco) ou o nome da fase
        self.lbl_modo = self.fundo(tk.Label(self, font=(FONTE, 13, "bold"),
                                            wraplength=230, justify="center"))
        self.lbl_modo.pack(pady=(14, 0), padx=12)

        self.lbl_tempo = self.fundo(tk.Label(self, font=(FONTE, 44, "bold"), fg=TEXTO))
        self.lbl_tempo.pack()

        self.barra = self.fundo(tk.Canvas(self, width=LARGURA_BARRA, height=6, highlightthickness=0))
        self.barra.pack(pady=(0, 12))
        # os dois retângulos são criados uma vez só; depois só mudamos o tamanho
        self._trilho = self.barra.create_rectangle(0, 0, LARGURA_BARRA, 6, fill="#444", width=0)
        self._progresso = self.barra.create_rectangle(0, 0, 0, 6, width=0)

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
        opcoes.pack(pady=(0, 2))
        self.fixo = tk.BooleanVar(value=True)
        self.chk_topo = self.fundo(tk.Checkbutton(
            opcoes, text="Fixar no topo", variable=self.fixo,
            command=lambda: ao_fixar(self.fixo.get()),
            font=(FONTE, 8), bd=0, highlightthickness=0, fg=TEXTO, activeforeground=TEXTO,
        ))
        self.chk_topo.pack(side="left", padx=4)
        self.lnk_tarefas = self.fundo(link(opcoes, "☰ Tarefas ▴", ao_alternar_tarefas, cor=TEXTO))
        self.lnk_tarefas.pack(side="left", padx=6)

        # segunda linha de opções
        opcoes2 = self.fundo(tk.Frame(self))
        opcoes2.pack(pady=(0, 8))
        self.fundo(link(opcoes2, "📊 Estatísticas", ao_estatisticas, cor=TEXTO)).pack(side="left", padx=6)
        self.fundo(link(opcoes2, "⚙ Ajustes", ao_configurar, cor=TEXTO)).pack(side="left", padx=6)

    def mostrar_seta_tarefas(self, aberto: bool) -> None:
        self.lnk_tarefas.configure(text="☰ Tarefas ▴" if aberto else "☰ Tarefas ▾")

    def aplicar_paleta(self, paleta) -> None:
        """Troca as cores. Só é chamado quando a fase muda."""
        self.pintar_fundo(paleta.fundo)
        self.chk_topo.configure(selectcolor=paleta.fundo, activebackground=paleta.fundo)
        self.lbl_modo.configure(fg=paleta.destaque)
        for b in self.botoes:
            b.configure(bg=paleta.destaque, activebackground=paleta.destaque)
        self.barra.itemconfigure(self._progresso, fill=paleta.destaque)

    def atualizar(self, pomodoro, tarefa_ativa, pomodoros_hoje: int) -> None:
        """Atualiza só os textos e a barra (chamado a cada segundo)."""
        topo, embaixo, cor_embaixo = textos_da_fase(pomodoro.modo, tarefa_ativa)
        mudar(self.lbl_modo, text=topo)
        mudar(self.lbl_ativa, text=embaixo, fg=cor_embaixo)

        mudar(self.lbl_tempo, text=pomodoro.texto())
        mudar(self.lbl_contador, text=f"🍅 {pomodoros_hoje} pomodoro(s) hoje")
        mudar(self.btn_play, text="⏸  Pausar" if pomodoro.rodando else "▶  Iniciar")
        self.barra.coords(self._progresso, 0, 0, LARGURA_BARRA * pomodoro.progresso(), 6)


def encurtar(texto: str, limite: int = 45) -> str:
    """Corta textos muito longos para a janela não crescer demais."""
    return texto if len(texto) <= limite else texto[: limite - 1].rstrip() + "…"


def textos_da_fase(modo, tarefa_ativa):
    """Decide o que vai no topo e na linha de baixo.

    Devolve (texto do topo, texto de baixo, cor do texto de baixo).
    """
    if modo == FOCO:
        if tarefa_ativa:
            return f"🎯 {encurtar(tarefa_ativa.titulo)}", "", TEXTO
        return ROTULOS[FOCO].upper(), "Nenhuma tarefa selecionada", APAGADO

    # pausas
    if tarefa_ativa:
        return ROTULOS[modo].upper(), f"Próxima: {encurtar(tarefa_ativa.titulo)}", APAGADO
    return ROTULOS[modo].upper(), "", APAGADO
