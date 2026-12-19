# 数据来源与许可

下表列出完整建模所需的输入文件，路径相对于 `sources/`。建筑照片和图文参考见[资料索引](../viewer/credits.html)。

| 文件 | 对应资料 |
| --- | --- |
| `osm/wuhan-campus.osm` | [OpenStreetMap 地图 API](https://api.openstreetmap.org/api/0.6/map?bbox=114.389,30.499,114.455,30.543)，© OpenStreetMap contributors，[ODbL](https://www.openstreetmap.org/copyright) |
| `dem/gba.parquet` | 从 [GlobalBuildingAtlas LoD1](https://source.coop/tge-labs/globalbuildingatlas-lod1) 的 e110_n35_e115_n30 分块筛选。Zhu et al.，2025。[CC BY-NC 4.0](https://github.com/zhu-xlab/GlobalBuildingAtlas#license-notice) |
| `dem/Copernicus_N30E114.tif` | [公用 GLO-30 瓦片](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N30_00_E114_00_DEM/Copernicus_DSM_COG_10_N30_00_E114_00_DEM.tif) |
| `dem/N30E114.hgt.gz` | [Terrain Tiles 高程数据](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N30/N30E114.hgt.gz)。SRTM，NASA / USGS |
| `dem/canopy.npz` | [Meta 与 WRI 高分辨率树冠高度图](https://registry.opendata.aws/dataforgood-fb-forests/)，2024，CC BY 4.0，原始影像 © 2016 Maxar。提取自 132120030 瓦片 |
| `dem/S2*.npz` | [Sentinel-2 L2A COG](https://registry.opendata.aws/sentinel-2-l2a-cogs/) 50RKU 区域 B04、B03、B02、B08 四个波段的截取范围。Contains modified Copernicus Sentinel data (2026). |
| `cc0/INDEX.json` | [Poly Haven](https://polyhaven.com/license) 资源页索引。相邻 JSON 为下载规格与原始校验信息 |
| `refs/hustvisual.zip` | 黄宇希发布的 [CTAN 原始包](https://ctan.org/pkg/hustvisual)，LPPL 1.3c。校名校徽相关权益归华中科技大学 |

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA. All rights reserved. [许可说明](https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf)

[提取建筑和冠层](../pipeline/get_remote.py)、[提取卫星波段](../pipeline/get_s2.py)、[准备材质](../pipeline/get_materials.py) 的脚本保存了分块、波段和范围等细节。具备表内数据的完整工作区可以离线重建。重新获取数据时，时间、版本和覆盖范围差异会影响生成结果。
