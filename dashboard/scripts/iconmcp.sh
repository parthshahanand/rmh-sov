#!/usr/bin/env bash
# usage: iconmcp.sh <tool> '<json args>'
curl -s -X POST https://iconmcp.com/mcp -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" -H "mcp-protocol-version: 2025-06-18" \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/call\",\"params\":{\"name\":\"$1\",\"arguments\":$2}}"
