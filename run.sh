#!/usr/bin/env bash
exec python3 vite_bo_tune.py --project-dir . --n-calls 60 --n-initial-points 15 --runs 3 \
  --plugin-import "import vue from '@vitejs/plugin-vue'; import tailwindcss from '@tailwindcss/vite'" \
  --plugin-use "vue(), tailwindcss()"
