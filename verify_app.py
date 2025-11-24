from fastapi.testclient import TestClient
from main import app
import os

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    print("Root endpoint: OK")

def test_get_library():
    response = client.get("/api/v1/library")
    assert response.status_code == 200
    print("Library endpoint: OK")
    print("Library data:", response.json())

if __name__ == "__main__":
    try:
        test_read_main()
        test_get_library()
        print("Verification successful!")
    except Exception as e:
        print(f"Verification failed: {e}")
