"""Janela de configurações: tempos e som."""

import tkinter as tk
from dataclasses import replace
from tkinter import ttk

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

        # lista de sons embutidos (todo .wav ou .mp3 da pasta assets)
        self.arquivos = som.sons_disponiveis()
        nomes = [som.nome_amigavel(a) for a in self.arquivos]
        escolha = tk.Frame(self, bg=self.paleta.fundo)
        escolha.pack(fill="x", pady=(6, 0))
        self.combo = ttk.Combobox(escolha, values=nomes, state="readonly", width=18, font=(FONTE, 10))
        if self.cfg.som in self.arquivos:
            self.combo.current(self.arquivos.index(self.cfg.som))
        elif self.arquivos:
            self.combo.current(0)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.testar_som())   # escolheu, já ouve
        testar = link(escolha, "▶ Testar", self.testar_som, tamanho=9, cor=TEXTO)
        testar.configure(bg=self.paleta.fundo)
        testar.pack(side="left", padx=10)

        rodape = tk.Frame(self, bg=self.paleta.fundo)
        rodape.pack(fill="x", pady=(16, 0))
        salvar = botao(rodape, "Salvar", self.salvar, largura=10)
        salvar.configure(bg=self.paleta.destaque, activebackground=self.paleta.destaque)
        salvar.pack(side="right", ipady=3)
        cancelar = link(rodape, "cancelar", self.destroy, tamanho=9)
        cancelar.configure(bg=self.paleta.fundo)
        cancelar.pack(side="right", padx=12)

    # ---------- som ----------
    def som_escolhido(self) -> str:
        i = self.combo.current()
        return self.arquivos[i] if i >= 0 else som.SOM_PADRAO

    def testar_som(self):
        som.tocar(som.caminho_do_som(self.som_escolhido()), ao_falhar=self.bell, agendar=self.after)

    # ---------- salvar ----------
    def salvar(self):
        for campo, var in self.vars.items():
            setattr(self.cfg, campo, var.get())
        self.cfg.som_ativo = self.som_ativo.get()
        self.cfg.som = self.som_escolhido()
        self.ao_salvar(self.cfg.validar())            # validar() corrige textos/valores inválidos
        self.destroy()
