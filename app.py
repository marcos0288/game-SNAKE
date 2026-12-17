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
st.markdown('<div class="subtitle">Joystick 8 Direções / Setas: Mover | Tecla A: Trocar Cor | Tecla B: Reiniciar</div>', unsafe_allow_html=True)

# Estado da sessão com Pandas para registrar dados do jogo
if "historico" not in st.session_state:
    st.session_state.historico = pd.DataFrame(
        columns=["Modo", "Frutas Disponíveis", "Status"]
    )

# Barra lateral com informações das frutas e controles
with st.sidebar:
    st.header("🎮 Controles")
    st.markdown("""
- **🕹️ Joystick Virtual (8 direções)** ou **⬆️ ⬇️ ⬅️ ➡️**: Movimentar a cobrinha (inclui diagonais pelo joystick)
- **Botão / Tecla A**: Trocar a cor da cobrinha
- **Botão / Tecla B**: Reiniciar o jogo imediatamente
- **⚡ Velocidade Gradual**: Começa lento (Nível 1) e sobe +1 nível a cada fruta
- **✨ Movimento Fluido**: Deslizamento contínuo a 60 FPS com fila de comandos
    """)
    st.divider()
    st.header("🍎 Frutas Variadas (1 pt cada)")
    df_frutas = pd.DataFrame([
        {"Fruta": "🍎 Maçã", "Pontos": 1, "Efeito": "Cresce +1 e +1 Nível"},
        {"Fruta": "🍌 Banana", "Pontos": 1, "Efeito": "Cresce +1 e +1 Nível"},
        {"Fruta": "🍇 Uva", "Pontos": 1, "Efeito": "Cresce +1 e +1 Nível"},
        {"Fruta": "🍓 Morango", "Pontos": 1, "Efeito": "Cresce +1 e +1 Nível"},
        {"Fruta": "🍊 Laranja", "Pontos": 1, "Efeito": "Cresce +1 e +1 Nível"},
    ])
    st.dataframe(df_frutas, hide_index=True, use_container_width=True)

    st.divider()
    st.header("🎨 Paleta de Cores (Tecla A)")
    st.caption("Verde Esmeralda → Azul Neon → Roxo → Laranja → Rosa")

# Componente HTML5/JS embutido no Streamlit com tela maior, visual 3D, 8 direções, velocidade gradual e movimento fluido
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
  body {
    margin: 0;
    padding: 12px;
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
    width: 600px;
    max-width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #1c212b;
    padding: 12px 20px;
    border-radius: 10px;
    margin-bottom: 14px;
    border: 1px solid #2d3545;
    box-shadow: 0 4px 12px rgba(0,0,0,0.4);
    gap: 10px;
    flex-wrap: wrap;
  }
  .score-box { font-size: 1.2rem; font-weight: bold; color: #2ecc71; }
  .level-badge {
    font-size: 0.95rem;
    font-weight: bold;
    padding: 4px 12px;
    border-radius: 20px;
    background: #1f3a2d;
    color: #58d68d;
    border: 1px solid #2ecc7155;
  }
  .color-badge {
    font-size: 0.95rem;
    padding: 4px 12px;
    border-radius: 20px;
    background: #2c3e50;
  }
  .canvas-wrapper {
    position: relative;
    perspective: 900px;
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
    font-size: 2.4rem;
    margin: 0 0 10px 0;
  }
  .overlay p {
    font-size: 1.25rem;
    margin: 0 0 8px 0;
    color: #ecf0f1;
  }
  .overlay .final-level {
    font-size: 1rem;
    color: #58d68d;
    margin-bottom: 20px;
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
    width: 600px;
    max-width: 100%;
    margin-top: 18px;
    padding: 14px 32px;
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
    width: 120px;
    height: 120px;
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
    width: 48px;
    height: 48px;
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
    width: 62px;
    height: 62px;
    border-radius: 50%;
    border: none;
    color: #fff;
    font-size: 1.25rem;
    font-weight: bold;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    transition: transform 0.08s ease, box-shadow 0.08s ease;
  }
  .action-btn span {
    font-size: 0.68rem;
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
  <div class="level-badge">Velocidade: Nível <span id="level">1</span></div>
  <div class="color-badge" id="colorName">Cor: Verde</div>
  <div style="font-size: 0.95rem; color: #bdc3c7;">Recorde: <span id="highScore">0</span></div>
</div>

<div class="canvas-wrapper">
  <canvas id="gameCanvas" width="600" height="600" tabindex="0"></canvas>
  <div class="overlay" id="gameOverOverlay">
    <h2>Fim de Jogo!</h2>
    <p>Placar Final: <strong id="finalScore">0</strong></p>
    <div class="final-level">Velocidade alcançada: Nível <strong id="finalLevel">1</strong></div>
    <button class="btn-restart" onclick="resetGame()">🔄 Reiniciar Jogo (B)</button>
  </div>
</div>

<div class="controller">
  <div class="joystick-base" id="joystickBase" aria-label="Joystick direcional de 8 direções">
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

<div class="hint">Arraste o <b>joystick</b> em 8 direções ou use as <b>Setas</b> • <b>A</b> (cor) e <b>B</b> (reiniciar)</div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const levelEl = document.getElementById("level");
  const finalLevelEl = document.getElementById("finalLevel");
  const highScoreEl = document.getElementById("highScore");
  const finalScoreEl = document.getElementById("finalScore");
  const colorNameEl = document.getElementById("colorName");
  const overlay = document.getElementById("gameOverOverlay");

  const GRID = 24;
  const TILE = canvas.width / GRID;

  // Configuração de velocidade gradual (começa lento no nível 1 e sobe +1 nível por fruta)
  const BASE_DELAY_MS = 230;
  const MIN_DELAY_MS = 55;
  const STEP_MS_PER_LEVEL = 6;

  const COLORS = [
    { name: "Verde", head: "#2ecc71", body: "#27ae60", border: "#1e8449" },
    { name: "Azul Neon", head: "#3498db", body: "#2980b9", border: "#1f618d" },
    { name: "Roxo", head: "#9b59b6", body: "#8e44ad", border: "#6c3483" },
    { name: "Laranja", head: "#e67e22", body: "#d35400", border: "#a04000" },
    { name: "Rosa", head: "#ff6b9d", body: "#e84393", border: "#b33971" }
  ];

  const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊"];

  // Paredes internas ajustadas para a grade 24x24 (evitam o centro inicial)
  const WALLS = [
    {x: 5, y: 5}, {x: 6, y: 5}, {x: 7, y: 5},
    {x: 16, y: 5}, {x: 17, y: 5}, {x: 18, y: 5},
    {x: 5, y: 18}, {x: 6, y: 18}, {x: 7, y: 18},
    {x: 16, y: 18}, {x: 17, y: 18}, {x: 18, y: 18}
  ];

  let snake, prevSnake, dx, dy, inputQueue, fruit, score, level, highScore = 0;
  let colorIndex = 0;
  let gameOver = false;
  let stepElapsed = 0;
  let lastFrameTime = null;
  let animFrameId = null;

  function getDelayForLevel(currentLevel) {
    const calculated = BASE_DELAY_MS - (currentLevel - 1) * STEP_MS_PER_LEVEL;
    return Math.max(MIN_DELAY_MS, calculated);
  }

  // Enfileira direção em 8 direções evitando inversão direta de 180° e duplicatas consecutivas
  function queueDirection(dirX, dirY) {
    if (dirX === 0 && dirY === 0) return;

    const lastQueued = inputQueue.length > 0 ? inputQueue[inputQueue.length - 1] : { dx, dy };
    const isSameAsLast = (dirX === lastQueued.dx && dirY === lastQueued.dy);
    const isDirectReverse = (dirX === -lastQueued.dx && dirY === -lastQueued.dy);

    if (!isSameAsLast && !isDirectReverse && inputQueue.length < 3) {
      inputQueue.push({ dx: dirX, dy: dirY });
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
      { x: 12, y: 12 },
      { x: 11, y: 12 },
      { x: 10, y: 12 }
    ];
    prevSnake = snake.map(seg => ({ ...seg }));
    dx = 1; dy = 0;
    inputQueue = [];
    score = 0;
    level = 1;
    gameOver = false;
    stepElapsed = 0;
    lastFrameTime = performance.now();

    scoreEl.textContent = score;
    levelEl.textContent = level;
    overlay.style.display = "none";
    spawnFruit();

    if (animFrameId) cancelAnimationFrame(animFrameId);
    canvas.focus();
    draw(1);
    animFrameId = requestAnimationFrame(renderLoop);
  }

  function changeColor() {
    colorIndex = (colorIndex + 1) % COLORS.length;
    colorNameEl.textContent = "Cor: " + COLORS[colorIndex].name;
    const progress = Math.min(1, stepElapsed / getDelayForLevel(level));
    draw(progress);
  }

  function triggerGameOver() {
    gameOver = true;
    if (animFrameId) cancelAnimationFrame(animFrameId);
    if (score > highScore) {
      highScore = score;
      highScoreEl.textContent = highScore;
    }
    finalScoreEl.textContent = score;
    finalLevelEl.textContent = level;
    draw(1);
    overlay.style.display = "flex";
  }

  function stepGrid() {
    prevSnake = snake.map(seg => ({ ...seg }));

    if (inputQueue.length > 0) {
      const nextDir = inputQueue.shift();
      dx = nextDir.dx;
      dy = nextDir.dy;
    }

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
      level += 1; // Sobe +1 nível de velocidade a cada fruta coletada
      scoreEl.textContent = score;
      levelEl.textContent = level;
      spawnFruit();
      // Garante que prevSnake tenha tamanho compatível ao crescer
      prevSnake.push({ ...prevSnake[prevSnake.length - 1] });
    } else {
      snake.pop();
    }
  }

  // Calcula posição interpolada evitando salto visual ao atravessar as bordas (wrap-around)
  function getInterpolatedPos(prevSeg, currSeg, alpha) {
    let diffX = currSeg.x - prevSeg.x;
    let diffY = currSeg.y - prevSeg.y;

    if (Math.abs(diffX) > 1) {
      return { x: currSeg.x, y: prevSeg.y + diffY * alpha };
    }
    if (Math.abs(diffY) > 1) {
      return { x: prevSeg.x + diffX * alpha, y: currSeg.y };
    }

    return {
      x: prevSeg.x + diffX * alpha,
      y: prevSeg.y + diffY * alpha
    };
  }

  function draw(alpha) {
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

    // Fruta variada com leve pulsação suave
    const pulse = 1 + Math.sin(performance.now() / 180) * 0.06;
    ctx.save();
    ctx.translate(fruit.x * TILE + TILE / 2, fruit.y * TILE + TILE / 2 + 1);
    ctx.scale(pulse, pulse);
    ctx.font = `${TILE - 4}px Arial`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.emoji, 0, 0);
    ctx.restore();

    // Cobrinha com interpolação suave e efeito de profundidade 3D
    const palette = COLORS[colorIndex];
    snake.forEach((seg, index) => {
      const prevSeg = prevSnake[index] || seg;
      const interp = gameOver ? seg : getInterpolatedPos(prevSeg, seg, alpha);
      const px = interp.x * TILE;
      const py = interp.y * TILE;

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
        ctx.arc(px + TILE * 0.35, py + TILE * 0.35, 2.8, 0, Math.PI * 2);
        ctx.arc(px + TILE * 0.65, py + TILE * 0.35, 2.8, 0, Math.PI * 2);
        ctx.fill();
      }
    });
  }

  function renderLoop(now) {
    if (gameOver) return;
    if (!lastFrameTime) lastFrameTime = now;
    const dt = now - lastFrameTime;
    lastFrameTime = now;

    stepElapsed += dt;
    const currentDelay = getDelayForLevel(level);

    while (stepElapsed >= currentDelay && !gameOver) {
      stepElapsed -= currentDelay;
      stepGrid();
    }

    if (!gameOver) {
      const alpha = Math.min(1, stepElapsed / getDelayForLevel(level));
      draw(alpha);
      animFrameId = requestAnimationFrame(renderLoop);
    }
  }

  // Controle por teclado (setas + diagonais com Q/E/Z/C)
  window.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();

    if (["arrowup", "arrowdown", "arrowleft", "arrowright"].includes(key)) {
      e.preventDefault();
    }

    if (key === "arrowup") queueDirection(0, -1);
    else if (key === "arrowdown") queueDirection(0, 1);
    else if (key === "arrowleft") queueDirection(-1, 0);
    else if (key === "arrowright") queueDirection(1, 0);
    else if (key === "q") queueDirection(-1, -1);
    else if (key === "e") queueDirection(1, -1);
    else if (key === "z") queueDirection(-1, 1);
    else if (key === "c") queueDirection(1, 1);
    else if (key === "a") changeColor();
    else if (key === "b") resetGame();
  });

  // Botões físicos A e B do controle
  document.getElementById("btnA").addEventListener("click", changeColor);
  document.getElementById("btnB").addEventListener("click", resetGame);

  // Lógica do Joystick Virtual em 8 direções (setores de 45°)
  const joyBase = document.getElementById("joystickBase");
  const joyStick = document.getElementById("joystickStick");
  let isDragging = false;
  let maxRadius = 35;
  let lastJoyDirKey = "";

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

    if (distance > 12) {
      const angleDeg = (Math.atan2(deltaY, deltaX) * 180) / Math.PI;
      const sector = Math.round(angleDeg / 45);

      const directionMap = {
        0:  [1, 0],
        1:  [1, 1],
        2:  [0, 1],
        3:  [-1, 1],
        4:  [-1, 0],
        "-4": [-1, 0],
        "-3": [-1, -1],
        "-2": [0, -1],
        "-1": [1, -1]
      };

      const chosen = directionMap[sector];
      if (chosen) {
        const dirKey = `${chosen[0]},${chosen[1]}`;
        if (dirKey !== lastJoyDirKey) {
          lastJoyDirKey = dirKey;
          queueDirection(chosen[0], chosen[1]);
        }
      }
    } else {
      lastJoyDirKey = "";
    }
  }

  function resetJoystick() {
    isDragging = false;
    lastJoyDirKey = "";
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

# Renderiza o jogo dentro da página Streamlit com área maior para o tabuleiro de 600x600 e controle
components.html(game_html, height=900)
