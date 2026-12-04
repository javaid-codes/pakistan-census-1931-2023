Full Kashmir geographic context - 4 December 2026

The map includes the whole Kashmir region in every view and export. Existing
Azad Jammu & Kashmir and Gilgit-Baltistan districts are retained. Five additional
Natural Earth polygons cover Jammu and Kashmir including Ladakh, Aksai Chin,
Shaksgam Valley, Demchok and Siachen Glacier. The Jammu and Kashmir source polygon
combines the Indian-administered Jammu/Kashmir and Ladakh areas; it is not a map
of their present internal districts.

These are regional context polygons, not added census districts. They have no
joined 1931 or 2023 literacy figures and never receive a zero or a neighbouring
district's rate. The existing 75 historical areas, 169 current districts and all
saved census numbers remain unchanged. Context is searchable, selectable and
visible at both ends of the year swipe. Full-country fitting includes its extent.

Source: Natural Earth, Admin 0 - Breakaway, Disputed Areas, 1:10m.
https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-breakaway-disputed-areas/
Licence: Public domain. The pinned repository commit, source URL and SHA-256 are
recorded in kashmir_context.geojson. The source subset retains the original
properties and all original coordinates. Generalized Natural Earth outlines can
differ from the WFP district dataset at their shared edges. These are geographic
context outlines rather than a reconstruction of the 1931 princely-state border.

Rebuild: python3 scripts/build_kashmir_context.py
This regenerates kashmir_context.geojson and updates the embedded context data
in Pakistan_District_Comparison.html. The map contains the data directly and
needs no remote boundary requests when opened locally.
