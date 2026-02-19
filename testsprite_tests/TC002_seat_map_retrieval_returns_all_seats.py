import requests

BASE_URL = "http://localhost:3000"
TIMEOUT = 30

def test_seat_map_retrieval_returns_all_seats():
    url = f"{BASE_URL}/seats"
    try:
        response = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as e:
        assert False, f"Request to GET /seats failed with exception: {e}"

    if response.status_code == 200:
        try:
            seats = response.json()
        except ValueError:
            assert False, "Response body is not valid JSON"
        assert isinstance(seats, list), "Response should be a list"
        assert len(seats) == 20, f"Expected 20 seats but got {len(seats)}"
        for seat in seats:
            assert isinstance(seat, dict), "Each seat should be a dictionary"
            assert "id" in seat, "Seat missing 'id'"
            assert "status" in seat, "Seat missing 'status'"
            assert "price" in seat, "Seat missing 'price'"
            assert seat["status"] in ("available", "occupied"), f"Seat status invalid: {seat['status']}"
            assert isinstance(seat["id"], str), "'id' must be a string"
            assert isinstance(seat["price"], (int, float)), "'price' must be a number"
    elif response.status_code == 500:
        try:
            error_body = response.json()
        except ValueError:
            assert False, "Response body is not valid JSON"
        assert isinstance(error_body, dict), "Error response should be a dict"
        assert error_body.get("error") == "internal server error", f"Expected error 'internal server error' but got: {error_body.get('error')}"
    else:
        assert False, f"Unexpected status code {response.status_code} received"

test_seat_map_retrieval_returns_all_seats()