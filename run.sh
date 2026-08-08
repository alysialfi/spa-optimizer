#!/usr/bin/env bash
# the tqdm bar switches itself off here because stdout is a file, watch console.log instead
nohup python3 vite_bo_tune.py --project-dir . --n-calls 60 --n-initial-points 15 --runs 3 --plugin-import "import vue from '@vitejs/plugin-vue'; import tailwindcss from '@tailwindcss/vite'" --plugin-use "vue(), tailwindcss()" > nohup.err 2>&1 &
echo "started pid $!"
echo "progress: tail -f \$(ls -td run_logs/*/ | head -1)console.log"
