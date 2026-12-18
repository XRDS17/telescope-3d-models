# MUST — 6.5 m Multiplexed Survey Telescope

[简体中文](README.zh-CN.md) · [Optical path](MUST-optics.svg)

This model follows the 2026 project review. The GLB and Blender tree use numbered systems, selectable components and, for the corrector, individually selectable lenses.

| Assembly | Evidence and implementation |
| --- | --- |
| Mount and structure | [2026 project review, Fig. 3a](https://arxiv.org/html/2605.10102v1#S3) shows the azimuth table, twin elevation piers and drives, service decks, primary cell and upper ring. Their proportions and connection details are reconstructed from the published figure. |
| M1 and M2 | The review quotes 6.50 m and 2.40 m and specifies a Ritchey–Chrétien layout. The model uses those diameters. Profiles and separation reproduce the diagram at display scale. The earlier [2023 optical study](https://link.springer.com/article/10.1186/s43074-023-00094-4) refers to a different optical design iteration. |
| Corrector | Fig. 4 of the review gives a five-lens corrector approximately 2.3 m long. L1 is 1.60 m in diameter and L3/L4 provide atmospheric dispersion correction. Colors, individual prescriptions and barrel fittings are illustrative. |
| Fibers and focal surface | The focal surface uses the 1,189.306 mm diameter and published aspheric coefficients in §3.3. The field of positioners is a dense nominal lattice for display. The project aims for more than 20,000 fibers. Effective focal length is 24.088 m. |
| Science | [MUST project science objectives](https://must.astro.tsinghua.edu.cn/en/sicentific-objectives) covers large-scale structure and Stage-V dark energy science. |

The preview shows the telescope at zenith. The detail render isolates the corrector and Cassegrain focal plane. In Blender use the Outliner to toggle **3.3.1 Corrector barrel and flexures**.

### Fiber distribution and enclosure

The updated scene includes representative fiber trunks from the Cassegrain focal plane, an environmental room, and forty spectrograph positions drawn from the current planned count. One unit is open to identify the principal three-channel elements. The framed, partly open enclosure follows the concept in [the 2026 review, Fig. 1](https://arxiv.org/html/2605.10102v1#S3) and the [MUST dome design study](https://doi.org/10.1093/mnras/stae871). Room scale and local mechanical dimensions are estimates. Toggle **6 Dome enclosure** in the Outliner.
