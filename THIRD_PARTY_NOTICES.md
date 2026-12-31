# 上游来源与第三方声明

| 项目 | 固定基准 | 使用范围 |
| --- | --- | --- |
| [CVAT](https://github.com/cvat-ai/cvat/tree/0b052396b47852c776ef13bb70a18c73c7e61def) | `0b052396b47852c776ef13bb70a18c73c7e61def` | 网页、后端及导出接口 |
| [Arbazoo/cvat-windows](https://github.com/Arbazoo/cvat-windows/tree/v0.1.0) | [v0.1.0](https://github.com/Arbazoo/cvat-windows/releases/tag/v0.1.0) | Windows 移植、启动流程及发行包 |

本仓库包含上游代码片段和针对上述版本的本地修改。保留 [CVAT 原许可](https://github.com/cvat-ai/cvat/blob/0b052396b47852c776ef13bb70a18c73c7e61def/LICENSE) 和 [Windows 版许可](https://github.com/Arbazoo/cvat-windows/blob/v0.1.0/LICENSE) 中的 Intel Corporation、CVAT.ai Corporation 版权及 MIT 许可全文，见 [LICENSE](LICENSE)。

上游 `CVAT-Windows-x64.zip` 的 SHA-256 为

```text
52ea9565595f3106d5a48dfae332b7048f5afae4a6a54e41620a6eb635165715
```

本仓库没有打包分发完整网页、数据库、Python 或其他二进制依赖。通过构建脚本生成应用时，保留上游根目录的声明和软件包内各自的许可证。新增文档放在生成目录的 `local` 下。详见 [上游第三方声明](https://github.com/Arbazoo/cvat-windows/blob/v0.1.0/THIRD_PARTY_NOTICES.md)，其中列出 PostgreSQL、Redis、OPA、Datumaro、Python 及首次启动下载的组件。重新分发完整应用前还需核查各组件的许可及随附文件。
