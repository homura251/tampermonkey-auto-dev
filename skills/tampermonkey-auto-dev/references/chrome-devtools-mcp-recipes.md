# Chrome DevTools MCP Recipes

## Scope

在以下场景优先读取本文件：
- 需要把 `.user.js` 注入当前页面并立刻验证效果
- Playwright 抓不到元素，或页面在真实标签页里行为更稳定
- 需要联合 DOM、console、network 证据定位脚本失效原因
- 需要在 SPA 页面上做小步快跑式调试，而不是每次整段流程重放

## Default loop

1. 选中目标标签页，确认 URL 正确。
2. 导航或刷新到目标状态，但不要过早丢失现有调试上下文。
3. 获取快照，确认关键节点是否存在，以及文本、属性、层级是否稳定。
4. 用 `scripts/make_inject_snippet.py` 生成注入片段。
5. 用 evaluate 执行注入代码。
6. 用 evaluate 返回结构化断言结果。
7. 失败时先看 console 和 network，再决定是否切到 Playwright。

## Injection pattern

优先用脚本生成 DevTools `evaluate_script` 可直接执行的函数，减少临场拼接：

```bash
python scripts/build_devtools_eval.py \
  --input output/userscripts/example.user.js \
  --assert-file output/userscripts/example.assert.js \
  --output output/userscripts/example.devtools-eval.js
```

其中 `example.assert.js` 应该只包含一个 sync 或 async 函数声明，例如：

```js
() => ({
  ok: Boolean(document.querySelector('[data-test="ready"]')),
  checks: [
    {
      name: "ready marker exists",
      pass: Boolean(document.querySelector('[data-test="ready"]')),
    },
  ],
  error: null,
})
```

如果没有独立断言文件，再退回到 `scripts/make_inject_snippet.py` + 手工包裹 evaluate。

生成注入片段：

```bash
python scripts/make_inject_snippet.py \
  --input output/userscripts/example.user.js \
  --output output/userscripts/example.inject.js
```

如果需要在 DevTools evaluate 中直接包裹执行，优先使用这种结构：

```js
async () => {
  try {
    // paste generated inject snippet here
    return { ok: true, stage: "inject", error: null };
  } catch (error) {
    return {
      ok: false,
      stage: "inject",
      error: String(error && error.stack ? error.stack : error),
    };
  }
}
```

要求：
- 注入结果必须显式返回 `ok`
- 注入失败时返回可序列化错误，不要只依赖控制台
- 如果脚本有幂等保护，重复注入前先确认保护逻辑是否生效

## Assertion pattern

断言返回对象保持固定形状，便于多轮比较：

```js
() => {
  const button = document.querySelector('[data-test="auto-dev-button"]');
  const banner = document.querySelector('.result-banner');

  const checks = [
    { name: "button exists", pass: Boolean(button) },
    { name: "banner visible", pass: Boolean(banner && banner.offsetParent) },
    { name: "button text", pass: button?.textContent?.includes("Run") === true },
  ];

  return {
    ok: checks.every((item) => item.pass),
    checks,
    error: null,
  };
}
```

要求：
- 每个关键结果都落成单独 `check`
- `ok` 只能来自 `checks.every(...)`
- 不要把“页面没报错”当成功

## SPA debugging pattern

遇到异步渲染或局部换页时，优先检查：
- 目标节点是否晚于首次快照才出现
- 脚本是否只在初次加载执行，没有监听后续路由变化
- 页面是否反复重渲染，导致注入节点被框架回收

可在 evaluate 中先做轻量探测：

```js
() => {
  return {
    readyState: document.readyState,
    location: location.href,
    targetCount: document.querySelectorAll('[data-test="target"]').length,
    textFound: document.body.innerText.includes("Expected Text"),
  };
}
```

如果问题是“节点出现太晚”，优先改脚本，不要把 MCP 等待时间无限拉长。

## Evidence collection

出现失败时，按这个顺序补证据：

1. 快照确认节点结构是否变化
2. console 确认是否有运行时异常
3. network 确认接口是否失败、重定向或返回空数据
4. 再次 evaluate 读取局部 DOM/状态，避免只凭截图猜

## Switch criteria

切到 Playwright MCP 的典型条件：
- 需要稳定完成长链路交互，DevTools 手工驱动成本过高
- 需要文件上传、复杂键盘操作或多步表单填写
- 已经确认不是 DOM/console/network 层问题，而是交互编排更适合 Playwright

继续留在 DevTools MCP 的典型条件：
- 主要问题是元素定位、脚本注入、副作用缺失、SPA 重渲染
- 需要快速反复执行小段 evaluate 验证修复
- 需要查看 console 或 network 的即时证据
