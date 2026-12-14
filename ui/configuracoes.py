"""Janela de configurações: tempos e som."""

import tkinter as tk
from dataclasses import replace
from pathlib import Path
from tkinter import filedialog, messagebox

from core import som
from core.config import LIMITES
from ui.componentes import botao, link
from ui.tema import APAGADO, FONTE, TEXTO

CAMPOS = [
    ("foco", "Foco (min)"),
    ("pausa_curta", "Pausa curta (min)"),
    ("pausa_longa", "Pausa longa (min)"),
    ("ciclos_ate_longa", "Focos até a pausa longa"),
]


class JanelaConfiguracoes(tk.Toplevel):
    def __init__(self, pai, cfg, paleta, ao_salvar):
        """
        cfg:       Config atual (não é alterada até clicar em Salvar)
        ao_salvar: função que recebe a Config nova
        """
        super().__init__(pai, bg=paleta.fundo, padx=18, pady=14)
        self.cfg = replace(cfg)          # cópia: editar aqui não mexe no app até salvar
        self.paleta = paleta
        self.ao_salvar = ao_salvar

        self.title("Configurações")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.transient(pai)              # fica "presa" à janela principal
        self.grab_set()                  # bloqueia a principal enquanto estiver aberta

        self._montar()
        self.bind("<Escape>", lambda e: self.destroy())

    # ---------- montagem ----------
    def _label(self, pai, texto, **opcoes):
        return tk.Label(pai, text=texto, bg=self.paleta.fundo, fg=TEXTO, font=(FONTE, 10), **opcoes)

    def _titulo(self, texto):
        tk.Label(self, text=texto, bg=self.paleta.fundo, fg=self.paleta.destaque,
                 font=(FONTE, 10, "bold")).pack(anchor="w", pady=(8, 4))

    def _montar(self):
        self._titulo("TEMPOS")
        grade = tk.Frame(self, bg=self.paleta.fundo)
        grade.pack(fill="x")
        self.vars = {}
        for linha, (campo, rotulo) in enumerate(CAMPOS):
            minimo, maximo = LIMITES[campo]
            var = tk.StringVar(value=str(getattr(self.cfg, campo)))
            self._label(grade, rotulo).grid(row=linha, column=0, sticky="w", pady=2)
            tk.Spinbox(grade, from_=minimo, to=maximo, textvariable=var, width=5,
                       font=(FONTE, 10), relief="flat", justify="center").grid(
                row=linha, column=1, sticky="e", padx=(16, 0), pady=2)
            self.vars[campo] = var
        grade.columnconfigure(0, weight=1)

        self._titulo("SOM")
        self.som_ativo = tk.BooleanVar(value=self.cfg.som_ativo)
        tk.Checkbutton(self, text="Tocar som ao terminar uma fase", variable=self.som_ativo,
                       bg=self.paleta.fundo, fg=TEXTO, selectcolor=self.paleta.fundo,
                       activebackground=self.paleta.fundo, activeforeground=TEXTO,
                       font=(FONTE, 10), bd=0, highlightthickness=0).pack(anchor="w")

        self.lbl_som = self._label(self, "", anchor="w")
        self.lbl_som.configure(fg=APAGADO, font=(FONTE, 9))
        self.lbl_som.pack(anchor="w", pady=(4, 2))
        self._mostrar_som()

        acoes_som = tk.Frame(self, bg=self.paleta.fundo)
        acoes_som.pack(anchor="w")
        for texto, comando in (("Escolher .wav…", self.escolher_som),
                               ("▶ Testar", self.testar_som),
                               ("Usar padrão", self.usar_padrao)):
            lnk = link(acoes_som, texto, comando, tamanho=9, cor=TEXTO)
            lnk.configure(bg=self.paleta.fundo)
            lnk.pack(side="left", padx=(0, 12))

        rodape = tk.Frame(self, bg=self.paleta.fundo)
        rodape.pack(fill="x", pady=(16, 0))
        salvar = botao(rodape, "Salvar", self.salvar, largura=10)
        salvar.configure(bg=self.paleta.destaque, activebackground=self.paleta.destaque)
        salvar.pack(side="right", ipady=3)
        cancelar = link(rodape, "cancelar", self.destroy, tamanho=9)
        cancelar.configure(bg=self.paleta.fundo)
        cancelar.pack(side="right", padx=12)

    # ---------- som ----------
    def _mostrar_som(self):
        if self.cfg.som_arquivo and Path(self.cfg.som_arquivo).exists():
            nome = Path(self.cfg.som_arquivo).name
        else:
            nome = "Padrão (sino)"
        self.lbl_som.configure(text=f"Som atual: {nome}")

    def escolher_som(self):
        arquivo = filedialog.askopenfilename(
            parent=self, title="Escolha um som (.wav)", filetypes=[("Áudio WAV", "*.wav")])
        if not arquivo:
            return                                    # usuário cancelou
        try:
            self.cfg.som_arquivo = str(som.importar(arquivo))
        except ValueError as erro:
            messagebox.showerror("Som inválido", f"{erro}\nUse um arquivo .wav comum (PCM).", parent=self)
            return
        self._mostrar_som()

    def testar_som(self):
        som.tocar(som.caminho_do_som(self.cfg.som_arquivo), ao_falhar=self.bell)

    def usar_padrao(self):
        self.cfg.som_arquivo = ""
        self._mostrar_som()

    # ---------- salvar ----------
    def salvar(self):
        for campo, var in self.vars.items():
            setattr(self.cfg, campo, var.get())
        self.cfg.som_ativo = self.som_ativo.get()
        self.ao_salvar(self.cfg.validar())            # validar() corrige textos/valores inválidos
        self.destroy()
