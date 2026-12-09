#!/usr/bin/env bash
# PreToolUse/Skill guard: the running session's model+effort must match the
# model/effort declared in the invoked skill's SKILL.md frontmatter.
# Mismatch -> deny the Skill call and tell the user how to fix it.
# Skills that declare neither field are ignored (exit 0 = no opinion).
set -uo pipefail

payload="$(cat)"
j() { jq -r "$1" <<<"$payload" 2>/dev/null; }

skill="$(j '.tool_input.skill // empty')"
[ -n "$skill" ] || exit 0

proj="${CLAUDE_PROJECT_DIR:-$(j '.cwd // empty')}"
file=""
for dir in "$proj/.claude/skills" "$proj/.agents/skills" "$HOME/.claude/skills"; do
  if [ -f "$dir/$skill/SKILL.md" ]; then file="$dir/$skill/SKILL.md"; break; fi
done
[ -n "$file" ] || exit 0

# Read one key out of the leading --- frontmatter block only.
fm() {
  awk -v k="$1" '
    /^---[ \t]*\r?$/ { n++; if (n >= 2) exit; next }
    n == 1 {
      if (index($0, k ":") == 1) {
        sub(/^[^:]*:[ \t]*/, ""); gsub(/\r$/, "");
        gsub(/^["'\'']|["'\'']$/, ""); print; exit
      }
    }' "$file"
}
want_model="$(fm model)"
want_effort="$(fm effort)"
[ -n "$want_model$want_effort" ] || exit 0
[ "$want_model" = "inherit" ] && want_model=""

# Current effort: hook payload, else CLAUDE_EFFORT.
cur_effort="$(j 'if (.effort|type) == "object" then (.effort.level // "") else (.effort // "") end')"
[ -n "$cur_effort" ] || cur_effort="${CLAUDE_EFFORT:-}"

# Current model: last assistant message in the transcript (hook payload carries no model).
cur_model=""
tp="$(j '.transcript_path // empty')"
if [ -n "$tp" ] && [ -f "$tp" ]; then
  cur_model="$(tac "$tp" 2>/dev/null \
    | jq -r 'select(.type == "assistant") | .message.model // empty' 2>/dev/null \
    | head -n 1)"
fi

problems=()

if [ -n "$want_model" ] && [ -n "$cur_model" ]; then
  ok=0
  case "$want_model" in
    opus|sonnet|haiku|fable)
      # family alias: match against the model id's family segment
      case "$cur_model" in *"-$want_model-"*|*"-$want_model"|"$want_model"|*".$want_model"*) ok=1 ;; esac
      case "$cur_model" in *"$want_model"*) ok=1 ;; esac
      ;;
    *) [ "$cur_model" = "$want_model" ] && ok=1 ;;
  esac
  [ "$ok" -eq 1 ] || problems+=("model: session is '$cur_model', skill declares '$want_model'")
fi

if [ -n "$want_effort" ] && [ -n "$cur_effort" ]; then
  [ "$cur_effort" = "$want_effort" ] || \
    problems+=("effort: session is '$cur_effort', skill declares '$want_effort'")
fi

if [ "${#problems[@]}" -eq 0 ]; then exit 0; fi

reason="Blocked /$skill: session does not match the skill's declared configuration."
for p in "${problems[@]}"; do reason="$reason"$'\n'"  - $p"; done
reason="$reason"$'\n'"Switch with /model${want_model:+ $want_model}${want_effort:+ and /effort $want_effort}, then invoke /$skill again."

jq -nc --arg r "$reason" '{
  systemMessage: $r,
  hookSpecificOutput: {
    hookEventName: "PreToolUse",
    permissionDecision: "deny",
    permissionDecisionReason: $r
  }
}'
exit 0
