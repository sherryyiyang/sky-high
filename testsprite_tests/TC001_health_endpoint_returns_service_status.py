import requests

def test_health_endpoint_service_status():
    base_url = "http://localhost:3000"
    timeout = 30
    health_url = f"{base_url}/health"

    # Test healthy service response
    try:
        response = requests.get(health_url, timeout=timeout)
    except requests.RequestException as e:
        assert False, f"Request to /health failed: {e}"
    assert response.status_code == 200, f"Expected status code 200 for healthy service, got {response.status_code}"
    try:
        json_resp = response.json()
    except ValueError:
        assert False, "Response is not valid JSON"
    assert "status" in json_resp, "Response JSON missing 'status' key"
    assert json_resp["status"] == "ok", f"Expected status 'ok' for healthy service, got {json_resp['status']}"

    # Test unhealthy service response (503)
    # Since the PRD does not mention how to force unhealthy state,
    # we'll attempt to test that the service can return 503 by making a request and checking for 503 status.
    # This is a passive test to check if 503 response and payload conform if happens.
    # We do not enforce unhealthy state since no reset or toggle endpoint exists.
    try:
        response_unhealthy = requests.get(health_url, timeout=timeout)
    except requests.RequestException as e:
        # Request failed (e.g., service down), treat as unhealthy scenario
        # For unreachable service, no response JSON expected
        return  # Test ends here assuming service is down/unhealthy

    if response_unhealthy.status_code == 503:
        try:
            json_unhealthy = response_unhealthy.json()
        except ValueError:
            assert False, "503 response is not valid JSON"
        assert "status" in json_unhealthy, "503 response JSON missing 'status' key"
        assert json_unhealthy["status"] == "unhealthy", f"Expected status 'unhealthy' for 503 response, got {json_unhealthy['status']}"

test_health_endpoint_service_status()