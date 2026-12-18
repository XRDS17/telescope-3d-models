# WFST — Mozi Wide Field Survey Telescope

[简体中文](README.zh-CN.md) · [Optical path](WFST-optics.svg)

The model shows the 2.5 m prime-focus telescope at zenith.

| Assembly | Source and implementation |
| --- | --- |
| Mount and tube | The [WFST project structure diagram](https://wfst.ustc.edu.cn/about/telescope/) shows the alt-azimuth mount, square hub, upper and lower Serrurier trusses, four spider vanes and prime-focus ring. Mount dimensions and details are scaled to the diagram. |
| Primary mirror and corrector | The project page specifies a 2.5 m, 120 mm thick Zerodur meniscus and a 970 mm L1. The model includes five corrector elements, the two ADC elements and the integrated camera barrel. Aside from M1 thickness and the quoted diameters, individual lens profiles and separations are schematic. |
| Filters and dewar | The project design shows u/g/r/i/z/w filters approximately 400 mm in diameter, a rolling shutter, dewar and rotator. The six filters are displayed in a compact cassette. Colors and positions indicate components for identification. |
| Focal plane | The science mosaic is 3 × 3 with 9216² pixels per CCD and 10 μm pixel pitch, giving a 92.16 mm active side. Figure 4 on the project structure page shows eight auxiliary wavefront CCDs and four guide chips. The model follows that arrangement, using a uniform 98 mm nominal pitch for the science mosaic. [Astrometric calibration](https://just.ustc.edu.cn/cn/article/cstr/32290.14.JUSTC-2024-0124) quotes measured non-uniform gaps of 1.922–7.765 mm. |
| Science | [WFST galaxy and cosmology program](https://wfst.ustc.edu.cn/science/galaxy-and-cosmology/). |

Expand **4 → 4.2** in Blender or a GLB scene tree to select individual science chips. The detail image shows the mosaic from the incoming-light side.

### Camera mechanisms and enclosure

The filter exchange rails and clamps, separate camera rotator, and rolling-shutter drums and open curtain edges follow the functions in the [public camera description](https://wfst.ustc.edu.cn/about/telescope/). One filter sits in the optical path and five park around the camera in schematic locations. The cutaway dome shape follows public [WFST site views](https://wfst.ustc.edu.cn/news-and-meetings/news/20230917/). The wall and roof sections are estimated. Toggle **5 Dome enclosure** in the Outliner.
