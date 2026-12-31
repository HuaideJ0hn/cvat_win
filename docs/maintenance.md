# 维护与公开前检查

## 版本记录

每次实质更新时，同步更新 README 的当前版本，并在 CHANGELOG.md 顶部用一句话写清该版本的变化。修复问题递增修订号，新增兼容功能递增次版本号，不兼容变更递增主版本号。仅调整文档或排版无需升版。

## 版本边界

运行目录、原图目录、导出目录和源码仓库分开存放。修改功能时只取所需代码，先将本机配置和例子通用化。禁止把安装目录、工作日志、下载包和备份复制进源码目录。真实图片、标注、数据库、凭据和任何包含用户信息的截图都留在本机。

| 位置 | 作用 |
| --- | --- |
| `components/windows` | Windows 入口与生命周期控制 |
| `components/export` | 每对象独立 PNG 导出器 |
| `components/web` | 使用说明控件源码，放置位置仅存于浏览器本地 |
| `patches/windows.py` | 将正常停机、图片目录、导出注册、重叠保护和控件入口应用到指定版本 |
| `scripts/build.py` | 核验发行包、生成文件、创建新目录 |
| `scripts/review.py` | 独立检查工作树、Git 暂存区或待推送历史 |

前端补丁依赖该版本压缩脚本的内容。升级时从干净的上游版本核对修改点，验证实际行为，再更新发行包与前端目标文件摘要。不要去掉版本检查。保留上游许可证、署名及更新记录。

## 本机保护

首次克隆后在仓库根目录启用以下本地设置。Git 不会随克隆自动启用钩子。Windows 需能从 Git 环境运行 Python 3.12 或更高版本。

```powershell
git config --local core.hooksPath .githooks
git config --local push.default nothing
python -I -B -X utf8 scripts/review.py
```

1. 默认检查仅列出白名单、文本大小和摘要，不联网。目录中出现额外文件、链接、二进制、疑似密钥、机器路径或数据载荷时停止处理。
2. 新增组件需要同时审查 `.gitignore` 和 `scripts/review.py` 的精确路径列表。只暂存逐一确认的路径。首次加入两个钩子时，使用 Git 的 `--chmod=+x` 记录可执行位。
3. 查看 `git diff --cached`，执行 `python -I -B -X utf8 scripts/review.py index` 核查实际暂存内容。提交前钩子会重复检查。不要把本机账号、路径、任务信息写进提交说明。
4. 推送前钩子只允许指定的 HTTPS 远程和 main 快进更新。检查每个新增提交的文件树、提交信息、作者和提交者。身份使用仓库所有者的公开 GitHub 用户名和 GitHub 提供的 noreply 邮箱。若已误提交私有数据，应先在本机清理整个待同步历史。
5. 只有人工复核完整差异并明确批准后，才可为本次命令提供 `CVAT_APPROVED_COMMIT`，其值须与批准的完整提交号一致。不要持久保存此变量。拒绝强制覆盖、标签和多分支推送。正式发布标签另行审查。
6. 这些保护仅在启用钩子的本机克隆生效。禁止绕过检查。文本规则可能误报或漏报，每次仍需逐份审阅。没有后台同步或自动发布。

## 离线自检

```powershell
python -I -B -X utf8 tests/test_review.py
python -I -B -X utf8 tests/test_export.py
python -I -B -X utf8 tests/test_folders.py
```

第二项需要 NumPy 和 Pillow，可将 `python` 换成上游 Windows 运行环境自带的解释器。测试使用临时生成的同标签重叠方块和单像素宽线条，无需真实图片或服务。隐私测试用占位内容和模拟的 Git 历史。可另用 `node --check components/web/notes.js` 检查语法。

发布前在隔离的新安装上验证启动、共享读取、画笔编辑、导出、作业页控件隐藏和正常停机。静态构建及单元测试不能覆盖整套浏览器流程。

文件夹测试需要上游运行环境的 Django。仓库只保存空白配置模板。请勿同步实际的 folders.json 或 share.txt。
