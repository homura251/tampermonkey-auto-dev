# Userscript Metadata

## Required keys

- `@name`: script display name
- `@namespace`: ownership namespace
- `@version`: semantic version (`x.y.z`)
- `@description`: behavior summary
- `@match` or `@include`: URL scope
- `@grant`: requested API permissions
- `@run-at`: execution timing

## Permission policy

- 默认使用 `@grant none`，只有确实用到 GM API 才增加权限。
- 不要一次性申请所有 GM 权限。
- `@match` 优先精确域名和路径，避免 `*://*/*`。

## Common grant examples

- `GM_addStyle`: inject CSS
- `GM_xmlhttpRequest`: cross-origin requests
- `GM_getValue` / `GM_setValue`: persistent storage
- `GM_registerMenuCommand`: manual menu actions

## Run timing

- `document-start`: hook early page bootstrap
- `document-end`: run after DOM parsed
- `document-idle`: default stable choice for most UI scripts

