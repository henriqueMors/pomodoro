"""
Configurações do usuário (tempos e som), salvas em config.json.
"""

import json
from dataclasses import asdict, dataclass, fields

# limites (mínimo, máximo) de cada campo numérico
LIMITES = {
    "foco": (1, 120),
    "pausa_curta": (1, 60),
    "pausa_longa": (1, 60),
    "ciclos_ate_longa": (1, 10),
}


@dataclass
class Config:
    foco: int = 25
    pausa_curta: int = 5
    pausa_longa: int = 15
    ciclos_ate_longa: int = 4
    som_ativo: bool = True
    som: str = "alarme.wav"      # nome de um .wav/.mp3 da pasta assets

    def validar(self) -> "Config":
        """Garante que os números estão dentro dos limites (corrige se não estiverem)."""
        for campo, (minimo, maximo) in LIMITES.items():
            try:
                valor = int(getattr(self, campo))
            except (TypeError, ValueError):
                valor = getattr(Config(), campo)          # volta ao padrão
            setattr(self, campo, max(minimo, min(maximo, valor)))
        if not isinstance(self.som, str) or not self.som.lower().endswith((".wav", ".mp3")):
            self.som = Config().som
        return self

    def tempos(self) -> dict:
        """Só os campos que a classe Pomodoro usa."""
        return {campo: getattr(self, campo) for campo in LIMITES}


def carregar(arquivo) -> Config:
    """Lê o config.json. Se não existir ou estiver estragado, usa o padrão."""
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        conhecidos = {f.name for f in fields(Config)}
        return Config(**{k: v for k, v in dados.items() if k in conhecidos}).validar()
    except (FileNotFoundError, json.JSONDecodeError, AttributeError, TypeError):
        return Config()


def salvar(config: Config, arquivo) -> None:
    arquivo.write_text(json.dumps(asdict(config), ensure_ascii=False, indent=2), encoding="utf-8")
