# 望远镜三维模型 · Telescope 3D Models

[English](README.md)

依据公开任务资料、论文与构型图制作的 Blender 模型，用于科研汇报、教学和结构展示。每个项目提供可编辑的 `.blend`、带材质的 `.glb`、预览图、生成脚本和逐部件资料说明。

| 任务 | 模型 | 资料 |
| --- | --- | --- |
| [CSST 巡天空间望远镜](CSST/) | [Blender](CSST/CSST.blend) · [GLB](CSST/CSST.glb) | [中文简介](CSST/README.zh-CN.md) · [光路](CSST/CSST-optics.svg) |
| [EP 天关卫星 · Einstein Probe](EP/) | [Blender](EP/EP.blend) · [GLB](EP/EP.glb) | [中文简介](EP/README.zh-CN.md) · [载荷特写](EP/EP-payload.png) · [光路](EP/EP-optics.svg) |
| [MUST 清华 6.5 米光谱巡天望远镜](MUST/) | [Blender](MUST/MUST.blend) · [GLB](MUST/MUST.glb) | [中文简介](MUST/README.zh-CN.md) · [英文来源](MUST/SOURCES.md) · [特写](MUST/MUST-detail.png) · [光路](MUST/MUST-optics.svg) |
| [JUST 交通大学 4.4 米光谱望远镜](JUST/) | [Blender](JUST/JUST.blend) · [GLB](JUST/JUST.glb) | [中文简介](JUST/README.zh-CN.md) · [英文来源](JUST/SOURCES.md) · [特写](JUST/JUST-detail.png) · [光路](JUST/JUST-optics.svg) |
| [DESI Mayall 4 米望远镜与 DESI](DESI/) | [Blender](DESI/DESI.blend) · [GLB](DESI/DESI.glb) | [中文简介](DESI/README.zh-CN.md) · [英文来源](DESI/SOURCES.md) · [特写](DESI/DESI-detail.png) · [光路](DESI/DESI-optics.svg) |
| [WFST 墨子巡天望远镜](WFST/) | [Blender](WFST/WFST.blend) · [GLB](WFST/WFST.glb) | [中文简介](WFST/README.zh-CN.md) · [英文来源](WFST/SOURCES.md) · [特写](WFST/WFST-detail.png) · [光路](WFST/WFST-optics.svg) |

| CSST · 独立飞行构型 | EP · 在轨观测构型 |
| --- | --- |
| [![CSST 整星预览](CSST/CSST-preview.png)](CSST/CSST-preview.png) | [![EP 整星预览](EP/EP-preview.png)](EP/EP-preview.png) |

## 打开与复现

- 直接在 Blender 打开 `.blend`。在右上角大纲视图中展开集合，可选取部件，或用眼睛图标切换显示。
- 对于 `.glb`，在 Blender 选择 **文件 → 导入 → glTF 2.0**。GLB 可单独使用，六个模型均保留部件层级。四台地面望远镜的圆顶与其他集合一样可以显隐。EP 和 JUST 带简短的动作示意。Blender 的 **Optical guide** 集合可显示示意光路。
- 使用 Blender 5.3.1 从仓库根目录运行下列命令。脚本在各自子目录写出模型与预览图。

```sh
blender -b --python-exit-code 1 --python CSST/build_csst.py -- --render
blender -b --python-exit-code 1 --python EP/build_ep.py -- --render
```

各子项目的资料页标明公开尺寸、参考图和重建采用的近似值。

各台望远镜的生成脚本放在对应目录，共用工具集中在 [`scripts/`](scripts/)。

## 相关网站

- [Blender 下载](https://www.blender.org/download/) · [Blender glTF 导入与导出文档](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html)
- [NASA 3D Resources](https://science.nasa.gov/3d-resources/) · [NASA 的 JWST GLB 模型](https://science.nasa.gov/3d-resources/james-webb-space-telescope-a/)
- [CSST 科学联合中心](https://groups.bao.ac.cn/csst_jc_english/) · [CSST 项目综述](https://arxiv.org/abs/2507.04618)
- [EP 任务与数据中心](https://ep.nssdc.ac.cn/) · [ESA 的 EP 任务资料](https://www.esa.int/Science_Exploration/Space_Science/Einstein_Probe) · [EP 任务综述](https://arxiv.org/abs/2209.09763)

NASA 的 JWST 模型可从原站下载。本项目收录上述公开资料重建模型。
