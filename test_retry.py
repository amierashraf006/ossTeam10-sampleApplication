
import unittest
from pathlib import Path
from unittest.mock import patch
from src.services import receipt_service


class TestRetry(unittest.TestCase):

    # Test 1: Fail twice, then succeed
    def test_retry_success(self):
        with patch.object(receipt_service, "parse_document") as mock_parse:
            with patch("time.sleep"):

                mock_parse.side_effect = [
                    RuntimeError("503 high demand"),
                    RuntimeError("503 high demand"),
                    {"Vendor": "Test Store"}
                ]

                records, errors = receipt_service.process_documents(
                    [Path("test_receipt.jpeg")]
                )

                print("\nTest 1: Retry success")
                print("Total attempts:", mock_parse.call_count)
                print("Records:", records)
                print("Errors:", errors)

                self.assertEqual(mock_parse.call_count, 3)
                self.assertEqual(len(records), 1)
                self.assertEqual(len(errors), 0)

    # Test 2: All retries fail
    def test_retry_limit(self):
        with patch.object(receipt_service, "parse_document") as mock_parse:
            with patch("time.sleep"):

                mock_parse.side_effect = RuntimeError(
                    "503 high demand"
                )

                records, errors = receipt_service.process_documents(
                    [Path("test_receipt.jpeg")]
                )

                print("\nTest 2: Retry limit")
                print("Total attempts:", mock_parse.call_count)
                print("Errors:", errors)

                self.assertEqual(mock_parse.call_count, 6)
                self.assertEqual(len(records), 0)
                self.assertEqual(len(errors), 1)

    # Test 3: Non-retryable error
    def test_invalid_api_key(self):
        with patch.object(receipt_service, "parse_document") as mock_parse:
            with patch("time.sleep"):

                mock_parse.side_effect = RuntimeError(
                    "Invalid API key"
                )

                records, errors = receipt_service.process_documents(
                    [Path("test_receipt.jpeg")]
                )

                print("\nTest 3: Invalid API key")
                print("Total attempts:", mock_parse.call_count)
                print("Errors:", errors)

                self.assertEqual(mock_parse.call_count, 1)
                self.assertEqual(len(records), 0)
                self.assertEqual(len(errors), 1)


if __name__ == "__main__":
    unittest.main()
