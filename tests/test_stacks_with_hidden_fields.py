"""A credential that can't read ingest tokens gets no template URL or token: each stack fails with a clear reason."""
import os
import sys
import unittest
from unittest.mock import MagicMock

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.python.common import boto_common

SUB_ACCOUNT = ("111111111111", "acct")
HIDDEN = {"cloud_account_id": "111111111111", "cloud_regions": ["us-east-1"], "external_id": "ext",
          "template_url": None, "collection_template_url": None, "lightlytics_collection_token": None}


def _session():
    session = MagicMock()
    session.region_name = "us-east-1"
    return session


class TestStacksWithHiddenFields(unittest.TestCase):
    def _assert_failed_before_aws(self, session, record, field):
        session.client.return_value.create_stack.assert_not_called()
        self.assertEqual(record["final_status"], "SUBMIT_FAILED")
        self.assertIn(f"returned no {field}", record["status_reason"])
        self.assertIn("full-access API token", record["status_reason"])

    def test_init_stack(self):
        for dry_run in (False, True):
            with self.subTest(dry_run=dry_run):
                session, graph_client = _session(), MagicMock()
                ok, record = boto_common.deploy_init_stack(
                    HIDDEN, graph_client, SUB_ACCOUNT, session, "abc123", wait=True, dry_run=dry_run)
                self.assertFalse(ok)
                graph_client.wait_for_account_connection.assert_not_called()
                self._assert_failed_before_aws(session, record, "template_url")

    def test_collection_stack(self):
        session = _session()
        record = boto_common.deploy_collection_stack(HIDDEN, session, SUB_ACCOUNT, "us-east-1", "abc123", None)
        self._assert_failed_before_aws(session, record, "collection_template_url")

    def test_response_stack(self):
        session = _session()
        record = boto_common.deploy_response_stack(
            "https://example.streamsec.io", HIDDEN, session, SUB_ACCOUNT, "us-east-1", "abc123", None, "")
        self._assert_failed_before_aws(session, record, "lightlytics_collection_token")

    def test_eks_audit_logs_stacks(self):
        session = _session()
        records = boto_common.deploy_eks_audit_logs_stacks(
            "https://example.streamsec.io", HIDDEN, session, SUB_ACCOUNT, ["us-east-1", "eu-west-1"], "abc123", None)
        self.assertEqual([r["region"] for r in records], ["us-east-1", "eu-west-1"])
        session.client.assert_not_called()
        for record in records:
            self._assert_failed_before_aws(session, record, "lightlytics_collection_token")


if __name__ == "__main__":
    unittest.main()
