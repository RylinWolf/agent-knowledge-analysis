# 版本与维护

## 源码范围

根目录 `SKILL.md`、`references/` 与 `agents/openai.yaml` 是安装内容。`scripts/`、`tests/`、`.github/` 和项目说明用于开源维护。真实分析数据始终放在仓库之外。

`scripts/manage.py` 中的 `PACKAGE_FILES` 是分发清单。新增参考文件时，同时建立技能入口中的链接、更新清单，并说明为什么需要把它随技能分发。技能内的相对链接只能指向同样打包的文件，不依赖项目 README、测试或开发文档；维护脚本会检查这个约束。

## 版本约定

使用 `VERSION` 记录 `主版本.次版本.修订版本`。修订版本用于不改变工作流语义的修正；次版本用于兼容的新能力；主版本用于不兼容的交接格式、角色或状态变化。`0.x` 阶段的行为变化在 CHANGELOG 中明确说明，不暗示已有稳定客户端 API。

## 本地检查

```sh
python scripts/manage.py check
python -m unittest discover -s tests -v
python scripts/manage.py build
```

检查覆盖技能 frontmatter、界面元数据、版本号与本地 Markdown 链接；不检查线上链接可用性，也不证明模型会正确执行技能。工具测试验证无效输入被拒绝、分发内容受限及同一环境中的重复构建结果。行为验收项在 [tests/scenarios.md](../tests/scenarios.md)，按实际修改选择相关场景，不要求启动真实分析服务。

官方 `skill-creator` 可用时，还可运行其 `scripts/quick_validate.py` 检查技能入口。此工具不是项目运行依赖。

## 发布步骤

1. 核对最终差异与行为场景，更新 `VERSION` 和 `CHANGELOG.md`，不能把未执行的测试写成通过。
2. 从干净的源码运行上述检查。确认 ZIP 内没有 `.git/`、开发环境、私有收件箱或真实会话数据。
3. 将 ZIP 解压到临时目录，再对包内 `knowledge-analysis/` 运行 `check`，核对脱离源码后的相对链接。
4. 在用户授权后提交、推送并创建相应版本标签与发布记录，附分发包；不要把本地构建成功写成已经上线。

当前仓库不配置自动发布或访问账号的凭证。GitHub Actions 只读取仓库并执行维护检查。初次创建远程仓库时，可将其设为公开仓库；先检查已跟踪文件，再执行推送。
