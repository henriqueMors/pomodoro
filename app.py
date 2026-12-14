"""
Pomodoro Focus: um cronômetro Pomodoro feito com Streamlit.

Como rodar:  streamlit run app.py

Ideia central do Streamlit: o script inteiro roda de novo, de cima a baixo,
a cada clique. Por isso guardamos tudo o que precisa -sobreviver- entre
execuções em st.session_state (um dicionário que persiste na sessão).
"""

import time

import streamlit as st

# ---------------------------------------------------------------------------
# 1. Constantes: os três "modos" do Pomodoro
# ---------------------------------------------------------------------------
FOCO = "foco"
PAUSA_CURTA = "pausa_curta"
PAUSA_LONGA = "pausa_longa"

ROTULOS = {
    FOCO: "🍅 Foco",
    PAUSA_CURTA: "☕ Pausa curta",
    PAUSA_LONGA: "🌴 Pausa longa",
}

st.set_page_config(page_title="Pomodoro Focus", page_icon="🍅", layout="centered")


# ---------------------------------------------------------------------------
# 2. Estado inicial (só é criado na primeira execução)
# ---------------------------------------------------------------------------
def iniciar_estado() -> None:
    padrao = {
        "modo": FOCO,            # em qual fase estamos
        "rodando": False,        # o relógio está correndo?
        "fim": None,             # timestamp (time.time()) em que a fase acaba
        "restante": None,        # segundos restantes quando pausado
        "pomodoros": 0,          # quantos focos já foram concluídos
    }
    for chave, valor in padrao.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


iniciar_estado()


# ---------------------------------------------------------------------------
# 3. Configurações na barra lateral
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Configurações")
    minutos = {
        FOCO: st.number_input("Foco (min)", 1, 120, 25),
        PAUSA_CURTA: st.number_input("Pausa curta (min)", 1, 60, 5),
        PAUSA_LONGA: st.number_input("Pausa longa (min)", 1, 60, 15),
    }
    ciclos_ate_longa = st.number_input("Focos até a pausa longa", 1, 10, 4)


def duracao(modo: str) -> int:
    """Duração total de um modo, em segundos."""
    return int(minutos[modo] * 60)


# ---------------------------------------------------------------------------
# 4. Lógica do relógio (funções puras = fáceis de testar)
# ---------------------------------------------------------------------------
def segundos_restantes() -> int:
    s = st.session_state
    if s.rodando:
        return max(0, round(s.fim - time.time()))
    if s.restante is not None:
        return s.restante
    return duracao(s.modo)


def formatar(segundos: int) -> str:
    """125 -> '02:05'"""
    m, s = divmod(segundos, 60)
    return f"{m:02d}:{s:02d}"


def proximo_modo() -> str:
    s = st.session_state
    if s.modo == FOCO:
        # pausa longa só depois de N focos concluídos (e nunca com 0)
        if s.pomodoros > 0 and s.pomodoros % ciclos_ate_longa == 0:
            return PAUSA_LONGA
        return PAUSA_CURTA
    return FOCO


# ---------------------------------------------------------------------------
# 5. Ações dos botões
# ---------------------------------------------------------------------------
def iniciar() -> None:
    s = st.session_state
    s.fim = time.time() + segundos_restantes()
    s.rodando = True


def pausar() -> None:
    s = st.session_state
    s.restante = segundos_restantes()
    s.rodando = False


def resetar() -> None:
    s = st.session_state
    s.rodando = False
    s.restante = None
    s.fim = None


def avancar(concluiu: bool = True) -> None:
    """Vai para a próxima fase. Se terminou um foco, conta um pomodoro."""
    s = st.session_state
    if s.modo == FOCO and concluiu:
        s.pomodoros += 1
    s.modo = proximo_modo()
    resetar()


# ---------------------------------------------------------------------------
# 6. Interface
# ---------------------------------------------------------------------------
st.title("🍅 Pomodoro Focus")
st.subheader(ROTULOS[st.session_state.modo])


@st.fragment(run_every=1)
def relogio() -> None:
    """Fragmento que roda sozinho a cada 1s, sem recarregar a página toda."""
    restante = segundos_restantes()
    total = duracao(st.session_state.modo)

    st.markdown(
        f"<h1 style='text-align:center;font-size:6rem;margin:0'>{formatar(restante)}</h1>",
        unsafe_allow_html=True,
    )
    st.progress(1 - restante / total if total else 0)

    if st.session_state.rodando and restante == 0:
        terminou = ROTULOS[st.session_state.modo]
        avancar(concluiu=True)
        st.toast(f"{terminou} terminado! Agora: {ROTULOS[st.session_state.modo]}")
        st.rerun()  # recarrega o app inteiro para atualizar título e botões


relogio()

col1, col2, col3 = st.columns(3)
if st.session_state.rodando:
    col1.button("⏸️ Pausar", on_click=pausar, width="stretch")
else:
    col1.button("▶️ Iniciar", on_click=iniciar, width="stretch", type="primary")
col2.button("🔄 Resetar", on_click=resetar, width="stretch")
col3.button("⏭️ Pular", on_click=avancar, kwargs={"concluiu": False}, width="stretch")

st.divider()
st.metric("Pomodoros concluídos hoje", st.session_state.pomodoros)