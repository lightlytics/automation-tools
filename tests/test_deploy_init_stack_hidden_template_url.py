"""A credential that can't read ingest tokens gets no template URL: the init stack fails with a clear reason."""
import os
import sys
import unittest
from unittest.mock import MagicMock

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.python.common import boto_common


class TestDeployInitStackHiddenTemplateUrl(unittest.TestCase):
    def test_no_template_url_fails_before_any_stack(self):
        session = MagicMock()
        session.region_name = "us-east-1"
        graph_client = MagicMock()

        ok, record = boto_common.deploy_init_stack(
            {"cloud_account_id": "111111111111", "template_url": None}, graph_client, ("111111111111", "acct"),
            session, "abc123", wait=True)

        session.client.return_value.create_stack.assert_not_called()
        graph_client.wait_for_account_connection.assert_not_called()
        self.assertFalse(ok)
        self.assertEqual(record["final_status"], "SUBMIT_FAILED")
        self.assertIn("full-access API token", record["status_reason"])


if __name__ == "__main__":
    unittest.main()
