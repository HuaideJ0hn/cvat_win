# CVAT Win

**当前版本 [v1.1.0](CHANGELOG.md)**

为单机图像标注维护的 Windows 原生增强版。通过浏览器操作 CVAT，无需 Docker、WSL 或虚拟机。本仓库保存可重建的修改组件、补丁和文档。完整应用由指定上游发行包在本地生成。

## 项目来源与致谢

- [CVAT](https://github.com/cvat-ai/cvat) 提供标注工作区、前后端、数据模型和导入导出框架。
- [Arbazoo 的 CVAT for Windows](https://github.com/Arbazoo/cvat-windows) 提供 Windows 原生移植、启动器和便携式运行环境。

感谢两项开源工作的作者与贡献者。本仓库独立维护，未经上游官方发布或背书。版本、版权及依赖说明见 [第三方声明](THIRD_PARTY_NOTICES.md) 和 [MIT 许可](LICENSE)。

## 主要功能

- 从单独的图片目录创建任务，允许原图和应用分盘存储。
- 画笔编辑默认保留不同 Mask 对象的重叠像素，同一标签的对象也能独立保存。
- `Independent Mask PNG 1.0` 为每个 Mask 分别输出原尺寸的二值 PNG 和对照清单。
- 点击悬浮说明中加粗带下划线的路径，在本机资源管理器中打开目录。未配置的入口显示为灰色。
- 双击启动、查看状态和请求正常关闭。进入标注作业时自动移除悬浮说明。

已有 PNG 需要先匹配原图并转换为独立对象。当前版本没有自动匹配或直接导入任意 PNG 文件夹的功能。

## 从上游包重建

目标平台为 Windows 11 x64。上游首次启动需要联网下载部分依赖。构建阶段可使用 Python 3.12 或上游包自带的 Python，无需安装额外 Python 包。

1. 从 [Arbazoo v0.1.0](https://github.com/Arbazoo/cvat-windows/releases/tag/v0.1.0) 下载 `CVAT-Windows-x64.zip`，放在源码目录的上一级。保留原始 ZIP。
2. 在仓库外准备一个仅含可供 CVAT 读取的原图目录。以下示例使用同级目录 `Images`，构建目标 `CVAT-Windows-local` 必须尚不存在。可替换为其他磁盘的绝对路径。
3. 在源码根目录打开 PowerShell。第一行只校验并在内存中生成补丁。第二行生成一套全新应用，约需 1 GB 解压空间，首次运行和后续缓存还需额外空间。

```powershell
python -I -B -X utf8 scripts/build.py ../CVAT-Windows-x64.zip
python -I -B -X utf8 scripts/build.py ../CVAT-Windows-x64.zip --output ../CVAT-Windows-local --images ../Images
```

4. 打开生成的应用目录，双击 `启动CVAT.cmd`。首次启动请耐心等待。登录方式见生成目录根部的上游 README。使用前请阅读[操作指南](docs/usage.md)。

构建脚本不会自动启动服务或迁移旧数据库。已有安装请单独备份并保留原目录，切勿同时启动两个实例。中断后请换一个全新的输出目录再试。

## 维护和隐私

本仓库不收集图片、标注、账号、数据库或本机路径。生成目录的 `local/share.txt` 存放实际原图路径，只保留在本机。导出清单也可能含文件名和任务信息，请勿公开。

- [维护、隐私检查和测试](docs/maintenance.md)
- [更新记录](CHANGELOG.md)
