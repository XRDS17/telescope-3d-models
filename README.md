# ATLAS · Astronomical Telescope Library of Assemblies and Scenes

[简体中文](README.zh-CN.md)

Six editable telescope models based on mission papers, optical prescriptions and engineering drawings. Browse each project for a Blender scene, hierarchical GLB, renders, an optical diagram and component sources.

| Telescope | Model | Views and sources |
| --- | --- | --- |
| [CSST](CSST/) | [Blender](CSST/CSST.blend) · [GLB](CSST/CSST.glb) | [Overview](CSST/CSST-preview.png) · [Camera](CSST/CSST-detail.png) · [Optical path](CSST/CSST-optics.svg) · [Sources](CSST/SOURCES.md) |
| [Einstein Probe](EP/) | [Blender](EP/EP.blend) · [GLB](EP/EP.glb) | [Overview](EP/EP-preview.png) · [Payload](EP/EP-payload.png) · [Filter wheel](EP/EP-detail.png) · [Optical path](EP/EP-optics.svg) · [Sources](EP/SOURCES.md) |
| [MUST](MUST/) | [Blender](MUST/MUST.blend) · [GLB](MUST/MUST.glb) | [Overview](MUST/MUST-preview.png) · [Corrector](MUST/MUST-detail.png) · [Optical path](MUST/MUST-optics.svg) · [Sources](MUST/SOURCES.md) |
| [JUST](JUST/) | [Blender](JUST/JUST.blend) · [GLB](JUST/JUST.glb) | [Overview](JUST/JUST-preview.png) · [Segmented primary](JUST/JUST-detail.png) · [Optical path](JUST/JUST-optics.svg) · [Sources](JUST/SOURCES.md) |
| [Mayall and DESI](DESI/) | [Blender](DESI/DESI.blend) · [GLB](DESI/DESI.glb) | [Overview](DESI/DESI-preview.png) · [Fiber focal plane](DESI/DESI-detail.png) · [Optical path](DESI/DESI-optics.svg) · [Sources](DESI/SOURCES.md) |
| [WFST](WFST/) | [Blender](WFST/WFST.blend) · [GLB](WFST/WFST.glb) | [Overview](WFST/WFST-preview.png) · [CCD mosaic](WFST/WFST-detail.png) · [Optical path](WFST/WFST-optics.svg) · [Sources](WFST/SOURCES.md) |

## Open and reproduce

Open the `.blend` file in Blender, or import the `.glb` through **File → Import → glTF 2.0**. All models use numbered systems and selectable components. The cutaway dome is a standard collection in each of the four ground-based models. Detailed assemblies, such as the focal-plane petals, use a third numbered level.

Run a project's build script with Blender 5.3.1 from the repository root. Each telescope directory contains its own build script. Shared geometry and drawing utilities live in [`scripts/`](scripts/). The build writes the model and views to the telescope directory.

```sh
blender -b --python-exit-code 1 --python MUST/build_must.py -- --render
```

The EP filter-wheel and JUST mirror animations are short demonstration loops.

The Blender-only **Optical guide** collection can be shown for a schematic path within the model. Each source note identifies measured dimensions, published design choices and reconstructed details.

## Resources

- [Blender](https://www.blender.org/download/) · [Blender glTF documentation](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html)
- [NASA 3D Resources](https://science.nasa.gov/3d-resources/) · [NASA JWST GLB](https://science.nasa.gov/3d-resources/james-webb-space-telescope-a/)
- [CSST](https://groups.bao.ac.cn/csst_jc_english/) · [Einstein Probe](https://ep.nssdc.ac.cn/) · [MUST](https://must.astro.tsinghua.edu.cn/) · [JUST](https://just.sjtu.edu.cn/EN/) · [DESI](https://www.desi.lbl.gov/) · [WFST](https://wfst.ustc.edu.cn/)
