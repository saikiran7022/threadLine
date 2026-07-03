#!/usr/bin/env bash
# Temporary loop driver — drains inbox in batches of 10
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG="$REPO/scripts/_run_loop.log"

cd "$REPO"
source scripts/threadline_cursor_env.sh >>"$LOG" 2>&1

get_inbox_count() {
    python3 -c "import json; print(len(json.load(open('data/inbox.json'))))" 2>/dev/null || echo "ERROR"
}

BATCH=0
CONSECUTIVE_FAILURES=0
START_COUNT=$(get_inbox_count)

echo "=== LOOP START: inbox=$START_COUNT ===" | tee -a "$LOG"

while true; do
    COUNT=$(get_inbox_count)
    echo "" | tee -a "$LOG"
    echo "--- Batch $((BATCH+1)): inbox=$COUNT ---" | tee -a "$LOG"

    if [ "$COUNT" = "0" ]; then
        echo "=== DONE: inbox empty ===" | tee -a "$LOG"
        break
    fi

    if [ "$COUNT" = "ERROR" ]; then
        echo "ERROR: could not read inbox count" | tee -a "$LOG"
        CONSECUTIVE_FAILURES=$((CONSECUTIVE_FAILURES+1))
        if [ $CONSECUTIVE_FAILURES -ge 2 ]; then
            echo "=== STOP: 2 consecutive failures ===" | tee -a "$LOG"
            break
        fi
        continue
    fi

    BEFORE=$COUNT
    set +e
    python3 -u -m pipeline.run --judge --extract-limit 10 2>&1 | tee -a "$LOG"
    EXIT_CODE=$?
    set -e

    AFTER=$(get_inbox_count)
    if [ "$AFTER" = "ERROR" ]; then
        PROGRESS=0
    else
        PROGRESS=$((BEFORE - AFTER))
    fi

    echo "--- Batch $((BATCH+1)) done: exit=$EXIT_CODE, before=$BEFORE, after=$AFTER, progress=$PROGRESS ---" | tee -a "$LOG"
    BATCH=$((BATCH+1))

    if [ $EXIT_CODE -ne 0 ] && [ $PROGRESS -eq 0 ]; then
        CONSECUTIVE_FAILURES=$((CONSECUTIVE_FAILURES+1))
        echo "WARNING: failure with zero progress (consecutive=$CONSECUTIVE_FAILURES)" | tee -a "$LOG"
        if [ $CONSECUTIVE_FAILURES -ge 2 ]; then
            echo "=== STOP: 2 consecutive failures with no progress ===" | tee -a "$LOG"
            break
        fi
    else
        CONSECUTIVE_FAILURES=0
    fi

    if [ "$AFTER" = "0" ]; then
        echo "=== DONE: inbox empty after batch $BATCH ===" | tee -a "$LOG"
        break
    fi
done

END_COUNT=$(get_inbox_count)
echo "" | tee -a "$LOG"
echo "=== SUMMARY: start=$START_COUNT end=$END_COUNT batches=$BATCH ===" | tee -a "$LOG"
