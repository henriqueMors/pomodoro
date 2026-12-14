# 🍅 Pomodoro Focus

Cronômetro Pomodoro em Python com **Tkinter**: uma janela pequena que fica
sempre por cima das outras enquanto você trabalha, com **lista de tarefas**
(inspirada no pomofocus.io).

## Funcionalidades

- Foco / pausa curta / pausa longa, com cor diferente em cada fase
- Janela sempre no topo (opcional) e modo compacto (esconde a lista)
- Lista de tarefas com estimativa de pomodoros por tarefa
- Tarefa ativa: ao terminar um foco, o pomodoro é contado para ela
- Marcar como concluída, remover, limpar concluídas
- Resumo com pomodoros feitos/estimados e **horário previsto de término**
- Tarefas salvas em `tarefas.json` (não somem ao fechar o app)

**Técnica Pomodoro:** 25 min de foco → 5 min de pausa curta. A cada 4 focos, uma pausa longa de 15 min.

## Como rodar

```bash
git clone https://github.com/<seu-usuario>/pomodoro-focus.git
cd pomodoro-focus
python app.py
```

Não precisa instalar nada: o Tkinter já vem com o Python no Windows.

## Testes

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
pytest
```

## Estrutura

```
pomodoro-focus/
├── app.py                  # ponto de entrada: só junta lógica + interface
├── core/                   # LÓGICA (não sabe que o Tkinter existe)
│   ├── pomodoro.py         #   classe Pomodoro: tempo, fases, contador
│   └── tarefas.py          #   classes Tarefa e ListaTarefas (+ JSON)
├── ui/                     # INTERFACE (Tkinter)
│   ├── tema.py             #   cores, fontes e medidas
│   ├── componentes.py      #   peças reutilizáveis (Painel, botao, link)
│   ├── relogio.py          #   painel de cima: tempo e botões
│   └── painel_tarefas.py   #   painel de baixo: lista de tarefas
├── tests/                  # testes automáticos (pytest)
│   ├── test_pomodoro.py
│   └── test_tarefas.py
├── pyproject.toml          # configuração do pytest
├── requirements.txt
└── README.md
```

## Conceitos praticados

- **Pacotes e imports** (`core/`, `ui/`, `from core.pomodoro import Pomodoro`)
- **Separação lógica × interface**: `core/` não sabe que o Tkinter existe
- **Herança**: `Painel` herda de `tk.Frame`; os painéis herdam de `Painel`
- **Callbacks**: o `app.py` passa funções (`ao_play`, `ao_mudar`…) para os painéis
- **Classes e métodos** (orientação a objetos)
- **`janela.after(1000, func)`**: o "relógio" do Tkinter, que chama uma função a cada 1 s
- **`attributes("-topmost", True)`**: janela sempre por cima
- **`time.monotonic()`**: o relógio guarda o horário de término, então não atrasa
- **`@dataclass`** e **JSON** (`json.dumps` / `json.loads`) para salvar dados
- **Testes com um relógio falso**: testar 25 minutos em milissegundos

## Roadmap

- [x] v0.2: Lista de tarefas com estimativa e previsão de término
- [ ] v0.2.1: Editar uma tarefa (duplo clique) e reordenar
- [ ] v0.2.2: Tela de configurações (mudar os minutos)
- [ ] v0.3: Som personalizado ao terminar (arquivo .wav)
- [ ] v0.5: Trocar o JSON por SQLite e guardar o histórico de sessões
- [ ] v0.6: Estatísticas semanais
- [ ] v1.0: Gerar um `.exe` com PyInstaller
