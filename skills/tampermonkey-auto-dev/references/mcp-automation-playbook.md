# MCP Automation Playbook

## Tool routing

1. Start with Chrome DevTools MCP for most userscript debugging and validation.
2. Use Playwright MCP when high-level page interaction is simpler there or DevTools becomes inefficient.
3. Switch tools as soon as one path becomes flaky or cannot locate the needed element.
4. Treat any executed MCP path with explicit assertions as valid verification; do not require a final Playwright-only pass.

## End-to-end loop

1. Navigate to target page.
2. Wait for the page state that the script actually depends on.
3. Capture snapshot and locate stable selectors.
4. Generate inject snippet from `.user.js`.
5. Evaluate snippet in page context.
6. Trigger user flow (click/type/scroll/wait).
7. Assert DOM/URL/network/storage side effects.
8. If the run fails, inspect evidence in the current tool first, then switch tools if that is faster than pushing through.
9. Repeat across regression URLs and state variants.

## Chrome DevTools MCP checklist

- Navigate/select the live tab and inspect the page before injecting.
- Read `references/chrome-devtools-mcp-recipes.md` when you need concrete injection or assertion templates.
- Use DOM snapshots or page evaluation to confirm whether nodes exist, moved, or render late.
- Capture console errors for stack traces.
- Inspect failed network requests and payloads.
- Verify script side effects in live DOM.
- Re-run targeted checks after fixes without discarding the entire session.
- Use performance trace only if script causes slowness.

## Playwright MCP checklist

- Navigate when the flow is mostly linear and interactions are easy to script there.
- Snapshot before interaction if refs may drift.
- Interact with click/type/select/press/upload primitives.
- Evaluate injected script or assertion code and return a structured result.
- Collect console and network events when they help close the loop faster.

## Assertion contract

Use a JSON-serializable object for every check:

```js
{
  ok: true,
  checks: [
    { name: "button inserted", pass: true },
    { name: "style applied", pass: true }
  ],
  error: null
}
```

Treat missing assertions as failure. Do not claim success without explicit `pass: true` checks.

