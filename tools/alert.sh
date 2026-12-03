#!/usr/bin/env bash
# Upload alert: on failure open ONE GitHub issue per workflow (GitHub emails the owner),
# on the next success close it again. Never fails the job itself.
# usage: bash tools/alert.sh fail|ok
set -u
TITLE="⚠️ Upload rukk gayi: ${GITHUB_WORKFLOW}"
NUM=$(gh issue list --state open --search "in:title \"${GITHUB_WORKFLOW}\" Upload rukk gayi" --json number,title \
      -q ".[] | select(.title == \"${TITLE}\") | .number" 2>/dev/null | head -1)
RUN="${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}"
if [ "$1" = "fail" ]; then
  if [ -z "$NUM" ]; then
    gh issue create --title "$TITLE" --body "@${GITHUB_REPOSITORY_OWNER} **${GITHUB_WORKFLOW}** fail ho raha hai.

Run: ${RUN}

Agar log mein \`YOUTUBE LOGIN FAILED\` / \`invalid_grant\` likha hai to YouTube token toot gaya hai: Claude ko bata dein \"token ka masla aa gaya\".
Jab agla run kaamyab hoga, yeh issue khud band ho jayega." || true
  else
    echo "alert already open: #$NUM"
  fi
else
  if [ -n "$NUM" ]; then
    gh issue close "$NUM" --comment "✅ Theek ho gaya, run kaamyab: ${RUN}" || true
  fi
fi
exit 0
