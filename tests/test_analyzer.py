import unittest

from analyzer import (DATA, EMAIL_RE, clean_location, clean_skills, filter_jobs,
                      load_jobs, parse_experience, parse_salary)
from matcher import match_jobs, skills_to_learn


class AnalyzerTests(unittest.TestCase):
    def test_skills(self):
        self.assertEqual(clean_skills("JS | SpringBoot; js"), ["JavaScript", "Spring Boot"])

    def test_location(self):
        self.assertEqual(clean_location(" cochin "), "Kochi")

    def test_experience(self):
        self.assertEqual(parse_experience("2 to 4 years"), (2, 4))
        self.assertEqual(parse_experience("3+ years"), (3, None))
        self.assertEqual(parse_experience("Fresher"), (0, 0))
        self.assertEqual(parse_experience("some"), (None, None))

    def test_salary(self):
        self.assertEqual(parse_salary("Rs. 4,00,000 - 6,00,000 PA"), (4.0, 6.0))
        self.assertEqual(parse_salary("25k-50k per month"), (3.0, 6.0))
        self.assertEqual(parse_salary("Not disclosed"), (None, None))

    def test_email(self):
        self.assertTrue(EMAIL_RE.fullmatch("hr@example.com"))
        self.assertFalse(EMAIL_RE.fullmatch("careers[at]example.com"))

    def test_filter(self):
        found = filter_jobs(load_jobs(DATA), location="Cochin")
        self.assertTrue(len(found))
        self.assertEqual(set(found["location"]), {"Kochi"})

    def test_matcher(self):
        matches = match_jobs(load_jobs(DATA), ["SQL", "Git"])
        self.assertTrue(matches["match_pct"].is_monotonic_decreasing)
        for _, count in skills_to_learn(matches):
            self.assertGreater(count, 0)


if __name__ == "__main__":
    unittest.main()
