"""Regression tests for structural documentation checks (not service tests)."""

import unittest

import check_docs as checker


class TeachingChecks(unittest.TestCase):
    def check_text(self, text):
        errors = []
        checker.check_teaching_structure(checker.ROOT / "docs/test-fixture.md", text, errors)
        return errors

    def sample(self, code="ip route", row="ip route", number=1):
        return (
            "<!-- BEGIN BEGINNER FOUNDATION -->\n"
            f"~~~bash\n{code}\n~~~\n\n"
            "<!-- LINE-BY-LINE TEST -->\n"
            "| Line | Command | What it does |\n|---:|---|---|\n"
            f"| {number} | <code>{row}</code> | Reads the IPv4 route table. |\n"
        )

    def test_matching_command(self):
        self.assertEqual([], self.check_text(self.sample()))

    def test_stale_command_rejected(self):
        self.assertTrue(self.check_text(self.sample(row="ip -6 route")))

    def test_wrong_number_rejected(self):
        self.assertTrue(self.check_text(self.sample(number=2)))

    def test_escaped_html_and_pipe(self):
        self.assertEqual([], self.check_text(self.sample("a | b > c", "a &#124; b &gt; c")))

    def test_missing_immediate_table(self):
        self.assertTrue(self.check_text("<!-- BEGIN BEGINNER FOUNDATION -->\n~~~bash\nip route\n~~~\n"))

    def test_extra_row_rejected(self):
        text = self.sample() + "| 2 | <code>ip rule</code> | Reads policy. |\n"
        self.assertTrue(self.check_text(text))

    def test_blank_code_lines_do_not_count(self):
        self.assertEqual([], self.check_text(self.sample(code="\nip route\n")))

    def test_missing_objective_workbook_rejected(self):
        errors = []
        checker.check_workbook("### 200.1 One section\nPurpose: test\n1. A\n2. B\n3. C\nCheck: D\n", errors)
        self.assertTrue(errors)

    def test_complete_workbook(self):
        errors = []
        checker.check_workbook((checker.ROOT / "docs/objective-workbook.md").read_text(encoding="utf-8"), errors)
        self.assertEqual([], errors)


if __name__ == "__main__":
    unittest.main()
