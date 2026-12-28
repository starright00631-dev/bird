# Reconstructing BNBU from the street

The model uses local metres east, north and up relative to the v89 origin (UTM zone 49N, E 758940, N 2474080). Y is up in the exported glTF. Its world axes run east, up, south. The same reference frame locates field pins. A height of zero marks the modelled campus base. It is not an elevation above sea level.

## Which evidence decides a detail?

The [campus guide](https://www.bnbu.edu.cn/campus_life/Campus_Map.htm) supplies current building identities and relative locations. Its [illustration](https://www.bnbu.edu.cn/images/20261027ditu.jpg) has a date in the filename. For example, it labels V15 as Ming Xin, while a [2017 naming proposal](https://www.bnbu.edu.cn/info/1077/5364.htm) describes the four houses in another order. The scene follows the newer guide. D2 and D4 retain their building numbers.

The v89 plan gives exterior footprints, subdivided wings and the original coordinates. The separate [OpenStreetMap extract](evidence/outdoor_osm.json) adds paths, individual landmark positions, public amenities, building extensions and construction. This database contains information from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The extract records the retrieval date, bounding box and source edit dates. A shop's edit date does not confirm that it is still open. [The reducer](reconstruction/osm_extract.py) strips account metadata and projects coordinates into the scene frame.

Photographs and the [campus panorama](https://www.4dmodel.com/UICcode/code/#/list) help resolve which surfaces face the camera, the shape of a roofline and the difference between an open deck and an enclosed floor. Camera matches are visual, with no calibrated intrinsics, survey control or exact capture time for most views. External photographs are linked only. They are not textures in the download.

## Repeatable comparisons

Compare the external view with the corresponding camera or nearby orbit. A view name describes a starting position. It is possible to rotate to inspect the reverse side.

| Area | Independent checks applied to the model | Still uncertain |
| --- | --- | --- |
| Lake and library | [Library entrance](https://www.bnbu.edu.cn/en/info/1058/11125.htm), [across the lake](https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_LRC_%26_T4,_2023.jpg) and the elevated tour show two lower levels, a projecting glazed reading room, irregular white braces, dark service wall, stair and stepped green roof. | Heights, exact bracing angles, signage sizes, mullion counts and the junction between the lower terrace and dock. |
| T1 to T3 | [T1 entrance](https://fbm.bnbu.edu.cn/en/about_us/contact_us.htm) and [teaching gallery](https://www.bnbu.edu.cn/en/info/1058/11128.htm) show tiled strips, white soffits, projected bays and solar arrays. | Individual openings, stair widths and precise connection levels. |
| T4 to T8 | [Island view of T4](https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_T4_building,_2023.jpg) and the tour establish the end tower, broken white window headers, open corridors and colored gallery walls. | Gallery depth, door positions, supporting piers and seat rows. A continuous deck does not imply public access. |
| Arts Hill, island and gallery | [CC lake side](https://www.bnbu.edu.cn/en/info/1058/11127.htm) and [gallery elevation](https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_CC_block,_2023.jpg) show pale fins, blue glass, timber boardwalk and tiered waterfront. The guide resolves the two small arts wings. | Canopy locations, water level, ground grade and exact shoreline vegetation. |
| South gate | [Campus photographs](https://www.bnbu.edu.cn/en/info/1058/11124.htm) show the white name stone, flagpoles, gold sculpture, open stage and rooftop sport courts. The first three have mapped anchors. | Letter shapes, sculpture contours, seasonal flowers and internal roof equipment. |
| Bo Ya Town | [Residence gallery](https://admission.bnbu.edu.cn/info/1734/1470.htm) shows staggered surrounds, dark screens and projecting window frames. | All balcony positions are estimated. The four-faced clock's appearance is documented, its garden position and displayed time are illustrative. |
| Residence ring | [Phase II photographs](https://www.bnbu.edu.cn/info/1075/108089.htm) and [admissions photos](https://admission.bnbu.edu.cn/info/1734/1469.htm) resolve the colored breaks, numbered ends, screen bridges and the raised timber drum. | Local names for two residences, exact gate screens and the plant inventory. |
| Institute and pond | The oval building is the institute and dining complex in the guide. The exterior follows two visible glazed tiers around an atrium with broad terraces. The historical ID P2_LRC_LAB_COMPLEX is retained for lookup. | Interior levels and setbacks remain inferred. |
| Northern extension | [University construction report](https://www.bnbu.edu.cn/info/1078/105779.htm), [master plan](https://www.aedas.com/en/project/bnu-hkbu-united-international-college-uic-no-2-campus/) and [new library design](https://www.aedas.com/en/project/learning-resources-center-at-beijing-normal-hong-kong-baptist-university-bnbu-no-2-campus/) distinguish the separate library, academic wings and gate. | N identifiers are local. Design and developing labels are retained. No completion or public access claim. |
| Outdoor areas | The [tour](https://www.4dmodel.com/UICcode/code/#/list) shows sports markings, treelines and residential surroundings. The [ALOS-derived terrain tile](https://terrain.ardupilot.org/SRTM1/N22E113.hgt.zip) supplies the surrounding relief. | Campus ground is flattened under buildings and paths, with explicitly modelled ramps. Tree positions, props, neighboring roofs and distant woods are illustrative. |

## Scientific use

A modelled glass panel has no measured area or real pane identity. Model coordinates let an observer return to a candidate surface. Only field verification can connect it to a physical pane. A visual match, a high map overlap score or a large number of components cannot verify that connection. The catalogue, source links, dates, notes and exact component counts ship in `campus.json`. The v89 evidence and historical IDs remain separate.
