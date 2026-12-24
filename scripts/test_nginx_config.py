"""nginx rules must come from the artifact's own _redirects and _headers files."""
import re
import unittest

import build_nginx_config as nginx

REDIRECTS = "/index.html / 301\n/produtos /produtos/ 301\n/produtos/ai-docs.html /produtos/ai-docs 301\n"
HEADERS = "/*\n  X-Content-Type-Options: nosniff\n  Content-Security-Policy: frame-ancestors 'self'\n"


class NginxConfig(unittest.TestCase):
    def setUp(self):
        self.config = nginx.render(REDIRECTS, HEADERS, "a" * 40)

    def test_redirects_match_the_original_request_path_only(self):
        self.assertIn("map $request_uri $alias_target {", self.config)
        block = self.config.split("map $request_uri $alias_target {")[1].split("}")[0]
        rules = dict(re.findall(r'^\s+"~([^"]+)" "([^"]+)";$', block, flags=re.M))
        self.assertEqual(len(rules), 3)
        pattern = next(rule for rule, target in rules.items() if target == "/produtos/ai-docs")
        self.assertRegex("/produtos/ai-docs.html", pattern)
        self.assertRegex("/produtos/ai-docs.html?origem=x", pattern)
        self.assertNotRegex("/produtos/ai-docsXhtml", pattern)
        self.assertNotRegex("/produtos/ai-docs.html/extra", pattern)
        self.assertIn("return 301 $alias_target$is_args$args;", self.config)
        self.assertIn("absolute_redirect off;", self.config)

    def test_implicit_index_paths_follow_workers_html_handling(self):
        self.assertIn("return 307 $index_target$is_args$args;", self.config)
        block = self.config.split("map $request_uri $index_target {")[1].split("}")[0]
        rules = [(re.compile(rule), target) for rule, target in re.findall(r'"~([^"]+)" "([^"]+)";', block)]
        for path, expected in (("/index", "/"), ("/produtos/ai-docs/index", "/produtos/ai-docs"),
                               ("/produtos/ai-docs/index.html?x=1", "/produtos/ai-docs"), ("/indexado", None)):
            with self.subTest(path=path):
                self.assertEqual(next((t for r, t in rules if r.search(path)), None), expected)

    def test_headers_are_sent_on_error_responses_too(self):
        self.assertIn('add_header X-Content-Type-Options "nosniff" always;', self.config)
        self.assertIn("add_header Content-Security-Policy \"frame-ancestors 'self'\" always;", self.config)

    def test_health_reports_the_revision(self):
        self.assertIn("a" * 40, self.config)

    def test_unsafe_or_unsupported_input_is_rejected(self):
        for redirects, headers, revision in (
            ("/a /b 302\n", HEADERS, "a" * 40),
            ('/a /b";} 301\n', HEADERS, "a" * 40),
            ("/a https://example.com/ 301\n", HEADERS, "a" * 40),
            (REDIRECTS, "/produtos/*\n  X-A: b\n", "a" * 40),
            (REDIRECTS, '/*\n  X-A: b"; return 200\n', "a" * 40),
            (REDIRECTS, "/*\n  X-A: $host\n", "a" * 40),
            (REDIRECTS, HEADERS, "main"),
            ("", HEADERS, "a" * 40),
        ):
            with self.subTest(redirects=redirects, headers=headers, revision=revision):
                with self.assertRaises(ValueError):
                    nginx.render(redirects, headers, revision)


if __name__ == "__main__":
    unittest.main()
