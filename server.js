const express = require("express");

const app = express();
app.use(express.json());

const PORT = process.env.PORT || 3000;

// --- Seed data ---------------------------------------------------------------

const ROWS = 5;
const COLS = ["A", "B", "C", "D"];
const BASE_PRICE = 100;

function buildSeats() {
  const seats = [];
  for (let row = 1; row <= ROWS; row++) {
    for (const col of COLS) {
      seats.push({
        id: `${row}${col}`,
        status: "available",
        price: BASE_PRICE + (ROWS - row) * 25, // front rows cost more
      });
    }
  }
  return seats;
}

let seats = buildSeats(); // 20 seats: 1A-5D

// --- Endpoints ---------------------------------------------------------------

// Deployment health check
app.get("/health", (_req, res) => {
  res.json({ status: "ok" });
});

// Return the full seat map
app.get("/seats", (_req, res) => {
  res.json(seats);
});

// Book a specific seat
app.post("/seats/:id/book", (req, res) => {
  const seat = seats.find((s) => s.id === req.params.id.toUpperCase());

  if (!seat) {
    return res.status(404).json({ error: `Seat ${req.params.id} not found` });
  }

  if (seat.status === "occupied") {
    return res
      .status(409)
      .json({ error: `Seat ${seat.id} is already occupied` });
  }

  seat.status = "occupied";
  res.json(seat);
});

// Reset all seats to available (test cleanup)
app.post("/reset", (_req, res) => {
  seats = buildSeats();
  res.json({ message: "All seats have been reset" });
});

// Revenue & availability stats
app.get("/stats", (_req, res) => {
  const occupied = seats.filter((s) => s.status === "occupied");
  const available = seats.filter((s) => s.status === "available");

  res.json({
    totalRevenue: occupied.reduce((sum, s) => sum + s.price, 0),
    availableCount: available.length,
  });
});

// --- Start -------------------------------------------------------------------

app.listen(PORT, () => {
  console.log(`Sky-High API listening on port ${PORT}`);
});
