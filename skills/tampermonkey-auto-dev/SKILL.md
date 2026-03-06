---
name: tampermonkey-auto-dev
description: 面向 Tampermonkey/Greasemonkey/userscript 的创建、修改、重构与排障技能。用于开发 `.user.js` 脚本、校验元数据，并选择合适的 MCP 浏览器通道完成脚本注入、断言验证和回归测试。适用于页面 DOM 变更、SPA 异步渲染、`@match`/`@grant` 调整、新功能实现，以及需要优先使用 Chrome DevTools MCP、必要时切换 Playwright MCP 的自动化调试场景。
---

# Tampermonkey Auto Dev

## Target

交付可安装、可验证、可回归的油猴脚本。不要停留在“只给代码”，要根据站点兼容性选择浏览器 MCP，并给出实际断言结果。

## Workflow

1. 固化输入与假设
- 记录目标 URL、触发时机、预期行为、失败现象、登录态要求、是否为 SPA。
- 缺少关键信息时先采用最小可行假设，并在交付时明确标注。

2. 盘点现状
- 先读取现有 `.user.js`、相关页面约束、已有脚本或测试痕迹，再决定是补丁式修改还是重建。
- 新建脚本时优先使用 `scripts/scaffold_userscript.py` 和 `assets/template.user.js`，不要重复手写头部。

3. 实现脚本
- 默认使用 `document-idle`；只有确实需要抢先 hook 页面启动流程时才改为 `document-start`。
- 在 SPA 或局部异步刷新的页面中，加入幂等初始化、防重复注入、`MutationObserver`/轮询/路由监听等兜底。
- 优先选择稳定定位方式：`data-*`/语义属性/文本锚点 优于脆弱 class 链。
- 对缺失节点、重复执行、网络超时、页面局部重渲染做容错，避免脚本直接崩溃。
- 只申请必要 `@grant`，保持最小权限。

4. 做静态校验
- 运行 `scripts/validate_userscript.py <script.user.js>`。
- 修复所有元数据错误后再进入浏览器验证。
- 对过宽 `@match`、多余 `@grant`、不必要的早期 `@run-at` 给出收窄方案。

5. 选择浏览器通道
- 默认优先 Chrome DevTools MCP：更适合实时 DOM 检查、控制台异常、网络请求、脚本注入和 SPA 诊断。
- 走 Chrome DevTools MCP 时，优先读取 `references/chrome-devtools-mcp-recipes.md` 中的注入、断言和切换模板。
- 在高层交互更直接或 DevTools 操作成本更高时使用 Playwright MCP，例如稳定表单流、多步导航、键盘/上传类交互。
- 任一通道出现卡住、元素抓不到、断言不稳定时，立即切换，不要强行坚持单一路径。
- 使用 `scripts/make_inject_snippet.py` 将 `.user.js` 转为注入片段，再通过当前 MCP 的 evaluate 能力执行。
- 需要减少上下文拼装时，优先用 `scripts/build_devtools_eval.py` 直接生成 Chrome DevTools `evaluate_script` 可执行函数。

6. 执行自动化验证
- 导航到目标页面，等待脚本所需状态，再采样 DOM 并注入脚本。
- 程序化触发页面行为，并返回显式断言对象；没有断言就不算验证完成。
- 失败时优先在当前会话内抓取控制台、网络、DOM 证据，再决定是否切换另一条 MCP 路径复测。

7. 做回归并交付
- 至少覆盖用户指定的关键 URL 和关键状态；未给出时，覆盖最容易失效的 2 到 3 个状态。
- 输出变更点、验证步骤、通过/失败断言、剩余风险，以及仍需人工确认的场景。

## Browser Routing

- 把 Chrome DevTools MCP 当作默认验证/诊断通道，而不是“仅在失败后才用”的后备选项。
- 把 Playwright MCP 当作兼容通道，用在它更省步骤或更稳定的交互链路上。
- 允许“DevTools 复现并诊断，Playwright 补跑回归”或反过来，不要求固定顺序。
- 不允许声称“已验证”但没有实际执行任一 MCP 路径的断言。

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

# 4) 生成 Chrome DevTools evaluate_script 函数
python scripts/build_devtools_eval.py \
  --input output/userscripts/demo-auto-script.user.js \
  --assert-file output/userscripts/demo-auto-script.assert.js \
  --output output/userscripts/demo-auto-script.devtools-eval.js
```

## References

- 元数据规范与权限策略：`references/userscript-metadata.md`
- MCP 自动化闭环与断言模式：`references/mcp-automation-playbook.md`
- Chrome DevTools MCP 注入/断言模板：`references/chrome-devtools-mcp-recipes.md`

## Deliverable Standard

1. 脚本文件 `.user.js` 可直接安装
2. 校验命令可通过
3. 至少一条 MCP 自动化验证路径已执行并有显式结果
4. 明确列出未覆盖场景、切换过的工具路径与后续建议
