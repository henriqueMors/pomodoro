# 🍅 Pomodoro Focus

Cronômetro Pomodoro em Python com **Tkinter**: uma janela pequena que fica
sempre por cima das outras enquanto você trabalha.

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
├── pomodoro.py        # LÓGICA: classe Pomodoro (regras, sem interface)
├── app.py             # TELA: janela Tkinter que usa a classe Pomodoro
├── test_pomodoro.py   # testes da lógica com um "relógio falso"
├── requirements.txt
└── README.md
```

## Conceitos praticados

- **Separação lógica × interface**: `pomodoro.py` não sabe que o Tkinter existe
- **Classes e métodos** (orientação a objetos)
- **`janela.after(1000, func)`**: o "relógio" do Tkinter, que chama uma função a cada 1 s
- **`attributes("-topmost", True)`**: janela sempre por cima
- **`time.monotonic()`**: o relógio guarda o horário de término, então não atrasa
- **Testes com um relógio falso**: testar 25 minutos em milissegundos

## Roadmap

- [ ] v0.2: Tela de configurações (mudar os minutos)
- [ ] v0.3: Som personalizado ao terminar (arquivo .wav)
- [ ] v0.4: Campo "No que vou focar?" + histórico do dia
- [ ] v0.5: Salvar as sessões em SQLite
- [ ] v0.6: Estatísticas semanais
- [ ] v1.0: Gerar um `.exe` com PyInstaller
