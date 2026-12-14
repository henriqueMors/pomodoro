"""Testes das configurações, do som e dos tempos novos."""
import wave

import pytest

from core.config import Config, carregar, salvar
from core.pomodoro import Pomodoro
from core.som import caminho_do_som, eh_wav_valido, importar, SOM_PADRAO


def test_salva_e_carrega(tmp_path):
    arquivo = tmp_path / "config.json"
    salvar(Config(foco=50, pausa_curta=10, som_ativo=False), arquivo)
    cfg = carregar(arquivo)
    assert (cfg.foco, cfg.pausa_curta, cfg.som_ativo) == (50, 10, False)


def test_sem_arquivo_usa_padrao(tmp_path):
    assert carregar(tmp_path / "nao_existe.json") == Config()


def test_json_estragado_usa_padrao(tmp_path):
    arquivo = tmp_path / "config.json"
    arquivo.write_text("{{{")
    assert carregar(arquivo) == Config()


def test_valores_fora_do_limite_sao_corrigidos():
    cfg = Config(foco=999, pausa_curta=0, ciclos_ate_longa="abc").validar()
    assert (cfg.foco, cfg.pausa_curta, cfg.ciclos_ate_longa) == (120, 1, 4)


def test_pomodoro_aplica_tempos_novos():
    p = Pomodoro()
    p.aplicar_config(foco=50, pausa_curta=10, pausa_longa=20, ciclos_ate_longa=2)
    assert p.texto() == "50:00"
    p.pomodoros = 2
    assert p.proximo_modo() == "pausa_longa"


def test_pausado_com_mais_tempo_que_o_novo_e_cortado():
    p = Pomodoro()
    p.iniciar(); p.pausar()            # pausado com ~25:00
    p.aplicar_config(10, 5, 15, 4)
    assert p.texto() == "10:00"
    assert 0 <= p.progresso() <= 1


def _criar_wav(caminho):
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
        w.writeframes(b"\x00\x00" * 800)
    return caminho


def test_som_padrao_existe_e_e_valido():
    assert eh_wav_valido(SOM_PADRAO)


def test_importar_copia_o_wav(tmp_path):
    origem = _criar_wav(tmp_path / "meu_som.wav")
    copia = importar(origem, tmp_path / "sons")
    assert copia.exists() and copia.parent.name == "sons"


def test_importar_recusa_arquivo_que_nao_e_wav(tmp_path):
    falso = tmp_path / "musica.wav"
    falso.write_text("não sou um wav")
    with pytest.raises(ValueError):
        importar(falso, tmp_path / "sons")


def test_som_sumido_volta_para_o_padrao(tmp_path):
    assert caminho_do_som(str(tmp_path / "apagado.wav")) == SOM_PADRAO
    assert caminho_do_som("") == SOM_PADRAO
