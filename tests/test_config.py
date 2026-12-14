"""Testes das configurações, do som e dos tempos novos."""
import wave

from core.config import Config, carregar, salvar
from core.pomodoro import Pomodoro
from core.som import SOM_PADRAO, caminho_do_som, nome_amigavel, sons_disponiveis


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


def _pasta_com_sons(tmp_path, *nomes):
    for nome in nomes:
        (tmp_path / nome).write_bytes(b"RIFF")
    return tmp_path


def test_lista_de_sons_com_padrao_primeiro(tmp_path):
    pasta = _pasta_com_sons(tmp_path, "sound002.mp3", "alarme.wav", "sound001.wav",
                            "sound003.MP3", "icone.ico", "notas.txt")
    assert sons_disponiveis(pasta) == ["alarme.wav", "sound001.wav", "sound002.mp3", "sound003.MP3"]


def test_nome_amigavel():
    assert nome_amigavel("alarme.wav") == "Alarme (padrão)"
    assert nome_amigavel("sound003.wav") == "Som 3"
    assert nome_amigavel("sound010.wav") == "Som 10"
    assert nome_amigavel("sound007.mp3") == "Som 7"
    assert nome_amigavel("sino_suave.wav") == "Sino suave"


def test_som_que_nao_existe_volta_para_o_padrao(tmp_path):
    pasta = _pasta_com_sons(tmp_path, "alarme.wav", "sound001.wav")
    assert caminho_do_som("sound001.wav", pasta).name == "sound001.wav"
    assert caminho_do_som("sound999.wav", pasta).name == SOM_PADRAO
    assert caminho_do_som("", pasta).name == SOM_PADRAO


def test_config_antiga_sem_campo_som_carrega(tmp_path):
    arquivo = tmp_path / "config.json"
    arquivo.write_text('{"foco": 30, "som_arquivo": "C:/x.wav"}')   # formato da versão anterior
    cfg = carregar(arquivo)
    assert cfg.foco == 30 and cfg.som == "alarme.wav"


def test_config_aceita_mp3_e_recusa_outros():
    assert Config(som="sound005.mp3").validar().som == "sound005.mp3"
    assert Config(som="foto.png").validar().som == "alarme.wav"
