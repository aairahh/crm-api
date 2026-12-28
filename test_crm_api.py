import unittest

from crm_api import handle, sample_leads

ASHA = "910000000001"


class CrmApiTest(unittest.TestCase):
    def setUp(self):
        self.leads = sample_leads()

    def ask(self, key="demo-key", **request):
        return handle({"key": key, **request}, self.leads)

    def test_list(self):
        code, answer = self.ask(action="list")
        self.assertEqual((code, answer["count"]), (200, 2))

    def test_update_is_saved(self):
        self.assertEqual(self.ask(action="update", phone=ASHA, status="Visit booked")[0], 200)
        code, answer = self.ask(action="get", phone=ASHA)
        self.assertEqual((code, answer["lead"]["status"]), (200, "Visit booked"))

    def test_unknown_lead(self):
        self.assertEqual(self.ask(action="get", phone="999")[0], 404)

    def test_status_that_is_not_allowed_changes_nothing(self):
        self.assertEqual(self.ask(action="update", phone=ASHA, status="Maybe")[0], 400)
        self.assertEqual(self.leads[0]["status"], "New")

    def test_wrong_key_sees_no_leads(self):
        code, answer = self.ask(key="wrong", action="list")
        self.assertEqual(code, 401)
        self.assertNotIn("leads", answer)

    def test_unknown_action(self):
        self.assertEqual(self.ask(action="delete")[0], 400)


if __name__ == "__main__":
    unittest.main()
