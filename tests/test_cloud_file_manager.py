import unittest
from urllib.parse import parse_qs

from cloud_file_manager import build_tag_string, parse_metadata


class S3ArgumentTests(unittest.TestCase):
    def test_build_tag_string_url_encodes_reserved_characters(self):
        encoded = build_tag_string([
            "project=TechNova",
            "description=release & verify",
            "path=docs/release notes",
        ])

        self.assertEqual(
            parse_qs(encoded),
            {
                "project": ["TechNova"],
                "description": ["release & verify"],
                "path": ["docs/release notes"],
            },
        )

    def test_build_tag_string_rejects_missing_separator(self):
        with self.assertRaisesRegex(ValueError, "key=value"):
            build_tag_string(["missing-separator"])

    def test_build_tag_string_handles_empty_input(self):
        self.assertEqual(build_tag_string([]), "")

    def test_parse_metadata_preserves_equals_in_value(self):
        self.assertEqual(
            parse_metadata(["author=Harsh", "note=build=green"]),
            {"author": "Harsh", "note": "build=green"},
        )

    def test_parse_metadata_rejects_missing_separator(self):
        with self.assertRaisesRegex(ValueError, "key=value"):
            parse_metadata(["invalid-metadata"])


if __name__ == "__main__":
    unittest.main()
