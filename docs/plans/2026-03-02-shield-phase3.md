# SHIELD Phase 3 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现真实路由器联动（MQTT/OpenWrt）、ADB 自动采集分析、PDF/DOCX 报告导出及答辩截图页。

**Architecture:** 在现有 API 之上新增 `integrations` 层承载外部系统交互，新增 `report/exporter` 负责 PDF/DOCX 文件生成并通过 `/exports` 提供下载。前端补充自动采集、策略下发、导出按钮与答辩页入口。所有外部执行均支持 dry-run 与依赖注入，确保本地可测。

**Tech Stack:** Python 3.11+, FastAPI, pytest, 标准库(zipfile/subprocess/urllib), 原生 HTML/CSS/JS

### Task 1: 先写失败测试

**Files:**
- Create: `tests/test_router_apply.py`
- Create: `tests/test_adb_collector.py`
- Create: `tests/test_report_exporter.py`
- Create: `tests/test_api_phase3.py`

**Step 1: 写失败测试**
- 覆盖路由下发 mock/mqtt/openwrt、ADB 采集过滤、pdf/docx 文件生成、新 API。

**Step 2: 跑测试确认失败**
- Run: `pytest tests/test_router_apply.py tests/test_adb_collector.py tests/test_report_exporter.py tests/test_api_phase3.py -q`
- Expected: ImportError / AttributeError

### Task 2: 实现 integrations + exporter

**Files:**
- Create: `app/integrations/router_apply.py`
- Create: `app/integrations/adb_collector.py`
- Create: `app/integrations/__init__.py`
- Create: `app/report/exporter.py`

**Step 1: 最小实现**
- 路由下发支持 mode=`mock|mqtt|openwrt`，`dry_run` 默认 true。
- ADB 采集支持 package 过滤。
- 导出支持 `pdf` 和 `docx`。

**Step 2: 跑对应测试**
- Run: `pytest tests/test_router_apply.py tests/test_adb_collector.py tests/test_report_exporter.py -q`
- Expected: PASS

### Task 3: API + 前端 + 答辩页

**Files:**
- Modify: `app/main.py`
- Modify: `app/static/index.html`
- Modify: `app/static/app.js`
- Modify: `app/static/styles.css`
- Create: `app/static/defense.html`
- Modify: `README.md`

**Step 1: 增加接口**
- `/api/runtime/collect-analyze`
- `/api/router/apply`
- `/api/report/export`
- 新增 `/defense` 页面。

**Step 2: 前端接入**
- 一键 ADB 采集分析、策略下发、PDF/DOCX 导出下载。

**Step 3: 全量验证**
- Run: `pytest -q`
- Expected: 全部 PASS
