import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

# Configuração da página
st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered"
)

# Estilo visual
st.markdown("""
    <style>
        .main-title {
            text-align: center;
            color: #2ecc71;
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 0;
        }
        .subtitle {
            text-align: center;
            color: #95a5a6;
            margin-top: 0;
            margin-bottom: 1.5rem;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🐍 Labirinto das Cobrinhas</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Joystick / Setas: Mover | Tecla A: Trocar Cor | Tecla B: Reiniciar</div>', unsafe_allow_html=True)

# Estado da sessão com Pandas para registrar dados do jogo
if "historico" not in st.session_state:
    st.session_state.historico = pd.DataFrame(
        columns=["Modo", "Frutas Disponíveis", "Status"]
    )

# Barra lateral com informações das frutas e controles
with st.sidebar:
    st.header("🎮 Controles")
    st.markdown("""
- **🕹️ Joystick Virtual** ou **⬆️ ⬇️ ⬅️ ➡️**: Movimentar a cobrinha
- **Botão / Tecla A**: Trocar a cor da cobrinha
- **Botão / Tecla B**: Reiniciar o jogo imediatamente
    """)
    st.divider()
    st.header("🍎 Frutas Variadas (1 pt cada)")
    df_frutas = pd.DataFrame([
        {"Fruta": "🍎 Maçã", "Pontos": 1, "Efeito": "Cresce +1"},
        {"Fruta": "🍌 Banana", "Pontos": 1, "Efeito": "Cresce +1"},
        {"Fruta": "🍇 Uva", "Pontos": 1, "Efeito": "Cresce +1"},
        {"Fruta": "🍓 Morango", "Pontos": 1, "Efeito": "Cresce +1"},
        {"Fruta": "🍊 Laranja", "Pontos": 1, "Efeito": "Cresce +1"},
    ])
    st.dataframe(df_frutas, hide_index=True, use_container_width=True)

    st.divider()
    st.header("🎨 Paleta de Cores (Tecla A)")
    st.caption("Verde Esmeralda → Azul Neon → Roxo → Laranja → Rosa")

# Componente HTML5/JS embutido no Streamlit com visual de labirinto 3D + Joystick
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
  body {
    margin: 0;
    padding: 10px;
    background: #0e1117;
    color: #fff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    user-select: none;
    -webkit-user-select: none;
  }
  .hud {
    width: 480px;
    max-width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #1c212b;
    padding: 10px 18px;
    border-radius: 10px;
    margin-bottom: 12px;
    border: 1px solid #2d3545;
    box-shadow: 0 4px 12px rgba(0,0,0,0.4);
  }
  .score-box { font-size: 1.2rem; font-weight: bold; color: #2ecc71; }
  .color-badge {
    font-size: 0.9rem;
    padding: 4px 10px;
    border-radius: 20px;
    background: #2c3e50;
  }
  .canvas-wrapper {
    position: relative;
    perspective: 800px;
  }
  canvas {
    background: #141923;
    border: 4px solid #34495e;
    border-radius: 8px;
    box-shadow: 0 18px 35px rgba(0,0,0,0.65);
    transform: rotateX(8deg);
    transition: transform 0.2s ease;
    outline: none;
    max-width: 100%;
    height: auto;
  }
  .overlay {
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: rgba(14, 17, 23, 0.88);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
    text-align: center;
    z-index: 10;
  }
  .overlay h2 {
    color: #e74c3c;
    font-size: 2.2rem;
    margin: 0 0 10px 0;
  }
  .overlay p {
    font-size: 1.2rem;
    margin: 0 0 20px 0;
    color: #ecf0f1;
  }
  .btn-restart {
    background: #2ecc71;
    color: #0e1117;
    border: none;
    padding: 12px 28px;
    font-size: 1.1rem;
    font-weight: bold;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: 0 4px 0 #27ae60;
    transition: all 0.1s ease;
  }
  .btn-restart:hover { background: #27ae60; color: #fff; }
  .btn-restart:active { transform: translateY(3px); box-shadow: none; }

  /* Painel do Controle / Joystick */
  .controller {
    width: 480px;
    max-width: 100%;
    margin-top: 18px;
    padding: 14px 28px;
    background: #1c212b;
    border: 1px solid #2d3545;
    border-radius: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 8px 20px rgba(0,0,0,0.45);
  }

  .joystick-base {
    position: relative;
    width: 112px;
    height: 112px;
    border-radius: 50%;
    background: radial-gradient(circle at center, #141923 40%, #242b38 100%);
    border: 3px solid #34495e;
    box-shadow: inset 0 4px 12px rgba(0,0,0,0.7);
    touch-action: none;
    cursor: grab;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .joystick-base:active {
    cursor: grabbing;
  }
  .joystick-stick {
    width: 46px;
    height: 46px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #4cd180, #1e8449);
    border: 2px solid #2ecc71;
    box-shadow: 0 4px 10px rgba(0,0,0,0.6);
    transform: translate(0px, 0px);
    transition: transform 0.08s ease-out;
    pointer-events: none;
  }
  .joystick-stick.dragging {
    transition: none;
  }

  .action-buttons {
    display: flex;
    gap: 18px;
    align-items: center;
  }
  .action-btn {
    width: 58px;
    height: 58px;
    border-radius: 50%;
    border: none;
    color: #fff;
    font-size: 1.2rem;
    font-weight: bold;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    transition: transform 0.08s ease, box-shadow 0.08s ease;
  }
  .action-btn span {
    font-size: 0.65rem;
    font-weight: normal;
    opacity: 0.9;
  }
  .btn-a {
    background: #3498db;
    box-shadow: 0 5px 0 #1f618d;
  }
  .btn-b {
    background: #e74c3c;
    box-shadow: 0 5px 0 #922b21;
  }
  .action-btn:active {
    transform: translateY(4px);
    box-shadow: 0 1px 0 rgba(0,0,0,0.5);
  }

  .hint {
    margin-top: 12px;
    font-size: 0.85rem;
    color: #95a5a6;
    text-align: center;
  }
</style>
</head>
<body>

<div class="hud">
  <div class="score-box">Placar: <span id="score">0</span></div>
  <div class="color-badge" id="colorName">Cor: Verde</div>
  <div style="font-size: 0.9rem; color: #bdc3c7;">Recorde: <span id="highScore">0</span></div>
</div>

<div class="canvas-wrapper">
  <canvas id="gameCanvas" width="480" height="480" tabindex="0"></canvas>
  <div class="overlay" id="gameOverOverlay">
    <h2>Fim de Jogo!</h2>
    <p>Placar Final: <strong id="finalScore">0</strong></p>
    <button class="btn-restart" onclick="resetGame()">🔄 Reiniciar Jogo (B)</button>
  </div>
</div>

<div class="controller">
  <div class="joystick-base" id="joystickBase" aria-label="Joystick direcional">
    <div class="joystick-stick" id="joystickStick"></div>
  </div>
  <div class="action-buttons">
    <button class="action-btn btn-a" id="btnA" title="Trocar Cor (A)">
      A
      <span>Cor</span>
    </button>
    <button class="action-btn btn-b" id="btnB" title="Reiniciar (B)">
      B
      <span>Reset</span>
    </button>
  </div>
</div>

<div class="hint">Arraste o <b>joystick</b> ou use as <b>Setas</b> • <b>A</b> (cor) e <b>B</b> (reiniciar)</div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const highScoreEl = document.getElementById("highScore");
  const finalScoreEl = document.getElementById("finalScore");
  const colorNameEl = document.getElementById("colorName");
  const overlay = document.getElementById("gameOverOverlay");

  const GRID = 20;
  const TILE = canvas.width / GRID;

  const COLORS = [
    { name: "Verde", head: "#2ecc71", body: "#27ae60", border: "#1e8449" },
    { name: "Azul Neon", head: "#3498db", body: "#2980b9", border: "#1f618d" },
    { name: "Roxo", head: "#9b59b6", body: "#8e44ad", border: "#6c3483" },
    { name: "Laranja", head: "#e67e22", body: "#d35400", border: "#a04000" },
    { name: "Rosa", head: "#ff6b9d", body: "#e84393", border: "#b33971" }
  ];

  const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊"];

  // Paredes internas simples do labirinto (evitam o centro inicial)
  const WALLS = [
    {x: 4, y: 4}, {x: 5, y: 4}, {x: 6, y: 4},
    {x: 13, y: 4}, {x: 14, y: 4}, {x: 15, y: 4},
    {x: 4, y: 15}, {x: 5, y: 15}, {x: 6, y: 15},
    {x: 13, y: 15}, {x: 14, y: 15}, {x: 15, y: 15}
  ];

  let snake, dx, dy, nextDx, nextDy, fruit, score, highScore = 0;
  let colorIndex = 0;
  let gameOver = false;
  let loopInterval;

  function setDirection(dirX, dirY) {
    if (dirX !== 0 && dx === 0) {
      nextDx = dirX;
      nextDy = 0;
    } else if (dirY !== 0 && dy === 0) {
      nextDx = 0;
      nextDy = dirY;
    }
  }

  function isWall(x, y) {
    return WALLS.some(w => w.x === x && w.y === y);
  }

  function spawnFruit() {
    let valid = false;
    let fx, fy;
    while (!valid) {
      fx = Math.floor(Math.random() * GRID);
      fy = Math.floor(Math.random() * GRID);
      const onSnake = snake.some(seg => seg.x === fx && seg.y === fy);
      if (!onSnake && !isWall(fx, fy)) {
        valid = true;
      }
    }
    const emoji = FRUITS[Math.floor(Math.random() * FRUITS.length)];
    fruit = { x: fx, y: fy, emoji };
  }

  function resetGame() {
    snake = [
      { x: 10, y: 10 },
      { x: 9, y: 10 },
      { x: 8, y: 10 }
    ];
    dx = 1; dy = 0;
    nextDx = 1; nextDy = 0;
    score = 0;
    gameOver = false;
    scoreEl.textContent = score;
    overlay.style.display = "none";
    spawnFruit();
    if (loopInterval) clearInterval(loopInterval);
    loopInterval = setInterval(gameLoop, 130);
    canvas.focus();
    draw();
  }

  function changeColor() {
    colorIndex = (colorIndex + 1) % COLORS.length;
    colorNameEl.textContent = "Cor: " + COLORS[colorIndex].name;
    draw();
  }

  function triggerGameOver() {
    gameOver = true;
    clearInterval(loopInterval);
    if (score > highScore) {
      highScore = score;
      highScoreEl.textContent = highScore;
    }
    finalScoreEl.textContent = score;
    overlay.style.display = "flex";
  }

  function update() {
    if (gameOver) return;

    dx = nextDx;
    dy = nextDy;

    let head = { x: snake[0].x + dx, y: snake[0].y + dy };

    // Atravessa bordas externas para manter o foco no labirinto e na colisão própria
    if (head.x < 0) head.x = GRID - 1;
    if (head.x >= GRID) head.x = 0;
    if (head.y < 0) head.y = GRID - 1;
    if (head.y >= GRID) head.y = 0;

    // Colisão com a própria cobrinha ou parede do labirinto
    if (snake.some(seg => seg.x === head.x && seg.y === head.y) || isWall(head.x, head.y)) {
      triggerGameOver();
      return;
    }

    snake.unshift(head);

    if (head.x === fruit.x && head.y === fruit.y) {
      score += 1;
      scoreEl.textContent = score;
      spawnFruit();
    } else {
      snake.pop();
    }
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Grade sutil
    ctx.strokeStyle = "#1f2735";
    ctx.lineWidth = 1;
    for (let i = 0; i <= GRID; i++) {
      ctx.beginPath();
      ctx.moveTo(i * TILE, 0);
      ctx.lineTo(i * TILE, canvas.height);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * TILE);
      ctx.lineTo(canvas.width, i * TILE);
      ctx.stroke();
    }

    // Paredes do labirinto com relevo 3D
    WALLS.forEach(w => {
      ctx.fillStyle = "#2c3e50";
      ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE);
      ctx.fillStyle = "#3e5871";
      ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE - 4);
      ctx.strokeStyle = "#1a252f";
      ctx.strokeRect(w.x * TILE, w.y * TILE, TILE, TILE);
    });

    // Fruta variada
    ctx.font = `${TILE - 4}px Arial`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.emoji, fruit.x * TILE + TILE / 2, fruit.y * TILE + TILE / 2 + 1);

    // Cobrinha com efeito de profundidade
    const palette = COLORS[colorIndex];
    snake.forEach((seg, index) => {
      const px = seg.x * TILE;
      const py = seg.y * TILE;

      // Sombra inferior (efeito 3D)
      ctx.fillStyle = "rgba(0,0,0,0.4)";
      ctx.fillRect(px + 2, py + 4, TILE - 2, TILE - 2);

      // Corpo / Cabeça
      ctx.fillStyle = index === 0 ? palette.head : palette.body;
      ctx.fillRect(px + 1, py + 1, TILE - 2, TILE - 2);
      ctx.strokeStyle = palette.border;
      ctx.lineWidth = 1.5;
      ctx.strokeRect(px + 1, py + 1, TILE - 2, TILE - 2);

      // Olhos na cabeça
      if (index === 0) {
        ctx.fillStyle = "#fff";
        ctx.beginPath();
        ctx.arc(px + TILE * 0.35, py + TILE * 0.35, 2.5, 0, Math.PI * 2);
        ctx.arc(px + TILE * 0.65, py + TILE * 0.35, 2.5, 0, Math.PI * 2);
        ctx.fill();
      }
    });
  }

  function gameLoop() {
    update();
    draw();
  }

  // Controle por teclado
  window.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();

    if (["arrowup", "arrowdown", "arrowleft", "arrowright"].includes(key)) {
      e.preventDefault();
    }

    if (key === "arrowup") setDirection(0, -1);
    else if (key === "arrowdown") setDirection(0, 1);
    else if (key === "arrowleft") setDirection(-1, 0);
    else if (key === "arrowright") setDirection(1, 0);
    else if (key === "a") changeColor();
    else if (key === "b") resetGame();
  });

  // Botões físicos A e B do controle
  document.getElementById("btnA").addEventListener("click", changeColor);
  document.getElementById("btnB").addEventListener("click", resetGame);

  // Lógica do Joystick Virtual (funciona com mouse e touch via Pointer Events)
  const joyBase = document.getElementById("joystickBase");
  const joyStick = document.getElementById("joystickStick");
  let isDragging = false;
  let maxRadius = 32;

  function handleJoystickMove(clientX, clientY) {
    const rect = joyBase.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;

    let deltaX = clientX - centerX;
    let deltaY = clientY - centerY;
    const distance = Math.hypot(deltaX, deltaY);

    if (distance > maxRadius) {
      deltaX = (deltaX / distance) * maxRadius;
      deltaY = (deltaY / distance) * maxRadius;
    }

    joyStick.style.transform = `translate(${deltaX}px, ${deltaY}px)`;

    // Zona morta mínima para evitar trocas acidentais
    if (distance > 12) {
      if (Math.abs(deltaX) > Math.abs(deltaY)) {
        setDirection(deltaX > 0 ? 1 : -1, 0);
      } else {
        setDirection(0, deltaY > 0 ? 1 : -1);
      }
    }
  }

  function resetJoystick() {
    isDragging = false;
    joyStick.classList.remove("dragging");
    joyStick.style.transform = "translate(0px, 0px)";
  }

  joyBase.addEventListener("pointerdown", (e) => {
    isDragging = true;
    joyStick.classList.add("dragging");
    joyBase.setPointerCapture(e.pointerId);
    handleJoystickMove(e.clientX, e.clientY);
  });

  joyBase.addEventListener("pointermove", (e) => {
    if (!isDragging) return;
    handleJoystickMove(e.clientX, e.clientY);
  });

  joyBase.addEventListener("pointerup", resetJoystick);
  joyBase.addEventListener("pointercancel", resetJoystick);

  // Inicia o jogo automaticamente
  resetGame();
</script>
</body>
</html>
"""

# Renderiza o jogo dentro da página Streamlit (altura ajustada para incluir o joystick)
components.html(game_html, height=760)
