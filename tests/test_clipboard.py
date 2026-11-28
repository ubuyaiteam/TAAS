import re
import unittest

from taas.clipboard import html_clipboard_bytes


class HtmlClipboardTests(unittest.TestCase):
    def test_cf_html_offsets_use_utf8_byte_positions(self):
        fragment = "<h2>Résumé 日本</h2><p>Text</p>"
        payload = html_clipboard_bytes(fragment)
        header, document = payload.split(b"<html", 1)
        document = b"<html" + document
        offsets = {
            key.decode("ascii"): int(value)
            for key, value in re.findall(
                rb"(StartHTML|EndHTML|StartFragment|EndFragment):(\d+)", header
            )
        }

        self.assertEqual(payload[offsets["StartHTML"]:offsets["EndHTML"]], document)
        self.assertEqual(
            payload[offsets["StartFragment"]:offsets["EndFragment"]],
            fragment.encode("utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
