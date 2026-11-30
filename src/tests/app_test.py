import unittest

from app import create_app


class TestWarehouseWebApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_create_and_list_multiple_warehouses(self):
        self.client.post(
            "/warehouses", data={"name": "Tools", "capacity": "12"}
        )
        self.client.post(
            "/warehouses", data={"name": "Parts", "capacity": "20"}
        )

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Tools", response.data)
        self.assertIn(b"Parts", response.data)
        self.assertIn(b"Balance: 0.0 / 12.0", response.data)
        self.assertIn(b"Balance: 0.0 / 20.0", response.data)

    def test_add_and_remove_items(self):
        self.client.post(
            "/warehouses", data={"name": "Tools", "capacity": "12"}
        )

        self.client.post("/warehouses/1/add", data={"amount": "8"})
        response = self.client.post(
            "/warehouses/1/remove", data={"amount": "3"}, follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Balance: 5.0 / 12.0", response.data)

    def test_invalid_warehouse_is_rejected(self):
        response = self.client.post(
            "/warehouses", data={"name": "  ", "capacity": "12"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"positive, finite capacity", response.data)
        self.assertIn(b"No warehouses yet.", response.data)

    def test_invalid_stock_amount_is_rejected_without_changing_balance(self):
        self.client.post(
            "/warehouses", data={"name": "Tools", "capacity": "12"}
        )
        response = self.client.post(
            "/warehouses/1/add", data={"amount": "-2"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"nonnegative, finite amount", response.data)
        self.assertIn(b"Balance: 0.0 / 12.0", response.data)
