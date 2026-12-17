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
st.markdown('<div class="subtitle">Setas: Mover | Tecla A: Trocar Cor | Tecla B: Reiniciar</div>', unsafe_allow_html=True)

# Estado da sessão com Pandas para registrar dados do jogo
if "historico" not in st.session_state:
    st.session_state.historico = pd.DataFrame(
        columns=["Modo", "Frutas Disponíveis", "Status"]
    )

# Barra lateral com informações das frutas e controles
with st.sidebar:
    st.header("🎮 Controles")
    st.markdown("""
    - **⬆️ ⬇️ ⬅️ ➡️**: Movimentar a cobrinha
    - **A**: Trocar a cor da cobrinha
    - **B**: Reiniciar o jogo imediatamente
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

# Componente HTML5/JS embutido no Streamlit com visual de labirinto 3D (sombras e relevo)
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
  }
  .hud {
    width: 480px;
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
  .hint {
    margin-top: 12px;
    font-size: 0.85rem;
    color: #95a5a6;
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

<div class="hint">Clique no tabuleiro se as teclas não responderem • Use <b>Setas</b>, <b>A</b> (cor) e <b>B</b> (reiniciar)</div>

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

  window.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();

    if (["arrowup", "arrowdown", "arrowleft", "arrowright"].includes(key)) {
      e.preventDefault();
    }

    if (key === "arrowup" && dy === 0) { nextDx = 0; nextDy = -1; }
    else if (key === "arrowdown" && dy === 0) { nextDx = 0; nextDy = 1; }
    else if (key === "arrowleft" && dx === 0) { nextDx = -1; nextDy = 0; }
    else if (key === "arrowright" && dx === 0) { nextDx = 1; nextDy = 0; }
    else if (key === "a") { changeColor(); }
    else if (key === "b") { resetGame(); }
  });

  // Inicia o jogo automaticamente
  resetGame();
</script>
</body>
</html>
"""

# Renderiza o jogo dentro da página Streamlit
components.html(game_html, height=620)
