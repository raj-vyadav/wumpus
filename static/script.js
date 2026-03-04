const SIZE = 4;
let state = {};

async function initGame() {
  const res = await fetch("/init");
  state = await res.json();
  drawBoard();
}

async function move(direction) {
  if (state.gameOver) return;

  const res = await fetch("/move", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ direction }),
  });

  state = await res.json();
  drawBoard();

  if (state.gameOver) {
    alert(state.message);
  }
}

function drawBoard() {
  const board = document.getElementById("board");
  board.innerHTML = "";

  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      const cell = document.createElement("div");
      cell.classList.add("cell");

      if (state.player.x === i && state.player.y === j) {
        cell.classList.add("player");
        cell.innerHTML = "🤖";
      }

      board.appendChild(cell);
    }
  }

  document.getElementById("percepts").innerHTML = state.percepts
    ? state.percepts.join(", ")
    : "None";
}

document.addEventListener("keydown", (event) => {
  switch (event.key) {
    case "ArrowUp":
      move("up");
      break;
    case "ArrowDown":
      move("down");
      break;
    case "ArrowLeft":
      move("left");
      break;
    case "ArrowRight":
      move("right");
      break;
  }
});

initGame();
