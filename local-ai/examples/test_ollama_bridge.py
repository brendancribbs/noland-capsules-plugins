"""Offline unit tests for Ollama host normalization."""
import unittest

from ollama_bridge import normalize_ollama_host


class NormalizeOllamaHostTests(unittest.TestCase):
    def test_host_values(self):
        cases = (
            ("127.0.0.1:11434", "http://127.0.0.1:11434"),
            ("localhost:11434", "http://localhost:11434"),
            ("http://localhost:11434", "http://localhost:11434"),
            ("https://example.test:11434", "https://example.test:11434"),
            ("http://localhost:11434/", "http://localhost:11434"),
            ("", "http://localhost:11434"),
            ("[::1]:11434", "http://[::1]:11434"),
            ("  localhost:11434  ", "http://localhost:11434"),
            ("   ", "http://localhost:11434"),
            ("HTTPS://example.test:11434", "HTTPS://example.test:11434"),
        )
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(normalize_ollama_host(value), expected)


if __name__ == "__main__":
    unittest.main()
