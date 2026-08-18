// Canvas setup
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

// UI elements
const scoreEl = document.getElementById('score');
const highScoreEl = document.getElementById('high-score');
const finalScoreEl = document.getElementById('finalScore');
const gameOverScreen = document.getElementById('gameOverScreen');
const startScreen = document.getElementById('startScreen');
const startBtn = document.getElementById('startBtn');
const restartBtn = document.getElementById('restartBtn');
const inGameRestartBtn = document.getElementById('inGameRestartBtn');

// Game state constants and variables
const CANVAS_WIDTH = canvas.width;
const CANVAS_HEIGHT = canvas.height;

let isRunning = false;
let score = 0;
let highScore = 0;
let animationFrameId = null;
let lastTimestamp = 0;
let bugSpawnTimer = 0;

// Player configuration
const player = {
  width: 40,
  height: 40,
  x: CANVAS_WIDTH / 2 - 20,
  y: CANVAS_HEIGHT - 55,
  speed: 380, // pixels per second
  color: '#38bdf8'
};

// Controls tracking
const keys = {
  ArrowLeft: false,
  ArrowRight: false,
  KeyA: false,
  KeyD: false
};

// Bugs collection
let bugs = [];

// Event listeners for keyboard input
window.addEventListener('keydown', (e) => {
  if (e.code === 'Space' || e.code === 'Enter') {
    if (!isRunning) {
      if (!startScreen.classList.contains('hidden')) {
        e.preventDefault();
        startGame();
        return;
      } else if (!gameOverScreen.classList.contains('hidden')) {
        e.preventDefault();
        restartGame();
        return;
      }
    }
  }
  if (e.code in keys) {
    keys[e.code] = true;
    e.preventDefault();
  }
});

window.addEventListener('keyup', (e) => {
  if (e.code in keys) {
    keys[e.code] = false;
    e.preventDefault();
  }
});

startBtn.addEventListener('click', startGame);
restartBtn.addEventListener('click', restartGame);
inGameRestartBtn.addEventListener('click', restartGame);

function init() {
  const savedHighScore = localStorage.getItem('bug_dodger_high_score');
  if (savedHighScore) {
    highScore = parseInt(savedHighScore, 10) || 0;
    highScoreEl.textContent = highScore;
  }
  drawStartScene();
}

function startGame() {
  startScreen.classList.add('hidden');
  gameOverScreen.classList.add('hidden');
  resetGameState();
  isRunning = true;
  lastTimestamp = performance.now();
  animationFrameId = requestAnimationFrame(gameLoop);
}

function restartGame() {
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId);
  }
  startScreen.classList.add('hidden');
  gameOverScreen.classList.add('hidden');
  resetGameState();
  isRunning = true;
  lastTimestamp = performance.now();
  animationFrameId = requestAnimationFrame(gameLoop);
}
function resetGameState() {
  score = 0;
  scoreEl.textContent = '0';
  bugs = [];
  bugSpawnTimer = 0;
  player.x = CANVAS_WIDTH / 2 - player.width / 2;
  keys.ArrowLeft = false;
  keys.ArrowRight = false;
  keys.KeyA = false;
  keys.KeyD = false;
}

function gameOver() {
  isRunning = false;
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId);
  }

  const finalScore = Math.floor(score);
  finalScoreEl.textContent = finalScore;
  if (finalScore > highScore) {
    highScore = finalScore;
    highScoreEl.textContent = highScore;
    localStorage.setItem('bug_dodger_high_score', highScore);
  }

  gameOverScreen.classList.remove('hidden');
}

function spawnBug() {
  const size = Math.random() * 14 + 18; // Size between 18 and 32
  const minSpeed = 160 + Math.min(score * 2.5, 300);
  const maxSpeed = 260 + Math.min(score * 4, 450);
  const speed = Math.random() * (maxSpeed - minSpeed) + minSpeed;

  bugs.push({
    x: Math.random() * (CANVAS_WIDTH - size),
    y: -size,
    width: size,
    height: size,
    speed: speed,
    color: '#ef4444'
  });
}

function checkCollision(rect1, rect2) {
  // Simple AABB bounding-box collision with slight inward padding for fairer gameplay
  const padding = 4;
  return (
    rect1.x + padding < rect2.x + rect2.width - padding &&
    rect1.x + rect1.width - padding > rect2.x + padding &&
    rect1.y + padding < rect2.y + rect2.height - padding &&
    rect1.y + rect1.height - padding > rect2.y + padding
  );
}

function update(deltaTime) {
  // Score increments over time (10 points per second)
  score += deltaTime * 10;
  scoreEl.textContent = Math.floor(score);

  // Player movement
  if (keys.ArrowLeft || keys.KeyA) {
    player.x -= player.speed * deltaTime;
  }
  if (keys.ArrowRight || keys.KeyD) {
    player.x += player.speed * deltaTime;
  }

  // Constrain player within canvas boundary
  if (player.x < 0) player.x = 0;
  if (player.x + player.width > CANVAS_WIDTH) {
    player.x = CANVAS_WIDTH - player.width;
  }

  // Bug spawning (rate increases gradually as score goes up)
  bugSpawnTimer += deltaTime;
  const spawnInterval = Math.max(0.25, 0.9 - (score / 300));
  if (bugSpawnTimer >= spawnInterval) {
    spawnBug();
    bugSpawnTimer = 0;
  }

  // Update bugs and check collisions
  for (let i = bugs.length - 1; i >= 0; i--) {
    const bug = bugs[i];
    bug.y += bug.speed * deltaTime;

    // Check collision with player
    if (checkCollision(player, bug)) {
      gameOver();
      return;
    }

    // Remove bugs that passed off-screen
    if (bug.y > CANVAS_HEIGHT) {
      bugs.splice(i, 1);
    }
  }
}

function drawBug(bug) {
  ctx.save();
  ctx.translate(bug.x + bug.width / 2, bug.y + bug.height / 2);

  // Bug body
  ctx.fillStyle = bug.color;
  ctx.beginPath();
  ctx.arc(0, 0, bug.width / 2, 0, Math.PI * 2);
  ctx.fill();

  // Bug details: antennas
  ctx.strokeStyle = '#fda4af';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(-bug.width / 4, -bug.height / 3);
  ctx.lineTo(-bug.width / 2.5, -bug.height / 1.5);
  ctx.moveTo(bug.width / 4, -bug.height / 3);
  ctx.lineTo(bug.width / 2.5, -bug.height / 1.5);
  ctx.stroke();

  // Bug eyes
  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  ctx.arc(-bug.width / 5, -bug.height / 8, bug.width / 8, 0, Math.PI * 2);
  ctx.arc(bug.width / 5, -bug.height / 8, bug.width / 8, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore();
}

function render() {
  // Clear canvas
  ctx.fillStyle = '#020617';
  ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

  // Draw starfield/grid lines subtle background
  ctx.strokeStyle = '#0f172a';
  ctx.lineWidth = 1;
  for (let y = 0; y < CANVAS_HEIGHT; y += 40) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(CANVAS_WIDTH, y);
    ctx.stroke();
  }

  // Draw player
  ctx.fillStyle = player.color;
  ctx.shadowColor = '#38bdf8';
  ctx.shadowBlur = 10;
  ctx.fillRect(player.x, player.y, player.width, player.height);
  ctx.shadowBlur = 0; // reset glow

  // Player inner detail
  ctx.fillStyle = '#0284c7';
  ctx.fillRect(player.x + 6, player.y + 6, player.width - 12, player.height - 12);

  // Draw all bugs
  bugs.forEach(drawBug);
}

function drawStartScene() {
  render();
}

function gameLoop(timestamp) {
  if (!isRunning) return;

  const deltaTime = Math.min((timestamp - lastTimestamp) / 1000, 0.1);
  lastTimestamp = timestamp;

  update(deltaTime);
  if (isRunning) {
    render();
    animationFrameId = requestAnimationFrame(gameLoop);
  }
}

// Initialise on load
init();
