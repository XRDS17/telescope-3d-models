# 天关卫星 Einstein Probe

这份说明保留早期构型依据。当前模型的新增部件与编号见 [新版说明](README.zh-CN.md) 和 [英文来源](SOURCES.md)。

公开资料约束的米制三维重建。太阳翼展开，FXT 盖打开。+Z 指向 FXT 开口，太阳翼沿 X 轴。Blender 的集合和 GLB 的节点树均按部件组织。WXT 的 `layout 01–12` 是模型位置编号，与仪器飞行件编号的对应关系未确认。

| 部件 | 公开依据与建模精度 |
|---|---|
| 整星及星体 | 以[任务综述图 18](https://arxiv.org/html/2209.09763#Ch0.F18)和[ESA 总装照片](https://www.esa.int/ESA_Multimedia/Images/2023/12/Assembling_Einstein_Probe)为主，白色盒状服务舱上承金色载荷平台和后方遮光板。对照[ESA 事实表](https://www.esa.int/articles/about-us/directorates/science/einstein-probe-factsheet)的约 3 × 3.4 m、[项目平台页](https://ep.bao.ac.cn/leia/cms/article/view?id=29)的 3000 × 3605 mm 两个口径。采用约 3.4 m 的外部高度包络。轴向定义、构型差异、不规则截面尺寸及展开翼展未见于上述尺寸说明。 |
| WXT 布局 | [任务综述 §3、图 6 和图 18](https://arxiv.org/html/2209.09763#Ch0.F18)及[中科院平台资料](https://ep.bao.ac.cn/leia/cms/article/view?id=29)给出 12 个模块包围中心 FXT，构成约 3600 平方度的合成视场。实体阵列按整星图构型重建，上下各 4、两侧各 2。安装角与坐标是参考视图估算，未作为视场预测输入。 |
| WXT 单机 | [任务综述图 7–8](https://arxiv.org/html/2209.09763#Ch0.F7)与[地面定标论文图 1](https://arxiv.org/html/2505.18939v1#S2)给出辐射板、挡光板、光学框架、电子偏转器、主结构、热管、CMOS 和前置电子。每台建 6 × 6 片微孔光学片，片材 42.5 × 42.5 × 2.5 mm，12 台总计 432 片。焦距 375 mm。每台含 4 片 60 mm 方形 CMOS，总计 48 片。40 μm 微孔用表面观感表述，单孔未建。焦面支架、电子偏转器精确结构、微孔指向和精确球面装配未复刻。 |
| FXT 上段 | [任务综述图 12–13](https://arxiv.org/html/2209.09763#Ch0.F12)、[MPE 仪器页](https://www.mpe.mpg.de/7867826/EinsteinProbe)及[NASA HEASARC 仪器表](https://heasarc.gsfc.nasa.gov/docs/heasarc/missions/einstein_probe.html)给出两台 Wolter-I 跟随观测望远镜、每台 54 层金镀镍镜壳和 1600 mm 焦距。模型外层入口直径 360 mm、最内圈约 76 mm。包含遮光筒、开盖和铰链、光学安装法兰、镜壳组。镜壳用双段近似轮廓，逐层表面方程、壁厚和支撑尺寸未校准。 |
| FXT 下段 | [任务综述图 12](https://arxiv.org/html/2209.09763#Ch0.F12)、[中科院高能所 FXT 介绍](https://ep.bao.ac.cn/leia/cms/article/view?id=25)与[FXT 光学测试](https://www.sciencedirect.com/science/article/pii/S0094576524002662)用来辨认防污染筒、支架、滤轮、制冷和前端电子。建模的 pnCCD 有效区为 28.8 × 28.8 mm，安装箱与冷却件为示意。 |
| 翼板、热控和外设 | [项目组整星图](https://arxiv.org/html/2209.09763#Ch0.F18)、[ESA 整星效果图](https://www.esa.int/ESA_Multimedia/Images/2023/12/Einstein_Probe_artist_impression)与用户提供的开放构型示意图互相参照。每侧三片翼板，单片近似 1.25 × 1.53 m、展开总翼展约 10.8 m，是图像比例估算值。电池纹理、焊带、铰链尺寸、金箔褶皱以及星敏感器/外设壳体为视觉重建。未可靠辨认的小杆件、凸块或底部接口保留通用名称。 |
| 定标资料 | [WXT 在轨定标](https://arxiv.org/html/2606.28101v1)、[WXT CALDB 设计](https://arxiv.org/abs/2607.17312)与[FXT CALDB](https://epfxt.ihep.ac.cn/ftl/caldb/index)说明实际科学分析所需的对准和响应数据。这些定标参数未用于求解本模型的结构坐标。 |

## 查看与拆解

Blender 右上角大纲视图可展开 `Einstein Probe | TianGuan`。展开 `03 WXT` 选中任一模块，关闭该模块下 `01 External housing and radiator` 集合的眼睛，可查看微孔片与 CMOS。展开 `04 FXT`，分别隐藏上部遮光筒或下段，即可查看编号镜壳。GLB 保留同样的组、单机及部件父子关系，查看器能否逐件显隐取决于其功能。GLB 的金箔大尺度褶皱为几何，Blender 另外有小尺度凹凸材质。

适用于科研汇报、结构辨认和按公开尺寸对照。光学面形、安装姿态和展开翼展的限制见上表，不用于光线追迹、机械接口或制造。
