# SHIELD Phase 2 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 在现有 MVP 上补齐动态监测、路由器联动策略输出和 Markdown 报告导出能力。

**Architecture:** 新增 runtime 分析引擎解析 ADB/日志文本并生成运行时风险；新增 router 策略模块把静态与动态结果转换成家庭网关可执行建议；新增 report 导出模块将报告转为 Markdown。FastAPI 增加三个接口并由前端调用展示。

**Tech Stack:** Python 3.11+, FastAPI, pytest, 原生 HTML/CSS/JS

### Task 1: 运行时分析引擎

**Files:**
- Create: `app/runtime/analyzer.py`
- Test: `tests/test_runtime_analyzer.py`

**Step 1: 写失败测试**
- 覆盖：可识别明文外连、后台高频唤醒、可疑域名。

**Step 2: 跑测试确认失败**
- Run: `pytest tests/test_runtime_analyzer.py -q`
- Expected: ImportError 或断言失败

**Step 3: 写最小实现**
- 输入日志文本，输出 findings/summary/score/risk_level。

**Step 4: 回归测试**
- Run: `pytest tests/test_runtime_analyzer.py -q`
- Expected: PASS

### Task 2: 联动策略与报告导出

**Files:**
- Create: `app/router/policy.py`
- Create: `app/report/markdown.py`
- Test: `tests/test_router_policy.py`
- Test: `tests/test_markdown_report.py`

**Step 1: 写失败测试**
- 覆盖：高危时生成阻断策略；报告导出包含摘要和明细。

**Step 2: 跑测试确认失败**
- Run: `pytest tests/test_router_policy.py tests/test_markdown_report.py -q`
- Expected: FAIL

**Step 3: 写最小实现**
- 将 findings 映射为 router_actions；将报告字典渲染为 Markdown。

**Step 4: 回归测试**
- Run: `pytest tests/test_router_policy.py tests/test_markdown_report.py -q`
- Expected: PASS

### Task 3: API 与前端集成

**Files:**
- Modify: `app/main.py`
- Modify: `app/static/index.html`
- Modify: `app/static/app.js`
- Modify: `app/static/styles.css`
- Test: `tests/test_api_phase2.py`

**Step 1: 写失败测试**
- 新接口：`/api/runtime/analyze`、`/api/router/policy`、`/api/report/markdown`。

**Step 2: 跑测试确认失败**
- Run: `pytest tests/test_api_phase2.py -q`
- Expected: FAIL

**Step 3: 写最小实现并前端接入**
- 实现三个接口并在页面新增“运行时日志分析”和“导出 Markdown 报告”按钮。

**Step 4: 全量测试**
- Run: `pytest -q`
- Expected: 全部 PASS
