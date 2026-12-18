# Mayall 4 m and the Dark Energy Spectroscopic Instrument

[简体中文](README.zh-CN.md) · [Optical path](DESI-optics.svg)

The model shows the current prime-focus instrument configuration at zenith. The spectrograph rack is placed beside the telescope for display.

| Assembly | Source and implementation |
| --- | --- |
| Mayall mount and mirror | [KPNO mirror parameters](https://www-kpno.kpno.noirlab.edu/kpno-misc/mayall_params.html) give the 4,011.6 mm blank, 1,324 mm central hole and 21.318 m vertex radius. The horseshoe, truss, declination structure and replacement top ring follow the [instrument overview, Fig. 1 and §IV](https://arxiv.org/html/2205.10939), with section sizes reconstructed from the figures. |
| Corrector and hexapod | [Corrector paper, Tables 4–5](https://arxiv.org/html/2306.06310) provides six element diameters, vertex spacings, center thicknesses, spherical radii and C2/C3 even aspheric terms. They are applied in the model. ADC wedges are represented at zero rotation by nominal rotationally symmetric elements. The barrel, vanes and cells are visual reconstructions. |
| Focal plane | Each of ten individually selectable petals contains 500 science and two sky-monitor positioners. The included [CSV extract](focalplane_2024-06-24.csv) contains the petal, device class and published OFFSET_X/Y coordinates from the [2024-06-24 DESI hardware table](https://desi.lbl.gov/svn/code/desimodel/trunk/data/focalplane/desi-focalplane_2024-06-24T17%3A00%3A59%2B00%3A00.ecsv). Heights follow the corrector paper's focal-surface formula. Positioner bodies, the petal boundary and the ten guide/focus/alignment sensor housings are display geometry. |
| Cable run and spectrographs | The [instrument overview, §§VI–VII](https://arxiv.org/html/2205.10939) describes the ten fiber runs and ten three-arm spectrographs in two rows. Cable routing and the rack's location in the scene are schematic. |
| Project | [DESI instrument site](https://www.desi.lbl.gov/instrument/) and [instrument installation paper](https://arxiv.org/abs/2101.11794). |

Select a petal at **4 → 4.1 → 4.1.x**. The detail shows the focal plate viewed from the incoming-light side. The model illustrates hardware and optical geometry; survey masks and pointing information live in the DESI data products.

### Calibration, spectrograph section and enclosure

Four six-drawer source boxes on the top ring and the 5.173 m usable flat-field screen follow [the instrumentation paper, §VII.6](https://arxiv.org/html/2205.10939). Nine spectrographs remain enclosed and one illustrates the common slit, collimator, dichroics and three detector arms. The cutaway Mayall dome uses the published 54 ft outside radius, approximately 16.46 m, from the [KPNO building notes](https://www-kpno.kpno.noirlab.edu/kpno-misc/Mayall_files/Mayall_information.pdf). The shell heights, exposed section and screen placement are reconstructed. Toggle **7 Dome enclosure** in the Outliner.
