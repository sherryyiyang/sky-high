I need a Node.js Express backend to test my E2E tool. Build a 'Flight Seat Reservation' API with no database (use an in-memory array).

Requirements:

State: Initialize a list of 20 seats (1A, 1B, 2A, 2B, etc.). Each has a status ('available' or 'occupied') and a price.

Endpoints:

GET /health: Deployment check.

GET /seats: Returns the current map of all seats.

POST /seats/:id/book: Changes a seat status to 'occupied'.

Logic: If the seat is already 'occupied', return a 409 Conflict with a message.

POST /reset: Resets all seats to 'available' (for test cleanup).

Calculations: >    - GET /stats: Returns the total revenue (sum of prices of all 'occupied' seats) and the count of available seats.

Infrastructure: >    - Include a Dockerfile.

Include a package.json with express and a start script.

Please provide the code in a single server.js file."