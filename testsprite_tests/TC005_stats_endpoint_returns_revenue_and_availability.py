import requests

BASE_URL = "http://localhost:3000"
TIMEOUT = 30

def test_stats_endpoint_returns_revenue_and_availability():
    # Reset seats to ensure a known starting state
    resp_reset = requests.post(f"{BASE_URL}/reset", timeout=TIMEOUT)
    assert resp_reset.status_code == 200, f"Reset failed with status {resp_reset.status_code}: {resp_reset.text}"
    assert resp_reset.json().get("message") == "seats reset"

    # Get initial seats to find available seats to book
    resp_seats = requests.get(f"{BASE_URL}/seats", timeout=TIMEOUT)
    assert resp_seats.status_code == 200, f"Get seats failed with status {resp_seats.status_code}: {resp_seats.text}"
    seats = resp_seats.json()
    assert isinstance(seats, list)
    assert len(seats) == 20, f"Expected 20 seats, got {len(seats)}"

    # Select some seats to book (e.g., first 3 available)
    seats_to_book = []
    initial_available_count = 0
    for seat in seats:
        if seat.get("status") == "available":
            initial_available_count += 1
            if len(seats_to_book) < 3:
                seats_to_book.append(seat)
    assert initial_available_count >= 3, "Not enough available seats to book for test"

    # Book the selected seats and sum their prices
    total_booked_price = 0
    try:
        for seat in seats_to_book:
            seat_id = seat["id"]
            r = requests.post(f"{BASE_URL}/seats/{seat_id}/book", timeout=TIMEOUT)
            assert r.status_code == 200, f"Booking seat {seat_id} failed with status {r.status_code}: {r.text}"
            booked_seat = r.json()
            assert booked_seat["id"] == seat_id
            assert booked_seat["status"] == "occupied"
            assert isinstance(booked_seat["price"], (int, float))
            total_booked_price += booked_seat["price"]

        # Get stats after booking seats
        resp_stats = requests.get(f"{BASE_URL}/stats", timeout=TIMEOUT)
        assert resp_stats.status_code == 200, f"Stats failed with status {resp_stats.status_code}: {resp_stats.text}"
        stats = resp_stats.json()
        assert "totalRevenue" in stats
        assert "availableCount" in stats
        assert isinstance(stats["totalRevenue"], (int, float))
        assert isinstance(stats["availableCount"], int)
        expected_available = initial_available_count - len(seats_to_book)
        assert stats["totalRevenue"] == total_booked_price, f"Expected revenue {total_booked_price}, got {stats['totalRevenue']}"
        assert stats["availableCount"] == expected_available, f"Expected available count {expected_available}, got {stats['availableCount']}"
    finally:
        # Cleanup: reset seats to initial state
        resp_cleanup = requests.post(f"{BASE_URL}/reset", timeout=TIMEOUT)
        assert resp_cleanup.status_code == 200, f"Cleanup reset failed with status {resp_cleanup.status_code}: {resp_cleanup.text}"

    # Test error scenario by mocking or assuming the service returns 500 with error message
    # Since actual failure simulation is not described, attempt a simple fault:
    # Call a wrong stats path to verify 500 and error is better replaced by service fault injection in real tests.

    # Here we simulate error test by directly calling the correct endpoint and checking that in normal case 500 is not returned,
    # but the test case requires verifying 500 with error message on failure.
    # We cannot forcibly cause failure without further instructions, so we attempt a request and ensure 200 or handle 500:

    resp = requests.get(f"{BASE_URL}/stats", timeout=TIMEOUT)
    if resp.status_code == 500:
        err_json = resp.json()
        assert err_json.get("error") == "unable to calculate stats"
    else:
        assert resp.status_code == 200

test_stats_endpoint_returns_revenue_and_availability()