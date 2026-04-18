# SHIELD 家庭 Android 应用安全扫描（成品版）

这是基于你的中期报告与项目规格文档实现的可运行成品。

## 功能总览

- APK 上传扫描（Web 页面）
- 高频风险静态检测
- 运行时日志分析（手动粘贴）
- ADB 自动采集并分析（按包名过滤）
- 风险评分与风险等级（High/Medium/Low）
- 路由器联动策略生成
- 路由器策略仿真下发（固定 `mock + dry_run=true`）
- Markdown 报告预览
- PDF / DOCX 报告导出与下载
- 答辩截图页（`/defense`）

## 检测规则（当前版本）

- 敏感权限：`SEND_SMS`、`READ_CONTACTS`、`RECORD_AUDIO`
- 高风险 SDK 特征：`com.facebook.ads`、`com.adjust.sdk`
- 明文通信：`http://`
- 弱本地存储模式：`MODE_WORLD_READABLE`
- 运行时行为：高频唤醒、可疑追踪域名解析、运行时 HTTP 请求

## 快速启动

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

浏览器打开：`http://127.0.0.1:8000`

## ADB 使用前提

- 本机安装 Android Platform Tools，并保证 `adb` 在 PATH 中
- 设备开启 USB 调试并已授权
- 可先执行：`adb devices`

## 路由下发说明（模拟模式）

- 当前版本面向校园网/热点环境，后端强制“模拟模式”：
  - `mode=mock`
  - `dry_run=true`
- 即使前端提交 `mqtt/openwrt` 也会被后端降级为模拟，不会修改真实网关配置。

## API（核心）

- `POST /api/scan`
  - `multipart/form-data` 上传 `file=.apk`

- `POST /api/runtime/analyze`
  - JSON: `{"log_text":"..."}`

- `POST /api/runtime/collect-analyze`
  - JSON: `{"package_name":"com.demo","lines":200,"adb_path":"adb"}`

- `POST /api/router/policy`
  - JSON: `{"static_report": {...}, "runtime_report": {...}}`

- `POST /api/router/apply`
  - JSON: `{"policy": {...}, "mode":"任意值", "dry_run": 任意值, "config": {...}}`
  - 返回时固定为模拟执行（`mode=mock`, `dry_run=true`）

- `POST /api/report/markdown`
  - JSON: `{"static_report": {...}, "runtime_report": {...}, "router_policy": {...}}`

- `POST /api/report/export`
  - JSON: `{"format":"pdf|docx", "static_report": {...}, "runtime_report": {...}, "router_policy": {...}}`
  - 返回下载地址：`/exports/<file>`

## 测试

```bash
pytest -q
```

## 项目结构

```text
app/
  main.py                      # FastAPI 入口
  scanner/
    extractor.py               # APK 文本提取
    rules.py                   # 风险规则库
    engine.py                  # 静态扫描与评分引擎
  runtime/
    analyzer.py                # 运行时日志分析
  router/
    policy.py                  # 路由策略生成
  integrations/
    adb_collector.py           # ADB 自动采集
    router_apply.py            # 策略下发（mock/mqtt/openwrt）
  report/
    markdown.py                # Markdown 报告渲染
    exporter.py                # PDF/DOCX 导出
  static/
    index.html                 # 主控制台
    defense.html               # 答辩截图页
    app.js                     # 前端逻辑
    styles.css                 # 页面样式
tests/
  test_engine.py
  test_runtime_analyzer.py
  test_router_policy.py
  test_markdown_report.py
  test_router_apply.py
  test_adb_collector.py
  test_report_exporter.py
  test_api.py
  test_api_phase2.py
  test_api_phase3.py
docs/plans/
  2026-03-02-shield-mvp.md
  2026-03-02-shield-phase2.md
  2026-03-02-shield-phase3.md
```

## 当前边界

- 当前只做“联动策略仿真”，不进行真实路由器配置变更
- 若后续需要真实下发，可在自有路由环境恢复 `mqtt/openwrt` 模式
- 导出 PDF/DOCX 为轻量自生成格式，适配课程演示与提交
