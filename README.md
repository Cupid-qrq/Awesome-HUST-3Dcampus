# Cupid-华中科技大学三维校园

基于 Blender 和 Three.js 构建的华中科技大学洪山主校区三维模型。场景覆盖东、西两区，采用统一的米制坐标，包含 637 个建筑对象、29,372 株乔木、36 个预设机位和 8 条漫游路线。

[下载离线浏览器](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/download/v1.0.0/HUST-3D.html) · [模型与影片](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/tag/v1.0.0) · [构建指南](docs/重建指南.md) · [坐标与数据](docs/坐标与数据说明.md)

![南一楼与喻家山](viewer/plates/axis.jpg)

## 使用

下载 `HUST-3D.html`，用支持 WebGL 2 的桌面浏览器打开。场景资源已嵌入文件，可离线运行。

| 功能 | 操作 |
| --- | --- |
| 场景浏览 | 拖动旋转，右键平移，滚轮缩放，方向键切换机位 |
| 建筑检索 | 按 `/` 输入名称、拼音或编号，进入单体视图查看立面和屋顶，导出 GLB |
| 路线漫游 | 选择步行路线，空格暂停，`R` 回正视角，`WASD` 自由移动 |
| 空间量测 | 选取两点，查看距离、高差和沿线剖面，导出 CSV |
| 日影分析 | 在光照面板选择日期和北京时间，查看太阳方位、影长和建筑投影 |

![三维校园浏览器](docs/campus.png)

## 下载

| 文件 | 内容 |
| --- | --- |
| [HUST-3D.html](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/download/v1.0.0/HUST-3D.html) | 单文件三维浏览器 |
| [HUST.blend](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/download/v1.0.0/HUST.blend) | Blender 4.5 LTS 可编辑工程，内嵌贴图 |
| [HUST-Standard.glb](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/download/v1.0.0/HUST-Standard.glb) | 通用交换模型，简化植被，保留地形、建筑和公共空间 |
| [HUST.mp4](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/download/v1.0.0/HUST.mp4) | 1080p 漫游影片，97 秒 |
| [HUST-Atlas.pdf](https://github.com/Cupid-qrq/Awesome-HUST-3Dcampus/releases/download/v1.0.0/HUST-Atlas.pdf) | 48 页 A3 建筑与环境图录 |

## 源码与数据

- [建模管线](pipeline)包含地形处理、建筑生成、植被布置、场景导出与渲染脚本。
- [浏览器源码](viewer/src)包含场景加载、交互、量测和单体导出。按[构建指南](docs/重建指南.md)从便携版提取场景资源。
- [数据来源与许可](sources/README.md)列出建筑、地形、植被及材质数据。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，建筑高度参考 [GlobalBuildingAtlas LoD1](https://github.com/zhu-xlab/GlobalBuildingAtlas#license-notice)（CC BY-NC 4.0）。校名、校徽归华中科技大学。
