#!/bin/sh
# Wraps the artifact-style index.html into a full document for static hosting.
set -e
mkdir -p dist && rm -rf dist/img dist/3d && cp -R img dist/img && cp -R 3d dist/3d
{
  printf '%s\n' '<!doctype html>' '<html lang="en">' '<head>' '<meta charset="utf-8">' \
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' \
    '<meta name="description" content="Noctua, a concept site for a fictional watch brand: five watches rendered in Blender, each in a lit stone niche. Built by 7web Consulting.">' \
    '<meta name="theme-color" content="#050506">' \
    '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Ccircle cx=%2216%22 cy=%2216%22 r=%2213%22 fill=%22%23050506%22 stroke=%22%23e0a45a%22 stroke-width=%222%22/%3E%3Cpath d=%22M16 8v8l5 3%22 stroke=%22%23f2ede6%22 stroke-width=%222%22 fill=%22none%22 stroke-linecap=%22round%22/%3E%3C/svg%3E">' \
    '</head>' '<body>'
  cat index.html
  printf '%s\n' '</body>' '</html>'
} > dist/index.html
