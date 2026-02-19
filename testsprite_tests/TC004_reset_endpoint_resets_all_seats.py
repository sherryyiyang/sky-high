import requests

BASE_URL = "http://localhost:3000"
TIMEOUT = 30

def test_reset_endpoint_resets_all_seats():
    reset_url = f"{BASE_URL}/reset"
    seats_url = f"{BASE_URL}/seats"
    stats_url = f"{BASE_URL}/stats"

    try:
        # Attempt to reset all seats
        reset_response = requests.post(reset_url, timeout=TIMEOUT)
        assert reset_response.status_code in (200, 500), f"Unexpected status code: {reset_response.status_code}"
        reset_json = reset_response.json()

        if reset_response.status_code == 200:
            # Success case: Response message should confirm reset
            assert isinstance(reset_json, dict), "Response JSON should be a dict"
            assert reset_json.get("message") == "All seats have been reset", f"Unexpected message: {reset_json.get('message')}"

            # GET /seats to verify all seats are available
            seats_response = requests.get(seats_url, timeout=TIMEOUT)
            assert seats_response.status_code == 200, f"GET /seats status code: {seats_response.status_code}"
            seats = seats_response.json()
            assert isinstance(seats, list), "Seats response should be a list"
            assert len(seats) == 20, f"Expected 20 seats but got {len(seats)}"
            for seat in seats:
                assert isinstance(seat, dict), "Each seat should be a dict"
                assert "id" in seat and "status" in seat and "price" in seat, "Seat object missing keys"
                assert seat["status"] == "available", f"Seat {seat['id']} status is not 'available'"

            # GET /stats to verify totalRevenue 0 and availableCount 20
            stats_response = requests.get(stats_url, timeout=TIMEOUT)
            assert stats_response.status_code == 200, f"GET /stats status code: {stats_response.status_code}"
            stats = stats_response.json()
            assert isinstance(stats, dict), "Stats response should be a dict"
            assert stats.get("totalRevenue") == 0, f"Expected totalRevenue 0 but got {stats.get('totalRevenue')}"
            assert stats.get("availableCount") == 20, f"Expected availableCount 20 but got {stats.get('availableCount')}"

        else:
            # Failure case: 500 with error
            assert isinstance(reset_json, dict), "Response JSON should be a dict on error"
            assert reset_json.get("error") == "reset failed", f"Unexpected error message: {reset_json.get('error')}"

    except requests.RequestException as e:
        assert False, f"Request to API failed: {str(e)}"


test_reset_endpoint_resets_all_seats()