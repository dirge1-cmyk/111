# SHIELD MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个可运行的家庭场景 Android APK 安全扫描成品 MVP，支持上传、静态检测、风险评分和报告可视化。

**Architecture:** 后端使用 FastAPI 暴露扫描 API 并托管前端静态页。扫描引擎基于 APK 内容字符串提取与规则匹配实现高频风险检测，再输出结构化报告。前端提供一键上传与图表化结果展示。

**Tech Stack:** Python 3.11+, FastAPI, Pydantic, pytest, 原生 HTML/CSS/JS

### Task 1: 项目骨架

**Files:**
- Create: `app/main.py`
- Create: `app/models.py`
- Create: `app/scanner/rules.py`
- Create: `app/scanner/extractor.py`
- Create: `app/scanner/engine.py`
- Create: `app/static/index.html`
- Create: `app/static/app.js`
- Create: `app/static/styles.css`

**Step 1: 写失败测试**
- `tests/test_engine.py`
- `tests/test_api.py`

**Step 2: 跑测试确认失败**
- Run: `pytest -q`
- Expected: ImportError / AttributeError（功能未实现）

**Step 3: 写最小实现让测试通过**
- 实现字符串提取、规则匹配、风险评分与 API。

**Step 4: 跑测试确认通过**
- Run: `pytest -q`
- Expected: 全部 PASS

### Task 2: 文档和运行配置

**Files:**
- Create: `requirements.txt`
- Create: `README.md`

**Step 1: 写文档与依赖**
- 增加安装、运行、测试说明。

**Step 2: 验证命令**
- Run: `python -m uvicorn app.main:app --reload`
- Expected: 本地可访问扫描页面
