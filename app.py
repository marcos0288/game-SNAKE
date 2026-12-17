import os
import random
import time
import io
import base64

# Configura o pygame-ce para rodar em modo headless (sem janela nativa) em servidores web/GitHub/Streamlit Cloud
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import streamlit as st
import streamlit.components.v1 as components

# ==========================================
# CONFIGURAÇÕES GERAIS E CONSTANTES
# ==========================================
st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

GRID_W, GRID_H = 20, 16
CELL_SIZE = 28
WIDTH, HEIGHT = GRID_W * CELL_SIZE, GRID_H * CELL_SIZE

SNAKE_PALETTES = [
    {"nome": "Esmeralda", "cabeca": (16, 185, 129), "corpo": (5, 150, 105)},
    {"nome": "Ciano Neon", "cabeca": (6, 182, 212), "corpo": (14, 116, 144)},
    {"nome": "Âmbar", "cabeca": (245, 158, 11), "corpo": (180, 83, 9)},
    {"nome": "Violeta", "cabeca": (139, 92, 246), "corpo": (91, 33, 182)},
    {"nome": "Rosa", "cabeca": (244, 63, 94), "corpo": (190, 18, 60)},
]

# Frutas variadas: (cor_principal, cor_folha, nome)
FRUITS = [
    ((239, 68, 68), (34, 197, 94), "Maçã"),
    ((250, 204, 21), (132, 204, 22), "Banana"),
    ((249, 115, 22), (22, 163, 74), "Laranja"),
    ((168, 85, 247), (74, 222, 128), "Uva"),
    ((236, 72, 153), (34, 197, 94), "Morango"),
]

# Paredes do labirinto (coordenadas em grid)
def gerar_paredes():
    paredes = set()
    # Barreiras internas formando corredores de labirinto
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

WALLS = gerar_paredes()

# ==========================================
# INICIALIZAÇÃO DO PYGAME-CE E ESTADO
# ==========================================
@st.cache_resource
def init_pygame():
    pygame.init()
    return pygame.Surface((WIDTH, HEIGHT))

SURFACE = init_pygame()

def novo_jogo():
    cx, cy = GRID_W // 2, GRID_H // 2
    st.session_state.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
    st.session_state.direction = (1, 0)
    st.session_state.next_direction = (1, 0)
    st.session_state.score = 0
    st.session_state.speed_level = 3  # Nível inicial (1 a 10)
    st.session_state.color_idx = st.session_state.get("color_idx", 0)
    st.session_state.game_over = False
    st.session_state.last_tick = time.time()
    st.session_state.fruit_pos, st.session_state.fruit_info = spawn_fruit(st.session_state.snake)

def spawn_fruit(snake):
    ocupado = set(snake) | WALLS
    livres = [(x, y) for x in range(GRID_W) for y in range(GRID_H) if (x, y) not in ocupado]
    pos = random.choice(livres) if livres else (0, 0)
    info = random.choice(FRUITS)
    return pos, info

if "snake" not in st.session_state:
    novo_jogo()

# ==========================================
# RENDERIZAÇÃO COM PYGAME-CE
# ==========================================
def render_frame():
    SURFACE.fill((15, 23, 42))  # Fundo slate escuro

    # Grade sutil
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(SURFACE, (30, 41, 59), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(SURFACE, (30, 41, 59), (0, y), (WIDTH, y), 1)

    # Paredes do labirinto
    for (wx, wy) in WALLS:
        rect = pygame.Rect(wx * CELL_SIZE + 1, wy * CELL_SIZE + 1, CELL_SIZE - 2, CELL_SIZE - 2)
        pygame.draw.rect(SURFACE, (71, 85, 105), rect, border_radius=5)
        pygame.draw.rect(SURFACE, (100, 116, 139), rect, width=2, border_radius=5)

    # Fruta variada
    fx, fy = st.session_state.fruit_pos
    cor_fruta, cor_folha, _ = st.session_state.fruit_info
    center = (fx * CELL_SIZE + CELL_SIZE // 2, fy * CELL_SIZE + CELL_SIZE // 2)
    pygame.draw.circle(SURFACE, cor_fruta, center, CELL_SIZE // 2 - 4)
    # Folhinha / detalhe no topo
    pygame.draw.circle(SURFACE, cor_folha, (center[0] + 4, center[1] - 7), 4)

    # Cobrinha
    paleta = SNAKE_PALETTES[st.session_state.color_idx]
    for i, (sx, sy) in enumerate(st.session_state.snake):
        rect = pygame.Rect(sx * CELL_SIZE + 2, sy * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        cor = paleta["cabeca"] if i == 0 else paleta["corpo"]
        pygame.draw.rect(SURFACE, cor, rect, border_radius=7 if i == 0 else 5)

        # Olhos na cabeça
        if i == 0:
            dx, dy = st.session_state.direction
            cx, cy = rect.centerx, rect.centery
            o1 = (cx + dx * 4 - dy * 4, cy + dy * 4 + dx * 4)
            o2 = (cx + dx * 4 + dy * 4, cy + dy * 4 - dx * 4)
            pygame.draw.circle(SURFACE, (255, 255, 255), o1, 3)
            pygame.draw.circle(SURFACE, (255, 255, 255), o2, 3)
            pygame.draw.circle(SURFACE, (15, 23, 42), o1, 1)
            pygame.draw.circle(SURFACE, (15, 23, 42), o2, 1)

    # Converte o Surface do Pygame-CE para Base64 PNG em memória
    raw_bytes = pygame.image.tostring(SURFACE, "RGB")
    from PIL import Image
    img = Image.frombytes("RGB", (WIDTH, HEIGHT), raw_bytes)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")

# ==========================================
# LÓGICA DE ATUALIZAÇÃO (GAME LOOP)
# ==========================================
def step_game():
    if st.session_state.game_over:
        return

    st.session_state.direction = st.session_state.next_direction
    dx, dy = st.session_state.direction
    hx, hy = st.session_state.snake[0]

    # Teletransporte nas bordas externas (wrap-around)
    nx = (hx + dx) % GRID_W
    ny = (hy + dy) % GRID_H
    nova_cabeca = (nx, ny)

    # Verifica colisão consigo mesma ou com as paredes do labirinto
    if nova_cabeca in st.session_state.snake or nova_cabeca in WALLS:
        st.session_state.game_over = True
        return

    st.session_state.snake.insert(0, nova_cabeca)

    # Verifica se comeu a fruta
    if nova_cabeca == st.session_state.fruit_pos:
        st.session_state.score += 1
        st.session_state.fruit_pos, st.session_state.fruit_info = spawn_fruit(st.session_state.snake)
    else:
        st.session_state.snake.pop()

def set_direction(dx, dy):
    cur_dx, cur_dy = st.session_state.direction
    # Impede inversão direta de 180°
    if (dx, dy) != (-cur_dx, -cur_dy):
        st.session_state.next_direction = (dx, dy)

# ==========================================
# INTERFACE STREAMLIT E CONTROLES
# ==========================================
st.title("🐍 Labirinto das Cobrinhas")

# Placar e Status
c1, c2, c3, c4 = st.columns(4)
c1.metric("🏆 Placar", st.session_state.score)
c2.metric("⚡ Velocidade", f"Nível {st.session_state.speed_level}")
c3.metric("🎨 Cor", SNAKE_PALETTES[st.session_state.color_idx]["nome"])
c4.metric("🍎 Fruta", st.session_state.fruit_info[2])

# Captura de comandos via query_params (vindo do JS para teclado, mouse e touch)
params = st.query_params
if "cmd" in params:
    cmd = params["cmd"]
    if cmd == "UP":
        set_direction(0, -1)
    elif cmd == "DOWN":
        set_direction(0, 1)
    elif cmd == "LEFT":
        set_direction(-1, 0)
    elif cmd == "RIGHT":
        set_direction(1, 0)
    elif cmd == "A":
        st.session_state.color_idx = (st.session_state.color_idx + 1) % len(SNAKE_PALETTES)
    elif cmd == "V":
        st.session_state.speed_level = min(10, st.session_state.speed_level + 1)
    elif cmd == "B":
        st.session_state.speed_level = max(1, st.session_state.speed_level - 1)
    elif cmd == "R":
        novo_jogo()
    st.query_params.clear()

# Avança um tick se estiver em jogo
if not st.session_state.game_over:
    intervalo = max(0.08, 0.55 - (st.session_state.speed_level * 0.045))
    agora = time.time()
    if agora - st.session_state.last_tick >= intervalo:
        step_game()
        st.session_state.last_tick = agora

# Renderiza a imagem gerada pelo Pygame-CE
img_b64 = render_frame()

if st.session_state.game_over:
    st.error("🏁 **Fim de Jogo!** A cobrinha colidiu.")
    if st.button("🔄 Reiniciar Jogo", use_container_width=True, type="primary"):
        novo_jogo()
        st.rerun()

# Exibe o tabuleiro com listener nativo para Teclado, Clique do Mouse e Touch (Swipe/Tap)
st.markdown(
    f"""
    <div style="display:flex; justify-content:center; margin: 10px 0;">
        <img id="game-board" src="data:image/png;base64,{img_b64}"
             style="border-radius:12px; border:3px solid #334155; max-width:100%; cursor:pointer; touch-action:none;" />
    </div>
    """,
    unsafe_allow_html=True,
)

# Script JS invisível para capturar Teclas (Setas, A, V, B, R), Clique no canvas e Touch/Swipe
components.html(
    """
    <script>
    const doc = window.parent.document;

    function sendCmd(cmd) {
        const url = new URL(window.parent.location.href);
        url.searchParams.set('cmd', cmd);
        window.parent.history.replaceState({}, '', url);
        // Força o Streamlit a notar a interação via clique no botão oculto ou reload suave
        window.parent.location.href = url.toString();
    }

    // Evita múltiplos listeners após reruns
    if (!doc._snakeListenersAdded) {
        doc._snakeListenersAdded = true;

        // 1. Teclado
        doc.addEventListener('keydown', (e) => {
            const k = e.key;
            if (k === 'ArrowUp') { e.preventDefault(); sendCmd('UP'); }
            else if (k === 'ArrowDown') { e.preventDefault(); sendCmd('DOWN'); }
            else if (k === 'ArrowLeft') { e.preventDefault(); sendCmd('LEFT'); }
            else if (k === 'ArrowRight') { e.preventDefault(); sendCmd('RIGHT'); }
            else if (k.toLowerCase() === 'a') sendCmd('A');
            else if (k.toLowerCase() === 'v') sendCmd('V');
            else if (k.toLowerCase() === 'b') sendCmd('B');
            else if (k.toLowerCase() === 'r') sendCmd('R');
        });

        // 2. Clique do Mouse (direção relativa ao centro da imagem)
        doc.addEventListener('click', (e) => {
            if (e.target && e.target.id === 'game-board') {
                const rect = e.target.getBoundingClientRect();
                const dx = (e.clientX - rect.left) - rect.width / 2;
                const dy = (e.clientY - rect.top) - rect.height / 2;
                if (Math.abs(dx) > Math.abs(dy)) sendCmd(dx > 0 ? 'RIGHT' : 'LEFT');
                else sendCmd(dy > 0 ? 'DOWN' : 'UP');
            }
        });

        // 3. Touch / Swipe para celulares
        let tsX = 0, tsY = 0;
        doc.addEventListener('touchstart', (e) => {
            if (e.target && e.target.id === 'game-board') {
                tsX = e.touches[0].clientX;
                tsY = e.touches[0].clientY;
            }
        }, {passive: true});

        doc.addEventListener('touchend', (e) => {
            if (e.target && e.target.id === 'game-board') {
                const teX = e.changedTouches[0].clientX;
                const teY = e.changedTouches[0].clientY;
                const dx = teX - tsX;
                const dy = teY - tsY;
                if (Math.max(Math.abs(dx), Math.abs(dy)) > 15) {
                    if (Math.abs(dx) > Math.abs(dy)) sendCmd(dx > 0 ? 'RIGHT' : 'LEFT');
                    else sendCmd(dy > 0 ? 'DOWN' : 'UP');
                }
            }
        }, {passive: true});
    }
    </script>
    """,
    height=0,
)

# Controles em tela (Apoio para Touch / Mouse)
st.markdown("#### Controles Rápidos")
col_a, col_v, col_b, col_r = st.columns(4)
if col_a.button("🎨 Cor (A)", use_container_width=True):
    st.session_state.color_idx = (st.session_state.color_idx + 1) % len(SNAKE_PALETTES)
    st.rerun()
if col_v.button("⏩ + Vel (V)", use_container_width=True):
    st.session_state.speed_level = min(10, st.session_state.speed_level + 1)
    st.rerun()
if col_b.button("⏪ - Vel (B)", use_container_width=True):
    st.session_state.speed_level = max(1, st.session_state.speed_level - 1)
    st.rerun()
if col_r.button("🔄 Reiniciar (R)", use_container_width=True):
    novo_jogo()
    st.rerun()

# D-Pad para facilitar em dispositivos touch
_, mid_up, _ = st.columns([2, 1, 2])
if mid_up.button("⬆️", use_container_width=True):
    set_direction(0, -1)
    st.rerun()

l_col, d_col, r_col = st.columns([2, 1, 2])
if l_col.button("⬅️", use_container_width=True):
    set_direction(-1, 0)
    st.rerun()
if d_col.button("⬇️", use_container_width=True):
    set_direction(0, 1)
    st.rerun()
if r_col.button("➡️", use_container_width=True):
    set_direction(1, 0)
    st.rerun()

# Loop automático do Streamlit enquanto o jogo estiver ativo
if not st.session_state.game_over:
    time.sleep(0.12)
    st.rerun()
