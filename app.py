import base64
import io
import os
import random
import time

# Executa o pygame-ce em modo headless para ambientes web/servidor sem monitor fisico
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

GRID_W, GRID_H = 20, 16
CELL_SIZE = 28
WIDTH, HEIGHT = GRID_W * CELL_SIZE, GRID_H * CELL_SIZE

SNAKE_PALETTES = [
    {"nome": "Esmeralda", "cabeca": (16, 185, 129), "corpo": (5, 150, 105)},
    {"nome": "Ciano Neon", "cabeca": (6, 182, 212), "corpo": (14, 116, 144)},
    {"nome": "Ambar", "cabeca": (245, 158, 11), "corpo": (180, 83, 9)},
    {"nome": "Violeta", "cabeca": (139, 92, 246), "corpo": (91, 33, 182)},
    {"nome": "Rosa", "cabeca": (244, 63, 94), "corpo": (190, 18, 60)},
]

FRUITS = [
    ((239, 68, 68), (34, 197, 94), "Maca"),
    ((250, 204, 21), (132, 204, 22), "Banana"),
    ((249, 115, 22), (22, 163, 74), "Laranja"),
    ((168, 85, 247), (74, 222, 128), "Uva"),
    ((236, 72, 153), (34, 197, 94), "Morango"),
]


def gerar_labirinto():
    paredes = set()
    for x in range(4, 9):
        paredes.add((x, 4))
        paredes.add((x, 11))
    for x in range(11, 16):
        paredes.add((x, 4))
        paredes.add((x, 11))
    for y in range(6, 10):
        paredes.add((2, y))
        paredes.add((17, y))
    return paredes


WALLS = gerar_labirinto()


@st.cache_resource
def init_pygame():
    pygame.init()
    return pygame.Surface((WIDTH, HEIGHT))


SURFACE = init_pygame()


def sortear_fruta(snake):
    ocupados = set(snake) | WALLS
    livres = [
        (x, y)
        for x in range(GRID_W)
        for y in range(GRID_H)
        if (x, y) not in ocupados
    ]
    pos = random.choice(livres) if livres else (0, 0)
    info = random.choice(FRUITS)
    return pos, info


def reiniciar_jogo():
    cx, cy = GRID_W // 2, GRID_H // 2
    st.session_state.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
    st.session_state.direction = (1, 0)
    st.session_state.next_direction = (1, 0)
    st.session_state.score = 0
    st.session_state.speed_level = 3
    st.session_state.color_idx = st.session_state.get("color_idx", 0)
    st.session_state.game_over = False
    st.session_state.last_tick = time.time()
    st.session_state.fruit_pos, st.session_state.fruit_info = sortear_fruta(
        st.session_state.snake
    )


if "snake" not in st.session_state:
    reiniciar_jogo()


def renderizar_tabuleiro():
    SURFACE.fill((15, 23, 42))

    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(SURFACE, (30, 41, 59), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(SURFACE, (30, 41, 59), (0, y), (WIDTH, y), 1)

    for wx, wy in WALLS:
        rect = pygame.Rect(
            wx * CELL_SIZE + 1,
            wy * CELL_SIZE + 1,
            CELL_SIZE - 2,
            CELL_SIZE - 2,
        )
        pygame.draw.rect(SURFACE, (71, 85, 105), rect, border_radius=5)
        pygame.draw.rect(
            SURFACE, (100, 116, 139), rect, width=2, border_radius=5
        )

    fx, fy = st.session_state.fruit_pos
    cor_fruta, cor_detalhe, _ = st.session_state.fruit_info
    centro = (fx * CELL_SIZE + CELL_SIZE // 2, fy * CELL_SIZE + CELL_SIZE // 2)
    pygame.draw.circle(SURFACE, cor_fruta, centro, CELL_SIZE // 2 - 4)
    pygame.draw.circle(SURFACE, cor_detalhe, (centro[0] + 4, centro[1] - 7), 4)

    paleta = SNAKE_PALETTES[st.session_state.color_idx]
    for i, (sx, sy) in enumerate(st.session_state.snake):
        rect = pygame.Rect(
            sx * CELL_SIZE + 2,
            sy * CELL_SIZE + 2,
            CELL_SIZE - 4,
            CELL_SIZE - 4,
        )
        cor = paleta["cabeca"] if i == 0 else paleta["corpo"]
        pygame.draw.rect(SURFACE, cor, rect, border_radius=7 if i == 0 else 5)

        if i == 0:
            dx, dy = st.session_state.direction
            ocx, ocy = rect.centerx, rect.centery
            o1 = (ocx + dx * 4 - dy * 4, ocy + dy * 4 + dx * 4)
            o2 = (ocx + dx * 4 + dy * 4, ocy + dy * 4 - dx * 4)
            pygame.draw.circle(SURFACE, (255, 255, 255), o1, 3)
            pygame.draw.circle(SURFACE, (255, 255, 255), o2, 3)
            pygame.draw.circle(SURFACE, (15, 23, 42), o1, 1)
            pygame.draw.circle(SURFACE, (15, 23, 42), o2, 1)

    raw_bytes = pygame.image.tostring(SURFACE, "RGB")
    img = Image.frombytes("RGB", (WIDTH, HEIGHT), raw_bytes)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def atualizar_jogo():
    if st.session_state.game_over:
        return

    st.session_state.direction = st.session_state.next_direction
    dx, dy = st.session_state.direction
    hx, hy = st.session_state.snake[0]

    nx = (hx + dx) % GRID_W
    ny = (hy + dy) % GRID_H
    nova_cabeca = (nx, ny)

    if nova_cabeca in st.session_state.snake or nova_cabeca in WALLS:
        st.session_state.game_over = True
        return

    st.session_state.snake.insert(0, nova_cabeca)

    if nova_cabeca == st.session_state.fruit_pos:
        st.session_state.score += 1
        st.session_state.fruit_pos, st.session_state.fruit_info = sortear_fruta(
            st.session_state.snake
        )
    else:
        st.session_state.snake.pop()


def definir_direcao(dx, dy):
    cur_dx, cur_dy = st.session_state.direction
    if (dx, dy) != (-cur_dx, -cur_dy):
        st.session_state.next_direction = (dx, dy)


st.title("🐍 Labirinto das Cobrinhas")

col1, col2, col3, col4 = st.columns(4)
col1.metric("🏆 Placar", st.session_state.score)
col2.metric("⚡ Velocidade", f"Nivel {st.session_state.speed_level}")
col3.metric("🎨 Cor", SNAKE_PALETTES[st.session_state.color_idx]["nome"])
col4.metric("🍎 Fruta", st.session_state.fruit_info[2])

params = st.query_params
if "cmd" in params:
    cmd = params["cmd"]
    if cmd == "UP":
        definir_direcao(0, -1)
    elif cmd == "DOWN":
        definir_direcao(0, 1)
    elif cmd == "LEFT":
        definir_direcao(-1, 0)
    elif cmd == "RIGHT":
        definir_direcao(1, 0)
    elif cmd == "A":
        st.session_state.color_idx = (st.session_state.color_idx + 1) % len(
            SNAKE_PALETTES
        )
    elif cmd == "B":
        reiniciar_jogo()
    elif cmd == "V":
        st.session_state.speed_level = min(10, st.session_state.speed_level + 1)
    elif cmd == "C":
        st.session_state.speed_level = max(1, st.session_state.speed_level - 1)
    st.query_params.clear()

if not st.session_state.game_over:
    intervalo = max(0.08, 0.55 - (st.session_state.speed_level * 0.045))
    agora = time.time()
    if agora - st.session_state.last_tick >= intervalo:
        atualizar_jogo()
        st.session_state.last_tick = agora

img_b64 = renderizar_tabuleiro()

if st.session_state.game_over:
    st.error("🏁 **Fim de Jogo!** A cobrinha colidiu.")
    if st.button("🔄 Reiniciar Jogo", use_container_width=True, type="primary"):
        reiniciar_jogo()
        st.rerun()

html_board = (
    '<div style="display:flex; justify-content:center; margin: 10px 0;">'
    f'<img id="game-board" src="data:image/png;base64,{img_b64}" '
    'style="border-radius:12px; border:3px solid #334155; max-width:100%; cursor:crosshair;" />'
    "</div>"
    '<p style="text-align:center; font-size:0.85rem; color:#94a3b8;">'
    "Mova o <b>cursor do mouse</b> sobre o tabuleiro para guiar a cobrinha."
    "</p>"
)
st.markdown(html_board, unsafe_allow_html=True)

js_code = "\n".join([
    "<script>",
    "const doc = window.parent.document;",
    "if (!doc._snakeMouseState) { doc._snakeMouseState = { lastDir: '', lastSent: 0 }; }",
    "function sendCmd(cmd) {",
    "    const now = Date.now();",
    "    if (['UP', 'DOWN', 'LEFT', 'RIGHT'].includes(cmd)) {",
    "        if (cmd === doc._snakeMouseState.lastDir && (now - doc._snakeMouseState.lastSent) < 250) return;",
    "        doc._snakeMouseState.lastDir = cmd;",
    "        doc._snakeMouseState.lastSent = now;",
    "    }",
    "    const url = new URL(window.parent.location.href);",
    "    url.searchParams.set('cmd', cmd);",
    "    window.parent.history.replaceState({}, '', url);",
    "    window.parent.location.href = url.toString();",
    "}",
    "function calcDirection(clientX, clientY, target) {",
    "    const rect = target.getBoundingClientRect();",
    "    const dx = (clientX - rect.left) - rect.width / 2;",
    "    const dy = (clientY - rect.top) - rect.height / 2;",
    "    if (Math.max(Math.abs(dx), Math.abs(dy)) < 25) return null;",
    "    if (Math.abs(dx) > Math.abs(dy)) return dx > 0 ? 'RIGHT' : 'LEFT';",
    "    return dy > 0 ? 'DOWN' : 'UP';",
    "}",
    "if (!doc._snakeMouseListenersAdded) {",
    "    doc._snakeMouseListenersAdded = true;",
    "    doc.addEventListener('keydown', (e) => {",
    "        const k = e.key.toLowerCase();",
    "        if (k === 'a') sendCmd('A');",
    "        else if (k === 'b') sendCmd('B');",
    "        else if (k === 'v') sendCmd('V');",
    "        else if (k === 'c') sendCmd('C');",
    "    });",
    "    doc.addEventListener('mousemove', (e) => {",
    "        if (e.target && e.target.id === 'game-board') {",
    "            const dir = calcDirection(e.clientX, e.clientY, e.target);",
    "            if (dir) sendCmd(dir);",
    "        }",
    "    });",
    "}",
    "</script>",
])
components.html(js_code, height=0)

st.markdown("#### Controles")
c_a, c_b, c_v, c_c = st.columns(4)
if c_a.button("🎨 Cor (A)", use_container_width=True):
    st.session_state.color_idx = (st.session_state.color_idx + 1) % len(
        SNAKE_PALETTES
    )
    st.rerun()
if c_b.button("🔄 Reiniciar (B)", use_container_width=True):
    reiniciar_jogo()
    st.rerun()
if c_v.button("⏩ + Vel (V)", use_container_width=True):
    st.session_state.speed_level = min(10, st.session_state.speed_level + 1)
    st.rerun()
if c_c.button("⏪ - Vel (C)", use_container_width=True):
    st.session_state
