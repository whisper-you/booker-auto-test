# restful-booker 接口自动化测试 · 练习项目
被测系统：restful-booker（公开练习 API），覆盖 token 认证和预约（booking）的完整 CRUD 生命周期。

本地三步：`python -m venv .venv`；`.venv\Scripts\activate`（macOS/Linux: `source .venv/bin/activate`）；`pip install -r requirements.txt`；`pytest -v`（全量 13 条，无需浏览器）。

成果记录表（只填真实数字，简历就抄这里）：
| 日期 | 用例 | 通过 | 耗时 |
| 2026-12-08 | 全量 13 条（认证 3 + 预约 CRUD 6 + 错误路径 4） | 12 passed + 1 xfailed | 24.51s |

当前用例：13 条。认证 3 条——正确凭据换 token，错误凭据返回 `Bad credentials`（参数化 2 条）；预约 CRUD 6 条——列表、创建后查询一致、整体更新、局部更新、删除后再查 404、按 firstname 过滤；错误路径 4 条——无 token 更新/删除被 403 拦截、不存在的预约返回 404、空请求体创建返回 400（xfail）。

架构：
- `client/booker_client.py`：接口客户端，URL 拼接、超时、token 请求头集中在这里；每个方法带 `@allure.step`，测试文件只写业务语义。
- `conftest.py`：session 级 `client` 和 `token`（整个会话登录一次）；`booking_factory` 创建预约并登记，用例结束统一删除，不往线上留垃圾数据；启动时自动写 `environment.properties`。
- `tests/`：三组用例，按认证 / 预约 CRUD / 错误路径划分。

测试设计（测什么、不测什么、优先级与用例设计方法、已知限制）见 [TEST_DESIGN.md](TEST_DESIGN.md)。

1 条 xfailed 是**故意记录站点缺陷**，不是脚本失败：空请求体创建时接口返回 500，正确行为应是 400。用 `xfail(strict=True)` 标记：站点修好后会变成 XPASS 并让 CI 变红，提醒改成正向断言。

测试数据：预约的姓氏带随机后缀（`Auto` + 8 位十六进制），一方面避免和线上历史数据撞车，另一方面让 `?firstname=` 过滤的断言可以精确到唯一一条。

Allure 报告：`pytest --alluredir=allure-results --clean-alluredir -v` 后 `allure serve allure-results`。一定要带 `--clean-alluredir`，否则新结果会追加到旧结果上，报告里出现重复用例。当前全量应显示 13 test cases（12 passed + 1 skipped，对应 pytest 的 1 条 xfailed）。

报告里包含：业务步骤（客户端方法逐层展开）、按 epic/feature 分组（认证、预约 CRUD、错误路径）并标注 severity、环境信息（OS、Python、pytest、requests 版本、API 地址）。

CI（.github/workflows/test.yml）：push、PR、每天 2:15 触发，安装依赖后跑全量，上传 allure-results。
