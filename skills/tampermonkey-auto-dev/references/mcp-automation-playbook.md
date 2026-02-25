# MCP Automation Playbook

## Preferred tool path

1. Use Playwright MCP for core validation loop.
2. Use Chrome DevTools MCP for deep diagnostics.
3. Return to Playwright MCP for final pass.

## End-to-end loop

1. Navigate to target page.
2. Capture snapshot and locate stable selectors.
3. Generate inject snippet from `.user.js`.
4. Evaluate snippet in page context.
5. Trigger user flow (click/type/scroll/wait).
6. Assert DOM/URL/network side effects.
7. Repeat across regression URLs.

## Playwright MCP checklist

- Navigate: open the target URL.
- Snapshot: inspect element refs before interaction.
- Interact: click/type/select/press keys.
- Evaluate: inject script and return structured assertion result.
- Observe: collect console and network events when needed.

## Chrome DevTools MCP checklist

- Capture console errors for stack traces.
- Inspect failed network requests and payloads.
- Verify script side effects in live DOM.
- Use performance trace only if script causes slowness.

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

