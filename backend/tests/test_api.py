
import unittest

from main import app, driver_data


class TestSentraRoverAPI(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

        driver_data["driver_status"] = "UNKNOWN"
        driver_data["eye_aspect_ratio"] = 0.0
        driver_data["drowsiness"] = False
        driver_data["last_updated"] = None

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["project"],
            "SENTRA ROVER"
        )

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["status"],
            "ONLINE"
        )

    def test_telemetry(self):
        response = self.client.get("/api/telemetry")
        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        self.assertIn("driver_status", data)
        self.assertIn("eye_aspect_ratio", data)
        self.assertIn("alcohol_sensor", data)

    def test_normal_driver(self):
        response = self.client.post(
            "/api/driver-status",
            json={
                "eye_aspect_ratio": 0.29,
                "drowsiness": False
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["driver"]["driver_status"],
            "NORMAL"
        )

    def test_drowsy_driver(self):
        response = self.client.post(
            "/api/driver-status",
            json={
                "eye_aspect_ratio": 0.15,
                "drowsiness": True
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["driver"]["driver_status"],
            "DROWSY"
        )

    def test_invalid_json(self):
        response = self.client.post(
            "/api/driver-status",
            data="invalid",
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_missing_ear(self):
        response = self.client.post(
            "/api/driver-status",
            json={"drowsiness": False}
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_drowsiness(self):
        response = self.client.post(
            "/api/driver-status",
            json={
                "eye_aspect_ratio": 0.29,
                "drowsiness": "false"
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_telemetry_updates(self):
        self.client.post(
            "/api/driver-status",
            json={
                "eye_aspect_ratio": 0.18,
                "drowsiness": True
            }
        )

        response = self.client.get("/api/telemetry")
        data = response.get_json()

        self.assertEqual(data["driver_status"], "DROWSY")
        self.assertTrue(data["drowsiness"])
        self.assertEqual(data["eye_aspect_ratio"], 0.18)

    def test_empty_request(self):
        response = self.client.post(
            "/api/driver-status",
            json={}
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
