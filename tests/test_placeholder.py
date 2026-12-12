"""Test for the placeholder library.

It passes only if ``make setup`` has put ``src/`` on the import path, so a
green run shows that both commands work.
"""

import unittest

import placeholder


class EchoTest(unittest.TestCase):
    def test_echo_returns_its_argument(self):
        self.assertEqual(placeholder.echo(1729), 1729)


if __name__ == "__main__":
    unittest.main()
