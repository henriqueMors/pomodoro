"""Peças reutilizáveis da interface."""

import tkinter as tk

from ui.tema import APAGADO, FONTE, TEXTO


class Painel(tk.Frame):
    """Um Frame que lembra quais widgets devem trocar de fundo junto com a fase."""

    def __init__(self, pai, **opcoes):
        super().__init__(pai, **opcoes)
        self._fundos = [self]

    def fundo(self, widget):
        """Registra o widget para receber a cor de fundo e o devolve."""
        self._fundos.append(widget)
        return widget

    def pintar_fundo(self, cor: str) -> None:
        for widget in self._fundos:
            widget.configure(bg=cor)


def botao(pai, texto, comando, largura=3) -> tk.Button:
    """Botão "chapado" (sem borda) usado em todo o app."""
    return tk.Button(pai, text=texto, command=comando, width=largura,
                     font=(FONTE, 10, "bold"), relief="flat", bd=0, cursor="hand2",
                     fg=TEXTO, activeforeground=TEXTO)


def link(pai, texto, comando, tamanho=8, cor=APAGADO) -> tk.Label:
    """Texto sublinhado clicável."""
    lbl = tk.Label(pai, text=texto, font=(FONTE, tamanho, "underline"), fg=cor, cursor="hand2")
    lbl.bind("<Button-1>", lambda evento: comando())
    return lbl


def mudar(widget, **opcoes) -> None:
    """Igual a widget.configure(...), mas só aplica o que realmente mudou.

    Reconfigurar um widget com o mesmo valor ainda força o Windows a
    repintá-lo; fazer isso todo segundo deixa a janela piscando.
    """
    diferentes = {k: v for k, v in opcoes.items() if str(widget.cget(k)) != str(v)}
    if diferentes:
        widget.configure(**diferentes)
