import requests

BASE_URL = "http://localhost:3000"
TIMEOUT = 30


def test_book_seat_endpoint_handles_booking_scenarios():
    # Reset seats to ensure a deterministic state before test
    r_reset = requests.post(f"{BASE_URL}/reset", timeout=TIMEOUT)
    assert r_reset.status_code == 200
    assert r_reset.json() == {"message": "seats reset"}

    # Get all seats to find an available seat for testing
    r_seats = requests.get(f"{BASE_URL}/seats", timeout=TIMEOUT)
    assert r_seats.status_code == 200
    seats = r_seats.json()
    assert isinstance(seats, list) and len(seats) == 20

    # Find first available seat
    available_seat = None
    for seat in seats:
        if seat.get("status") == "available":
            available_seat = seat
            break
    assert available_seat is not None, "No available seat found for booking test"

    seat_id = available_seat["id"]
    seat_price = available_seat["price"]

    # Step 1: Book the available seat - expect 200 and seat status changed to 'occupied'
    r_book = requests.post(f"{BASE_URL}/seats/{seat_id}/book", timeout=TIMEOUT)
    assert r_book.status_code == 200
    seat_obj = r_book.json()
    assert seat_obj["id"] == seat_id
    assert seat_obj["status"] == "occupied"
    assert isinstance(seat_obj["price"], (int, float))
    assert seat_obj["price"] == seat_price

    # Verify stats update accordingly after booking
    r_stats = requests.get(f"{BASE_URL}/stats", timeout=TIMEOUT)
    assert r_stats.status_code == 200
    stats = r_stats.json()
    # availableCount should be 19 now, totalRevenue should at least include seat_price
    assert "totalRevenue" in stats and "availableCount" in stats
    assert stats["availableCount"] == 19
    assert stats["totalRevenue"] >= seat_price

    # Step 2: Try to book the same seat again - expect 409 with error 'Seat already occupied'
    r_book_again = requests.post(f"{BASE_URL}/seats/{seat_id}/book", timeout=TIMEOUT)
    assert r_book_again.status_code == 409
    err_resp = r_book_again.json()
    assert err_resp == {"error": "Seat already occupied"}

    # Confirm seat status is still 'occupied'
    r_seat_check = requests.get(f"{BASE_URL}/seats", timeout=TIMEOUT)
    assert r_seat_check.status_code == 200
    seats_after = r_seat_check.json()
    seat_after = next((s for s in seats_after if s["id"] == seat_id), None)
    assert seat_after is not None
    assert seat_after["status"] == "occupied"

    # Step 3: Try to book a non-existent seat - expect 404 with error 'Seat not found'
    invalid_seat_id = "99Z"
    r_invalid = requests.post(f"{BASE_URL}/seats/{invalid_seat_id}/book", timeout=TIMEOUT)
    assert r_invalid.status_code == 404
    err_invalid = r_invalid.json()
    assert err_invalid == {"error": "Seat not found"}

    # Cleanup: Reset seats after test to revert to initial state
    r_cleanup = requests.post(f"{BASE_URL}/reset", timeout=TIMEOUT)
    assert r_cleanup.status_code == 200
    assert r_cleanup.json() == {"message": "seats reset"}


test_book_seat_endpoint_handles_booking_scenarios()