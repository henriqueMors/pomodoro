# 🍅 Pomodoro Focus

Cronômetro Pomodoro em Python com **Tkinter**: uma janela pequena que fica
sempre por cima das outras enquanto você trabalha, com **lista de tarefas**
(inspirada no pomofocus.io).

## Funcionalidades

- Foco / pausa curta / pausa longa, com cor diferente em cada fase
- Janela sempre no topo (opcional) e modo compacto (esconde a lista)
- Lista de tarefas com estimativa de pomodoros por tarefa
- Tarefa ativa: aparece no topo durante o foco (🎯) e recebe o pomodoro ao terminar
- Marcar como concluída, remover, limpar concluídas
- **Editar** com duplo clique no título (Enter salva, Esc cancela)
- **Reordenar** com as setas ▲▼
- **⚙ Ajustes**: mudar os minutos de foco/pausas e quantos focos até a pausa longa
- **📊 Estatísticas**: gráfico da semana, total e média de foco, sequência de dias e tempo por tarefa (navega entre semanas)
- Histórico de focos salvo em **SQLite** (`historico.db`); o contador "🍅 hoje" não zera ao fechar
- **Som ao terminar** cada fase: escolha entre os sons que vêm com o app (pode desligar)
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

## Gerar o executável (.exe) no Windows

Dê dois cliques em **`build.bat`** (ou rode `build.bat` no terminal, dentro da pasta do projeto).
Em 1–2 minutos aparece **`dist\PomodoroFocus.exe`**: um arquivo único, que roda
sem precisar de Python instalado. Pode copiar para a Área de Trabalho ou fixar na barra de tarefas.

- Os dados do `.exe` ficam em `%APPDATA%\PomodoroFocus\` (`tarefas.json`, `config.json` e `historico.db`)
- Os sons e o ícone vão **dentro** do `.exe` (a pasta `assets` inteira)
- Rodando com `python app.py`, ficam na pasta do projeto
- As pastas `build/` e `dist/` estão no `.gitignore` (não vão para o GitHub)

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
├── build.bat               # gera o .exe com PyInstaller
├── assets/                 # ícone + sons (todo .wav ou .mp3 aqui aparece na lista)
├── core/                   # LÓGICA (não sabe que o Tkinter existe)
│   ├── caminhos.py         #   onde salvar dados (.py x .exe)
│   ├── config.py           #   configurações (tempos e som) + JSON
│   ├── historico.py        #   histórico de focos em SQLite + consultas
│   ├── som.py              #   lista e toca os sons de assets/ (winsound + MCI)
│   ├── pomodoro.py         #   classe Pomodoro: tempo, fases, contador
│   └── tarefas.py          #   classes Tarefa e ListaTarefas (+ JSON)
├── ui/                     # INTERFACE (Tkinter)
│   ├── tema.py             #   cores, fontes e medidas
│   ├── componentes.py      #   peças reutilizáveis (Painel, botao, link)
│   ├── configuracoes.py    #   janela ⚙ Ajustes
│   ├── estatisticas.py     #   janela 📊 Estatísticas (gráfico em Canvas)
│   ├── relogio.py          #   painel de cima: tempo e botões
│   └── painel_tarefas.py   #   painel de baixo: lista de tarefas
├── tests/                  # testes automáticos (pytest)
│   ├── test_pomodoro.py
│   ├── test_tarefas.py
│   ├── test_config.py
│   ├── test_som.py
│   └── test_historico.py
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
- **SQLite** (`sqlite3`): `CREATE TABLE`, `INSERT`, `GROUP BY`, `COUNT`, `SUM`, `COALESCE`
- **Testes com um relógio falso**: testar 25 minutos em milissegundos

## Roadmap

- [x] v0.2: Lista de tarefas com estimativa e previsão de término
- [x] v0.2.1: Editar uma tarefa (duplo clique) e reordenar
- [x] v0.2.2: Tela de configurações (mudar os minutos)
- [x] v0.3: Som personalizado ao terminar (.wav ou .mp3)
- [x] v0.5: Histórico de sessões em SQLite
- [x] v0.6: Estatísticas semanais
- [x] v1.0: Gerar um `.exe` com PyInstaller
