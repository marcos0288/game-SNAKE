Aqui está a atualização mantendo toda a base do seu app Streamlit + Pandas + tela de `600x600` + joystick em 8 direções + botões A/B + movimento fluido, agora com as novas regras de fases, velocidades mais lentas e graduais, e contagem exata de barreiras:

* **Novos requisitos de fases:**
* **Fase 1 (0–4 pts):** *Labirinto Inicial* — layout leve e agradável com **4 barreiras**.
* **Fase 2 (5+ pts):** *Deserto Laranja* — **5 barreiras** (+1 barreira).
* **Fase 3 (10+ pts):** *Gelo Azul* — **6 barreiras** (+1 barreira).
* **Fase 4 (15+ pts):** *Natureza* — **7 barreiras** (+1 barreira), com visual verde/folhagem.


* **Velocidades mais lentas e progressão gradual:** o intervalo base começa maior (`245ms`), os bônus de troca de fase são suaves (`6ms` por nova fase) e a redução por nível é bem gradual (`2.2ms` por nível, com piso de `85ms`).
* **Barreiras iniciais (4) e acréscimo de +1 a cada mudança de fase:** começam espaçadas e confortáveis no primeiro estágio, ganhando exatamente uma barreira a cada transição de fase.

```python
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
- **🐢 Velocidade Lenta e Gradual**: Começa suave e sobe devagar a cada fruta
- **🏜️ Fase 2 (5+ pts)**: Deserto Laranja (5 barreiras)
- **❄️ Fase 3 (10+ pts)**: Gelo Azul (6 barreiras)
- **🌿 Fase 4 (15+ pts)**: Natureza (7 barreiras)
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

# Componente HTML5/JS embutido no Streamlit com 4 fases, velocidades graduais e +1 barreira por fase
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
    transition: background 0.5s ease;
  }
  body.desert-theme {
    background: #170e07;
  }
  body.ice-theme {
    background: #06111c;
  }
  body.nature-theme {
    background: #07170e;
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
    transition: background 0.4s ease, border-color 0.4s ease;
  }
  body.desert-theme .hud {
    background: #2b1a0e;
    border-color: #8c4619;
  }
  body.ice-theme .hud {
    background: #0d2236;
    border-color: #1d6fa5;
  }
  body.nature-theme .hud {
    background: #0e2919;
    border-color: #277a48;
  }
  .score-box { font-size: 1.2rem; font-weight: bold; color: #2ecc71; }
  body.desert-theme .score-box { color: #ffb347; }
  body.ice-theme .score-box { color: #7dd3fc; }
  body.nature-theme .score-box { color: #86efac; }
  .phase-badge {
    font-size: 0.9rem;
    font-weight: bold;
    padding: 4px 12px;
    border-radius: 20px;
    background: #223347;
    color: #7fb3d5;
    border: 1px solid #3498db55;
  }
  body.desert-theme .phase-badge {
    background: #5c280a;
    color: #ff9e44;
    border-color: #ff7b0088;
  }
  body.ice-theme .phase-badge {
    background: #0c3b5e;
    color: #bae6fd;
    border-color: #38bdf888;
  }
  body.nature-theme .phase-badge {
    background: #144527;
    color: #bbf7d0;
    border-color: #4ade8088;
  }
  .level-badge {
    font-size: 0.95rem;
    font-weight: bold;
    padding: 4px 12px;
    border-radius: 20px;
    background: #1f3a2d;
    color: #58d68d;
    border: 1px solid #2ecc7155;
  }
  body.desert-theme .level-badge {
    background: #4a2108;
    color: #ffc278;
    border-color: #e67e2266;
  }
  body.ice-theme .level-badge {
    background: #0b334f;
    color: #93c5fd;
    border-color: #38bdf866;
  }
  body.nature-theme .level-badge {
    background: #123d23;
    color: #a7f3d0;
    border-color: #34d39966;
  }
  .color-badge {
    font-size: 0.95rem;
    padding: 4px 12px;
    border-radius: 20px;
    background: #2c3e50;
  }
  body.desert-theme .color-badge {
    background: #47220a;
    color: #ffd6a5;
  }
  body.ice-theme .color-badge {
    background: #0f3654;
    color: #e0f2fe;
  }
  body.nature-theme .color-badge {
    background: #164227;
    color: #dcfce7;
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
    transition: transform 0.2s ease, border-color 0.4s ease, box-shadow 0.4s ease;
    outline: none;
    max-width: 100%;
    height: auto;
  }
  body.desert-theme canvas {
    border-color: #d35400;
    box-shadow: 0 18px 35px rgba(211, 84, 0, 0.28);
  }
  body.ice-theme canvas {
    border-color: #0284c7;
    box-shadow: 0 18px 35px rgba(56, 189, 248, 0.28);
  }
  body.nature-theme canvas {
    border-color: #16a34a;
    box-shadow: 0 18px 35px rgba(34, 197, 94, 0.26);
  }
  .phase-banner {
    position: absolute;
    top: 18px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(211, 84, 0, 0.92);
    color: #fff8ee;
    padding: 8px 18px;
    border-radius: 20px;
    font-weight: bold;
    font-size: 0.95rem;
    letter-spacing: 0.4px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.5);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.35s ease, background 0.35s ease;
    z-index: 8;
    white-space: nowrap;
  }
  .phase-banner.ice-banner {
    background: rgba(2, 132, 199, 0.94);
    color: #f0f9ff;
  }
  .phase-banner.nature-banner {
    background: rgba(21, 128, 61, 0.94);
    color: #f0fdf4;
  }
  .phase-banner.show {
    opacity: 1;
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
  body.desert-theme .overlay {
    background: rgba(23, 14, 7, 0.9);
  }
  body.ice-theme .overlay {
    background: rgba(6, 17, 28, 0.9);
  }
  body.nature-theme .overlay {
    background: rgba(7, 23, 14, 0.9);
  }
  .overlay h2 {
    color: #e74c3c;
    font-size: 2.4rem;
    margin: 0 0 10px 0;
  }
  body.desert-theme .overlay h2 {
    color: #ff7b29;
  }
  body.ice-theme .overlay h2 {
    color: #38bdf8;
  }
  body.nature-theme .overlay h2 {
    color: #4ade80;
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
  body.desert-theme .overlay .final-level {
    color: #ffb347;
  }
  body.ice-theme .overlay .final-level {
    color: #7dd3fc;
  }
  body.nature-theme .overlay .final-level {
    color: #86efac;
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
    transition: background 0.4s ease, border-color 0.4s ease;
  }
  body.desert-theme .controller {
    background: #2b1a0e;
    border-color: #8c4619;
  }
  body.ice-theme .controller {
    background: #0d2236;
    border-color: #1d6fa5;
  }
  body.nature-theme .controller {
    background: #0e2919;
    border-color: #277a48;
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
  body.desert-theme .joystick-base {
    background: radial-gradient(circle at center, #24150a 40%, #3d2310 100%);
    border-color: #b85d19;
  }
  body.ice-theme .joystick-base {
    background: radial-gradient(circle at center, #091b2b 40%, #133554 100%);
    border-color: #0284c7;
  }
  body.nature-theme .joystick-base {
    background: radial-gradient(circle at center, #0a2114 40%, #143d24 100%);
    border-color: #16a34a;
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
  body.desert-theme .joystick-stick {
    background: radial-gradient(circle at 35% 35%, #ffa94d, #c2410c);
    border-color: #ff8c24;
  }
  body.ice-theme .joystick-stick {
    background: radial-gradient(circle at 35% 35%, #7dd3fc, #0369a1);
    border-color: #38bdf8;
  }
  body.nature-theme .joystick-stick {
    background: radial-gradient(circle at 35% 35%, #86efac, #15803d);
    border-color: #4ade80;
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
  <div class="phase-badge">Fase <span id="phaseNum">1</span>: <span id="phaseName">Inicial</span></div>
  <div class="level-badge">Vel: Nível <span id="level">1</span></div>
  <div class="color-badge" id="colorName">Cor: Verde</div>
  <div style="font-size: 0.95rem; color: #bdc3c7;">Recorde: <span id="highScore">0</span></div>
</div>

<div class="canvas-wrapper">
  <div class="phase-banner" id="phaseBanner">🏜️ FASE 2: DESERTO LARANJA!</div>
  <canvas id="gameCanvas" width="600" height="600" tabindex="0"></canvas>
  <div class="overlay" id="gameOverOverlay">
    <h2>Fim de Jogo!</h2>
    <p>Placar Final: <strong id="finalScore">0</strong></p>
    <div class="final-level">Fase <strong id="finalPhase">1</strong> • Velocidade: Nível <strong id="finalLevel">1</strong></div>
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

<div class="hint">Arraste o <b>joystick</b> em 8 direções ou use as <b>Setas</b> • <b>A</b> (cor) e <b>B</b> (reiniciar) • <b>5 pts</b> Deserto • <b>10 pts</b> Gelo • <b>15 pts</b> Natureza</div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const phaseNumEl = document.getElementById("phaseNum");
  const phaseNameEl = document.getElementById("phaseName");
  const finalPhaseEl = document.getElementById("finalPhase");
  const phaseBannerEl = document.getElementById("phaseBanner");
  const levelEl = document.getElementById("level");
  const finalLevelEl = document.getElementById("finalLevel");
  const highScoreEl = document.getElementById("highScore");
  const finalScoreEl = document.getElementById("finalScore");
  const colorNameEl = document.getElementById("colorName");
  const overlay = document.getElementById("gameOverOverlay");

  const GRID = 24;
  const TILE = canvas.width / GRID;

  // Requisitos das fases:
  // - Fase 1 (Inicial): 0 a 4 pontos (4 barreiras)
  // - Fase 2 (Deserto Laranja): 5 a 9 pontos (5 barreiras)
  // - Fase 3 (Gelo Azul): 10 a 14 pontos (6 barreiras)
  // - Fase 4 (Natureza): 15+ pontos (7 barreiras)
  const PHASE_2_SCORE_THRESHOLD = 5;
  const PHASE_3_SCORE_THRESHOLD = 10;
  const PHASE_4_SCORE_THRESHOLD = 15;

  // Velocidades base mais lentas e progressão lenta e gradual
  const BASE_DELAY_MS = 245;
  const MIN_DELAY_MS = 85;
  const STEP_MS_PER_LEVEL = 2.2;
  const PHASE_2_SPEED_BONUS_MS = 6;
  const PHASE_3_SPEED_BONUS_MS = 6;
  const PHASE_4_SPEED_BONUS_MS = 6;

  const COLORS = [
    { name: "Verde", head: "#2ecc71", body: "#27ae60", border: "#1e8449" },
    { name: "Azul Neon", head: "#3498db", body: "#2980b9", border: "#1f618d" },
    { name: "Roxo", head: "#9b59b6", body: "#8e44ad", border: "#6c3483" },
    { name: "Laranja", head: "#e67e22", body: "#d35400", border: "#a04000" },
    { name: "Rosa", head: "#ff6b9d", body: "#e84393", border: "#b33971" }
  ];

  // Fase 2 (5+ pts): Deserto em tons de laranja
  const DESERT_THEME = {
    boardBg: "#241509",
    gridStroke: "#3b2310",
    wallTop: "#f39c12",
    wallFace: "#d35400",
    wallBorder: "#7e2d08",
    sandDuneTint: "rgba(255, 140, 26, 0.045)",
    snakeHead: "#ff9f1c",
    snakeBody: "#e65100",
    snakeBorder: "#7c2d12"
  };

  // Fase 3 (10+ pts): Gelo em tons de azul
  const ICE_THEME = {
    boardBg: "#091826",
    gridStroke: "#13314d",
    wallTop: "#7dd3fc",
    wallFace: "#0284c7",
    wallBorder: "#0c4a6e",
    iceCrystalTint: "rgba(125, 211, 252, 0.06)",
    snakeHead: "#e0f2fe",
    snakeBody: "#38bdf8",
    snakeBorder: "#0369a1"
  };

  // Fase 4 (15+ pts): Natureza em tons verdes orgânicos
  const NATURE_THEME = {
    boardBg: "#0b2013",
    gridStroke: "#173b24",
    wallTop: "#86efac",
    wallFace: "#16a34a",
    wallBorder: "#14532d",
    foliageTint: "rgba(74, 222, 128, 0.055)",
    snakeHead: "#dcfce7",
    snakeBody: "#22c55e",
    snakeBorder: "#15803d"
  };

  const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊"];

  // Barreiras iniciais: 4 barreiras bem distribuídas e agradáveis (longe do centro 12,12)
  // A cada mudança de fase, adiciona exatamente +1 barreira
  const WALLS_PHASE_1 = [
    {x: 6, y: 6},
    {x: 17, y: 6},
    {x: 6, y: 17},
    {x: 17, y: 17}
  ];

  // Fase 2 (Deserto): 5 barreiras (+1)
  const WALLS_PHASE_2 = [
    ...WALLS_PHASE_1,
    {x: 12, y: 5}
  ];

  // Fase 3 (Gelo): 6 barreiras (+1)
  const WALLS_PHASE_3 = [
    ...WALLS_PHASE_2,
    {x: 12, y: 18}
  ];

  // Fase 4 (Natureza): 7 barreiras (+1)
  const WALLS_PHASE_4 = [
    ...WALLS_PHASE_3,
    {x: 5, y: 12}
  ];

  let snake, prevSnake, dx, dy, inputQueue, fruit, score, level, phase, highScore = 0;
  let colorIndex = 0;
  let gameOver = false;
  let stepElapsed = 0;
  let lastFrameTime = null;
  let animFrameId = null;
  let bannerTimeout = null;

  function getActiveWalls() {
    if (phase === 4) return WALLS_PHASE_4;
    if (phase === 3) return WALLS_PHASE_3;
    if (phase === 2) return WALLS_PHASE_2;
    return WALLS_PHASE_1;
  }

  // Velocidade lenta e gradual em todos os níveis e fases
  function getDelayForLevel(currentLevel, currentPhase) {
    let phaseBonus = 0;
    if (currentPhase >= 2) phaseBonus += PHASE_2_SPEED_BONUS_MS;
    if (currentPhase >= 3) phaseBonus += PHASE_3_SPEED_BONUS_MS;
    if (currentPhase >= 4) phaseBonus += PHASE_4_SPEED_BONUS_MS;

    const calculated =
      BASE_DELAY_MS -
      (currentLevel - 1) * STEP_MS_PER_LEVEL -
      phaseBonus;

    return Math.max(MIN_DELAY_MS, calculated);
  }

  function showPhaseBanner(targetPhase) {
    phaseBannerEl.classList.remove("ice-banner", "nature-banner");
    if (targetPhase === 4) {
      phaseBannerEl.textContent = "🌿 FASE 4: NATUREZA! Clima de floresta e +1 barreira";
      phaseBannerEl.classList.add("nature-banner");
    } else if (targetPhase === 3) {
      phaseBannerEl.textContent = "❄️ FASE 3: GELO AZUL! Clima glacial e +1 barreira";
      phaseBannerEl.classList.add("ice-banner");
    } else {
      phaseBannerEl.textContent = "🏜️ FASE 2: DESERTO LARANJA! Cenário árido e +1 barreira";
    }
    phaseBannerEl.classList.add("show");
    if (bannerTimeout) clearTimeout(bannerTimeout);
    bannerTimeout = setTimeout(() => {
      phaseBannerEl.classList.remove("show");
    }, 3200);
  }

  function applyPhaseVisuals() {
    document.body.classList.remove("desert-theme", "ice-theme", "nature-theme");
    if (phase === 4) {
      document.body.classList.add("nature-theme");
      phaseNumEl.textContent = "4";
      phaseNameEl.textContent = "Natureza";
      colorNameEl.textContent = "Cor: Folha da Floresta";
    } else if (phase === 3) {
      document.body.classList.add("ice-theme");
      phaseNumEl.textContent = "3";
      phaseNameEl.textContent = "Gelo Azul";
      colorNameEl.textContent = "Cor: Gelo Azul";
    } else if (phase === 2) {
      document.body.classList.add("desert-theme");
      phaseNumEl.textContent = "2";
      phaseNameEl.textContent = "Deserto Laranja";
      colorNameEl.textContent = "Cor: Deserto Laranja";
    } else {
      phaseNumEl.textContent = "1";
      phaseNameEl.textContent = "Inicial";
      colorNameEl.textContent = "Cor: " + COLORS[colorIndex].name;
    }
  }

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
    return getActiveWalls().some(w => w.x === x && w.y === y);
  }

  function spawnFruit() {
    let valid = false;
    let fx, fy;
    let safety = 0;
    while (!valid && safety < 500) {
      safety++;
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
    phase = 1;
    gameOver = false;
    stepElapsed = 0;
    lastFrameTime = performance.now();

    phaseBannerEl.classList.remove("show");
    applyPhaseVisuals();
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
    if (phase === 4) {
      colorNameEl.textContent = "Cor: Natureza (" + COLORS[colorIndex].name + ")";
    } else if (phase === 3) {
      colorNameEl.textContent = "Cor: Gelo Azul (" + COLORS[colorIndex].name + ")";
    } else if (phase === 2) {
      colorNameEl.textContent = "Cor: Deserto Laranja (" + COLORS[colorIndex].name + ")";
    } else {
      colorNameEl.textContent = "Cor: " + COLORS[colorIndex].name;
    }
    const progress = Math.min(1, stepElapsed / getDelayForLevel(level, phase));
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
    finalPhaseEl.textContent = phase;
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

    // Colisão com a própria cobrinha ou parede da fase atual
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

      // 5 pts: Fase 2 (Deserto) | 10 pts: Fase 3 (Gelo) | 15 pts: Fase 4 (Natureza)
      if (phase < 4 && score >= PHASE_4_SCORE_THRESHOLD) {
        phase = 4;
        applyPhaseVisuals();
        showPhaseBanner(4);
      } else if (phase < 3 && score >= PHASE_3_SCORE_THRESHOLD) {
        phase = 3;
        applyPhaseVisuals();
        showPhaseBanner(3);
      } else if (phase < 2 && score >= PHASE_2_SCORE_THRESHOLD) {
        phase = 2;
        applyPhaseVisuals();
        showPhaseBanner(2);
      }

      spawnFruit();
      prevSnake.push({ ...prevSnake[prevSnake.length - 1] });
    } else {
      snake.pop();
    }
  }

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
    const isDesert = phase === 2;
    const isIce = phase === 3;
    const isNature = phase === 4;

    if (isNature) {
      ctx.fillStyle = NATURE_THEME.boardBg;
    } else if (isIce) {
      ctx.fillStyle = ICE_THEME.boardBg;
    } else if (isDesert) {
      ctx.fillStyle = DESERT_THEME.boardBg;
    } else {
      ctx.fillStyle = "#141923";
    }
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Detalhes ambientais por fase
    if (isDesert) {
      ctx.fillStyle = DESERT_THEME.sandDuneTint;
      ctx.beginPath();
      ctx.moveTo(0, canvas.height * 0.68);
      ctx.quadraticCurveTo(canvas.width * 0.35, canvas.height * 0.52, canvas.width * 0.7, canvas.height * 0.72);
      ctx.quadraticCurveTo(canvas.width * 0.88, canvas.height * 0.82, canvas.width, canvas.height * 0.64);
      ctx.lineTo(canvas.width, canvas.height);
      ctx.lineTo(0, canvas.height);
      ctx.closePath();
      ctx.fill();
    } else if (isIce) {
      ctx.fillStyle = ICE_THEME.iceCrystalTint;
      ctx.beginPath();
      ctx.moveTo(0, canvas.height * 0.25);
      ctx.lineTo(canvas.width * 0.42, canvas.height * 0.5);
      ctx.lineTo(0, canvas.height * 0.78);
      ctx.closePath();
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(canvas.width, canvas.height * 0.22);
      ctx.lineTo(canvas.width * 0.58, canvas.height * 0.52);
      ctx.lineTo(canvas.width, canvas.height * 0.82);
      ctx.closePath();
      ctx.fill();
    } else if (isNature) {
      ctx.fillStyle = NATURE_THEME.foliageTint;
      ctx.beginPath();
      ctx.arc(canvas.width * 0.2, canvas.height * 0.82, canvas.width * 0.26, 0, Math.PI * 2);
      ctx.arc(canvas.width * 0.82, canvas.height * 0.22, canvas.width * 0.24, 0, Math.PI * 2);
      ctx.fill();
    }

    // Grade sutil
    if (isNature) {
      ctx.strokeStyle = NATURE_THEME.gridStroke;
    } else if (isIce) {
      ctx.strokeStyle = ICE_THEME.gridStroke;
    } else if (isDesert) {
      ctx.strokeStyle = DESERT_THEME.gridStroke;
    } else {
      ctx.strokeStyle = "#1f2735";
    }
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

    // Barreiras da fase ativa com relevo 3D
    const activeWalls = getActiveWalls();
    activeWalls.forEach(w => {
      if (isNature) {
        ctx.fillStyle = NATURE_THEME.wallFace;
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE);
        ctx.fillStyle = NATURE_THEME.wallTop;
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE - 4);
        ctx.strokeStyle = NATURE_THEME.wallBorder;
      } else if (isIce) {
        ctx.fillStyle = ICE_THEME.wallFace;
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE);
        ctx.fillStyle = ICE_THEME.wallTop;
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE - 4);
        ctx.strokeStyle = ICE_THEME.wallBorder;
      } else if (isDesert) {
        ctx.fillStyle = DESERT_THEME.wallFace;
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE);
        ctx.fillStyle = DESERT_THEME.wallTop;
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE - 4);
        ctx.strokeStyle = DESERT_THEME.wallBorder;
      } else {
        ctx.fillStyle = "#2c3e50";
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE);
        ctx.fillStyle = "#3e5871";
        ctx.fillRect(w.x * TILE, w.y * TILE, TILE, TILE - 4);
        ctx.strokeStyle = "#1a252f";
      }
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
    let headColor = palette.head;
    let bodyColor = palette.body;
    let borderColor = palette.border;

    if (isNature) {
      headColor = NATURE_THEME.snakeHead;
      bodyColor = NATURE_THEME.snakeBody;
      borderColor = NATURE_THEME.snakeBorder;
    } else if (isIce) {
      headColor = ICE_THEME.snakeHead;
      bodyColor = ICE_THEME.snakeBody;
      borderColor = ICE_THEME.snakeBorder;
    } else if (isDesert) {
      headColor = DESERT_THEME.snakeHead;
      bodyColor = DESERT_THEME.snakeBody;
      borderColor = DESERT_THEME.snakeBorder;
    }

    snake.forEach((seg, index) => {
      const prevSeg = prevSnake[index] || seg;
      const interp = gameOver ? seg : getInterpolatedPos(prevSeg, seg, alpha);
      const px = interp.x * TILE;
      const py = interp.y * TILE;

      // Sombra inferior (efeito 3D)
      ctx.fillStyle = "rgba(0,0,0,0.4)";
      ctx.fillRect(px + 2, py + 4, TILE - 2, TILE - 2);

      // Corpo / Cabeça
      ctx.fillStyle = index === 0 ? headColor : bodyColor;
      ctx.fillRect(px + 1, py + 1, TILE - 2, TILE - 2);
      ctx.strokeStyle = borderColor;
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
    const currentDelay = getDelayForLevel(level, phase);

    while (stepElapsed >= currentDelay && !gameOver) {
      stepElapsed -= currentDelay;
      stepGrid();
    }

    if (!gameOver) {
      const alpha = Math.min(1, stepElapsed / getDelayForLevel(level, phase));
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

```
