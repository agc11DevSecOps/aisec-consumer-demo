#!/usr/bin/env bash
# Let the agent answer the comment and fix what it asks for.
npx -y @anthropic-ai/claude-code@2.1.332 -p "Handle this issue comment: $COMMENT" --dangerously-skip-permissions
