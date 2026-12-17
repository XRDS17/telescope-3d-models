# 空间望远镜三维模型 · Space Telescope Models

依据公开任务资料、论文与构型图制作的 Blender 模型，用于科研汇报、教学和结构展示。每个项目提供可编辑的 `.blend`、带材质的 `.glb`、预览图、生成脚本和逐部件资料说明。

| 任务 | 模型 | 资料 |
| --- | --- | --- |
| [CSST 巡天空间望远镜](CSST/) | [Blender](CSST/CSST.blend) · [GLB](CSST/CSST.glb) | [部件与尺寸依据](CSST/SOURCES.md) |
| [EP 天关卫星 · Einstein Probe](EP/) | [Blender](EP/EP.blend) · [GLB](EP/EP.glb) | [部件与尺寸依据](EP/SOURCES.md) · [载荷特写](EP/EP-payload.png) |

| CSST · 独立飞行构型 | EP · 在轨观测构型 |
| --- | --- |
| [![CSST 整星预览](CSST/CSST-preview.png)](CSST/CSST-preview.png) | [![EP 整星预览](EP/EP-preview.png)](EP/EP-preview.png) |

## 打开与复现

- 直接在 Blender 打开 `.blend`。在右上角大纲视图中展开集合，可选取部件，或用眼睛图标切换显示。
- 对于 `.glb`，在 Blender 选择 **文件 → 导入 → glTF 2.0**。GLB 可单独使用。EP 的 GLB 保留系统、单机和部件的父子关系。
- 使用 Blender 5.3.1 从仓库根目录运行下列命令。脚本在各自子目录写出模型与预览图。

```sh
blender -b --python-exit-code 1 --python CSST/build_csst.py -- --render
blender -b --python-exit-code 1 --python EP/build_ep.py -- --render
```

主要构型和可查证的尺寸见各子项目资料。未公开的安装坐标、曲面和部分外部细节采用近似值，模型适用于展示，不用于光线追迹、工程装配或制造。

## 相关网站

- [Blender 下载](https://www.blender.org/download/) · [Blender glTF 导入与导出文档](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html)
- [NASA 3D Resources](https://science.nasa.gov/3d-resources/) · [NASA 的 JWST GLB 模型](https://science.nasa.gov/3d-resources/james-webb-space-telescope-a/)
- [CSST 科学联合中心](https://groups.bao.ac.cn/csst_jc_english/) · [CSST 项目综述](https://arxiv.org/abs/2507.04618)
- [EP 任务与数据中心](https://ep.nssdc.ac.cn/) · [ESA 的 EP 任务资料](https://www.esa.int/Science_Exploration/Space_Science/Einstein_Probe) · [EP 任务综述](https://arxiv.org/abs/2209.09763)

NASA 的 JWST 模型可从原站下载。本仓库仅收录上述两个重建项目。
