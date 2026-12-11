#!/bin/sh
set -eu
cd "$(dirname "$0")"
npm install
npm run build:native || echo 'Native build unavailable; JS fallback remains usable.'
npm test
