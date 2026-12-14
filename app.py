"""
Pomodoro Focus — ponto de entrada do app.

Aqui só juntamos as peças: a lógica (core/) e a interface (ui/).
Como rodar:  python app.py
"""

import tkinter as tk
from datetime import date

from core import config, som
from core.caminhos import pasta_dados, recurso
from core.historico import Historico
from core.pomodoro import FOCO, PAUSA_CURTA, ROTULOS, Pomodoro
from core.tarefas import ListaTarefas
from ui.configuracoes import JanelaConfiguracoes
from ui.estatisticas import JanelaEstatisticas
from ui.painel_tarefas import PainelTarefas
from ui.relogio import PainelRelogio
from ui.tema import PALETAS

ARQUIVO_TAREFAS = pasta_dados() / "tarefas.json"
ARQUIVO_CONFIG = pasta_dados() / "config.json"
ARQUIVO_HISTORICO = pasta_dados() / "historico.db"
ICONE = recurso("assets/pomodoro.ico")


class App:
    def __init__(self, janela: tk.Tk):
        self.janela = janela
        self.cfg = config.carregar(ARQUIVO_CONFIG)
        self.pomodoro = Pomodoro(**self.cfg.tempos())
        self.lista = ListaTarefas(ARQUIVO_TAREFAS)
        self.historico = Historico(ARQUIVO_HISTORICO)
        self._hoje = None             # dia do contador "hoje" (para virar à meia-noite)
        self._pomodoros_hoje = 0
        self.tarefas_visiveis = True
        self.janela_config = None
        self.janela_stats = None
        self._modo_desenhado = None

        janela.title("Pomodoro")
        janela.resizable(False, False)
        janela.attributes("-topmost", True)
        try:
            janela.iconbitmap(ICONE)     # ícone da janela (Windows)
        except tk.TclError:
            pass                         # outros sistemas não leem .ico: segue sem

        self.relogio = PainelRelogio(
            janela,
            ao_play=self.play,
            ao_reset=self.resetar,
            ao_pular=self.pular,
            ao_fixar=lambda fixo: janela.attributes("-topmost", fixo),
            ao_alternar_tarefas=self.alternar_tarefas,
            ao_configurar=self.abrir_configuracoes,
            ao_estatisticas=self.abrir_estatisticas,
        )
        self.relogio.pack(fill="x")

        self.painel_tarefas = PainelTarefas(janela, self.lista, ao_mudar=self.desenhar)
        self.painel_tarefas.pack(fill="x")

        self.atualizar()

    # ---------- ações ----------
    def play(self):
        self.pomodoro.alternar()
        self.desenhar()

    def resetar(self):
        self.pomodoro.resetar()
        self.desenhar()

    def pular(self):
        self.pomodoro.avancar(concluiu=False)
        self.desenhar()

    def alternar_tarefas(self):
        self.tarefas_visiveis = not self.tarefas_visiveis
        if self.tarefas_visiveis:
            self.painel_tarefas.pack(fill="x")
        else:
            self.painel_tarefas.pack_forget()
        self.relogio.mostrar_seta_tarefas(self.tarefas_visiveis)

    def abrir_configuracoes(self):
        # se já está aberta, só traz para a frente
        if self.janela_config and self.janela_config.winfo_exists():
            self.janela_config.lift()
            return
        self.janela_config = JanelaConfiguracoes(
            self.janela, self.cfg, PALETAS[self.pomodoro.modo], ao_salvar=self.salvar_configuracoes)

    def abrir_estatisticas(self):
        if self.janela_stats and self.janela_stats.winfo_exists():
            self.janela_stats.destroy()          # fecha e reabre: assim os números vêm atualizados
        self.janela_stats = JanelaEstatisticas(self.janela, self.historico, PALETAS[self.pomodoro.modo])

    def salvar_configuracoes(self, nova):
        self.cfg = nova
        config.salvar(nova, ARQUIVO_CONFIG)
        self.pomodoro.aplicar_config(**nova.tempos())
        self.desenhar()

    # ---------- laço do relógio (a cada 1 s) ----------
    def atualizar(self):
        modo_antes = self.pomodoro.modo
        if self.pomodoro.verificar_fim():
            if modo_antes == FOCO:
                ativa = self.lista.tarefa_ativa()
                self.historico.registrar_foco(self.pomodoro.duracoes[FOCO] // 60,
                                              ativa.titulo if ativa else None)
                self.lista.registrar_pomodoro()
                self._hoje = None                 # força recontar o "hoje"
            self.avisar_fim()
        self.desenhar()
        self.janela.after(1000, self.atualizar)

    def avisar_fim(self):
        if self.cfg.som_ativo:
            som.tocar(som.caminho_do_som(self.cfg.som), ao_falhar=self.janela.bell,
                      agendar=self.janela.after)
        self.janela.deiconify()
        self.janela.lift()

    # ---------- desenho ----------
    def desenhar(self):
        p = self.pomodoro

        # cores: só quando a fase muda (repintar tudo todo segundo faz piscar)
        if self._modo_desenhado != p.modo:
            self._modo_desenhado = p.modo
            paleta = PALETAS[p.modo]
            self.janela.configure(bg=paleta.fundo)
            self.relogio.aplicar_paleta(paleta)
            self.painel_tarefas.desenhar(paleta)

        # textos: todo segundo, mas só o que mudou
        ativa = self.lista.tarefa_ativa()
        fase = ativa.titulo if (p.modo == FOCO and ativa) else ROTULOS[p.modo]
        titulo = f"{p.texto()} · {fase}"
        if self.janela.title() != titulo:
            self.janela.title(titulo)
        self.relogio.atualizar(p, ativa, self.pomodoros_hoje())
        self.painel_tarefas.atualizar_resumo(p.duracoes[FOCO] // 60, p.duracoes[PAUSA_CURTA] // 60)

    def pomodoros_hoje(self) -> int:
        """Consulta o banco só quando precisa (novo foco ou virou o dia)."""
        if self._hoje != date.today():
            self._hoje = date.today()
            self._pomodoros_hoje = self.historico.pomodoros_do_dia(self._hoje)
        return self._pomodoros_hoje


if __name__ == "__main__":
    janela = tk.Tk()
    App(janela)
    janela.mainloop()
