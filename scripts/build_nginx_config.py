#!/usr/bin/env python3
"""Render the local nginx config from the artifact's _redirects and _headers files."""
from pathlib import Path
import re
import sys

PATH = re.compile(r"/[A-Za-z0-9._/-]*")
HEADER = re.compile(r"  ([A-Za-z-]+): ([^\"\\$\x00-\x1f]+)")
REVISION = re.compile(r"[0-9a-f]{40}")

TEMPLATE = """\
worker_processes auto;
pid /tmp/nginx.pid;
error_log /dev/stderr warn;

events {
    worker_connections 512;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    charset utf-8;
    access_log /dev/stdout;
    server_tokens off;
    sendfile on;
    gzip on;
    gzip_vary on;
    gzip_types text/css text/javascript application/javascript application/xml image/svg+xml;
    client_max_body_size 1k;
    client_body_temp_path /tmp/client_temp;
    proxy_temp_path /tmp/proxy_temp;
    fastcgi_temp_path /tmp/fastcgi_temp;
    uwsgi_temp_path /tmp/uwsgi_temp;
    scgi_temp_path /tmp/scgi_temp;

    # $request_uri keeps the original request, so internal file lookups never redirect.
    map $request_uri $alias_target {
        default "";
__REDIRECTS__
    }

    # Same answer as Workers' auto-trailing-slash for /folder/index and /file/index.
    map $request_uri $index_target {
        default "";
__INDEXES__
    }

    server {
        listen 8080;
        root /srv/site;
        absolute_redirect off;
        error_page 404 /404.html;
__HEADERS__

        if ($alias_target) {
            return 301 $alias_target$is_args$args;
        }
        if ($index_target) {
            return 307 $index_target$is_args$args;
        }

        location = /healthz {
            access_log off;
            default_type application/json;
            return 200 '{"status":"ok","revision":"__REVISION__"}';
        }

        location = /404.html {
            internal;
        }

        location / {
            try_files $uri $uri.html $uri/index.html =404;
        }
    }
}
"""


def parse_redirects(text):
    rules = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 3 or parts[2] != "301" or not all(PATH.fullmatch(p) for p in parts[:2]):
            raise ValueError(f"unsupported redirect: {line!r}")
        rules.append((parts[0], parts[1]))
    if not rules:
        raise ValueError("no redirects found")
    return rules


def parse_headers(text):
    lines = text.splitlines()
    matches = [HEADER.fullmatch(line) for line in lines[1:]]
    if len(lines) < 2 or lines[0] != "/*" or not all(matches):
        raise ValueError("unsupported headers file")
    return [match.groups() for match in matches]


def index_paths(redirects):
    for source, target in redirects:
        if source.endswith("/index.html"):
            yield source.removesuffix(".html"), target
        elif source.endswith(".html"):
            yield target + "/index", target
            yield target + "/index.html", target


def map_rules(pairs):
    return "\n".join(f'        "~^{source.replace(".", "[.]")}(?:[?]|$)" "{target}";' for source, target in pairs)


def render(redirects, headers, revision):
    if not REVISION.fullmatch(revision):
        raise ValueError("revision must be a full commit SHA")
    aliases = parse_redirects(redirects)
    declared = "\n".join(
        f'        add_header {name} "{value}" always;' for name, value in parse_headers(headers))
    return (TEMPLATE.replace("__REDIRECTS__", map_rules(aliases))
            .replace("__INDEXES__", map_rules(index_paths(aliases))).replace("__HEADERS__", declared)
            .replace("__REVISION__", revision))


if __name__ == "__main__":
    artifact, output, commit = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    output.write_text(render((artifact / "_redirects").read_text(encoding="utf-8"),
                             (artifact / "_headers").read_text(encoding="utf-8"), commit), encoding="utf-8")
    # Both files are deployment metadata; they are not pages.
    (artifact / "_redirects").unlink()
    (artifact / "_headers").unlink()
