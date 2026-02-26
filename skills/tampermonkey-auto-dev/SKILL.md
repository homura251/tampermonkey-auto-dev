---
name: tampermonkey-auto-dev
description: 全自动 Tampermonkey/Greasemonkey/userscript 开发与调试技能。用于创建、修改、重构或排障 `.user.js` 脚本，并通过 MCP 浏览器工具完成自动导航、脚本注入、断言验证和回归测试。适用于修复页面 DOM 变更导致的脚本失效、补齐 `@match`/`@grant` 元数据、按需求实现新功能、以及对多个目标 URL 进行自动化回归。
---

# Tampermonkey Auto Dev

## Goal

产出可运行、可验证、可回归的油猴脚本，不停留在“只给代码”。每次任务都必须走完：
1. 脚本生成或修改
2. 元数据校验
3. MCP 自动化验证
4. 回归结果总结

## Workflow

1. 明确输入
- 获取目标站点 URL、触发条件（页面加载/点击/滚动/异步加载后）、预期结果、失败现象。
- 若缺关键输入，先给默认值并标注假设，不阻塞开发。

2. 脚手架与元信息
- 优先运行 `scripts/scaffold_userscript.py` 生成 `.user.js` 初版。
- 必须包含 `@name`、`@namespace`、`@version`、`@description`、`@match`(或 `@include`)、`@grant`、`@run-at`。
- 使用 `assets/template.user.js` 作为结构参考，避免重复手写头部。

3. 实现业务逻辑
- 默认使用 `document-idle`，在 SPA 场景增加 `MutationObserver` 或轮询兜底。
- 对选择器失败和网络失败做容错，避免脚本直接崩溃。
- 仅申请必要 `@grant`，最小权限原则。

4. 本地静态校验
- 运行 `scripts/validate_userscript.py <script.user.js>`。
- 有错误必须修复后再进入浏览器验证。
- 对 `*://*/*` 这类超宽匹配给出风险提示并尽量收窄。

5. MCP 自动化验证（强制）
- 优先使用 Chrome DevTools MCP 进行调试：控制台监控 -> 网络请求分析 -> 注入脚本 -> DOM 诊断。
- 使用 Playwright MCP 进行验证：导航 -> 采样 DOM -> 注入脚本 -> 断言结果 -> 回归。
- 若 Chrome DevTools MCP 不可用，才全流程降级到 Playwright MCP。
- 不允许声称“已验证”但未执行 MCP 实测。

6. 回归与交付
- 至少覆盖用户给出的关键 URL/页面状态（登录态、无数据态、分页态等）。
- 输出变更点、验证步骤、通过/失败断言、剩余风险。

## MCP Usage Rules

1. Chrome DevTools MCP 为默认路径
- 使用控制台监控、网络请求分析、DOM 检查完成主链路验证。
- 使用脚本 `scripts/make_inject_snippet.py` 将 `.user.js` 转为可注入片段，再用 MCP evaluate 执行。

2. Playwright MCP 为验证路径
- 在 Chrome DevTools MCP 调试完成后启用：导航 -> 快照 -> 注入 -> 断言 -> 回归。
- 若 Chrome DevTools MCP 不可用，可直接使用 Playwright MCP 完成全流程验证。

3. 自动化优先
- 优先程序化触发页面行为（点击、输入、滚动、等待特定文本）。
- 仅在站点安全策略阻断自动化时，才请求用户补充人工步骤。

## Commands

```bash
# 1) 生成脚本骨架
python scripts/scaffold_userscript.py \
  --name "Demo Auto Script" \
  --namespace "codex.local" \
  --description "Auto-generated userscript" \
  --match "https://example.com/*" \
  --out "output/userscripts/demo-auto-script.user.js"

# 2) 校验元数据
python scripts/validate_userscript.py output/userscripts/demo-auto-script.user.js

# 3) 生成 MCP 注入片段
python scripts/make_inject_snippet.py \
  --input output/userscripts/demo-auto-script.user.js \
  --output output/userscripts/demo-auto-script.inject.js
```

## References

- 元数据规范与权限策略：`references/userscript-metadata.md`
- MCP 自动化闭环与断言模式：`references/mcp-automation-playbook.md`

## Deliverable Standard

1. 脚本文件 `.user.js` 可直接安装
2. 校验命令可通过
3. MCP 自动化验证已执行并有结果
4. 明确列出未覆盖场景和后续建议
