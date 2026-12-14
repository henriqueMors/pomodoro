"""
Pomodoro Focus — janela pequena, sempre por cima das outras (Tkinter).

Como rodar:  python app.py
"""

import tkinter as tk

from pomodoro import FOCO, PAUSA_CURTA, PAUSA_LONGA, ROTULOS, Pomodoro

# Cores de cada fase: (fundo, destaque)
CORES = {
    FOCO: ("#2b1d1d", "#e85d5d"),
    PAUSA_CURTA: ("#1c2b22", "#4fc28a"),
    PAUSA_LONGA: ("#1b2433", "#5b9bf0"),
}
TEXTO = "#f2f2f2"
FONTE = "Segoe UI"


class App:
    def __init__(self, janela: tk.Tk):
        self.janela = janela
        self.pomodoro = Pomodoro()

        janela.title("Pomodoro")
        janela.geometry("260x230")
        janela.resizable(False, False)
        janela.attributes("-topmost", True)   # sempre por cima

        # --- textos ---
        self.lbl_modo = tk.Label(janela, font=(FONTE, 13, "bold"))
        self.lbl_modo.pack(pady=(14, 0))

        self.lbl_tempo = tk.Label(janela, font=(FONTE, 44, "bold"))
        self.lbl_tempo.pack()

        # barra de progresso desenhada num Canvas
        self.barra = tk.Canvas(janela, width=220, height=6, highlightthickness=0)
        self.barra.pack(pady=(0, 12))

        # --- botões ---
        self.frame_botoes = tk.Frame(janela)
        self.frame_botoes.pack()
        self.btn_play = self._botao("▶  Iniciar", self.clicar_play)
        self.btn_reset = self._botao("⟲", self.clicar_reset, largura=3)
        self.btn_pular = self._botao("⏭", self.clicar_pular, largura=3)

        # --- rodapé ---
        self.lbl_contador = tk.Label(janela, font=(FONTE, 9))
        self.lbl_contador.pack(pady=(12, 0))

        self.fixo = tk.BooleanVar(value=True)
        self.chk_topo = tk.Checkbutton(
            janela, text="Fixar no topo", variable=self.fixo, command=self.alternar_topo,
            font=(FONTE, 8), bd=0, highlightthickness=0,
        )
        self.chk_topo.pack()

        self.atualizar()

    def _botao(self, texto, comando, largura=10):
        btn = tk.Button(
            self.frame_botoes, text=texto, command=comando, width=largura,
            font=(FONTE, 10, "bold"), relief="flat", bd=0, cursor="hand2",
            fg=TEXTO, activeforeground=TEXTO,
        )
        btn.pack(side="left", padx=4, ipady=3)
        return btn

    # ---------- ações dos botões ----------
    def clicar_play(self):
        self.pomodoro.alternar()
        self.desenhar()

    def clicar_reset(self):
        self.pomodoro.resetar()
        self.desenhar()

    def clicar_pular(self):
        self.pomodoro.avancar(concluiu=False)
        self.desenhar()

    def alternar_topo(self):
        self.janela.attributes("-topmost", self.fixo.get())

    # ---------- laço do relógio ----------
    def atualizar(self):
        """Roda a cada 1 segundo, para sempre."""
        if self.pomodoro.verificar_fim():
            self.avisar_fim()
        self.desenhar()
        self.janela.after(1000, self.atualizar)

    def avisar_fim(self):
        self.janela.bell()            # bipe do sistema
        self.janela.deiconify()       # se estiver minimizada, volta
        self.janela.lift()

    # ---------- desenho da tela ----------
    def desenhar(self):
        p = self.pomodoro
        fundo, destaque = CORES[p.modo]

        self.janela.title(f"{p.texto()} · {ROTULOS[p.modo]}")
        for w in (self.janela, self.frame_botoes, self.lbl_modo, self.lbl_tempo,
                  self.lbl_contador, self.barra):
            w.configure(bg=fundo)
        self.chk_topo.configure(bg=fundo, fg=TEXTO, selectcolor=fundo,
                                activebackground=fundo, activeforeground=TEXTO)

        self.lbl_modo.configure(text=ROTULOS[p.modo].upper(), fg=destaque)
        self.lbl_tempo.configure(text=p.texto(), fg=TEXTO)
        self.lbl_contador.configure(text=f"🍅 {p.pomodoros} pomodoro(s) concluído(s)", fg=TEXTO)

        self.btn_play.configure(text="⏸  Pausar" if p.rodando else "▶  Iniciar")
        for btn in (self.btn_play, self.btn_reset, self.btn_pular):
            btn.configure(bg=destaque, activebackground=destaque)

        # barra de progresso
        self.barra.delete("all")
        self.barra.create_rectangle(0, 0, 220, 6, fill="#444", width=0)
        self.barra.create_rectangle(0, 0, 220 * p.progresso(), 6, fill=destaque, width=0)


if __name__ == "__main__":
    janela = tk.Tk()
    App(janela)
    janela.mainloop()
