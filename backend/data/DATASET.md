# Networks

## Thapar Campus

The default web view uses thapar.json, with 103 vertices including 59 named access points and 123 road segments. The supplied campus diagram carries the FROSH mark. The original PNG is bundled unchanged in frontend/src. Its artwork belongs to its respective rights holders. Check reuse permission before redistributing it.

Run python -m backend.scripts.thapar to rebuild the graph from the manually traced lines. Coordinates in the script refer to the original 720 × 1584 screenshot. The display turns it a quarter turn counterclockwise and clips the black margins. Building click positions are separate from route endpoints, so selecting a building routes to its assigned road access point. Internal junction names and road names are descriptive.

The student estimated Main Entrance to Main Auditorium at 300 metres. Dividing 300 by the traced road length of roughly 252 pixels gives about 1.19 metres per pixel. Every road uses this same ratio, summing all bends. The diagram may distort relative distances. The 300 m value is a calibration input, not independent field validation. All traced links are treated as two-way, including smaller campus paths. Verify actual access restrictions and local conditions separately.

The header switches to /?map=demo for the network configured by ROUTEWISE_GRAPH, normally Willow. The two networks have separate routing endpoints and share the local history database. Only records matching the current dataset fingerprint can be reopened.

## Willow Campus

Willow Campus is fictional. Run python -m backend.scripts.demo from the root to regenerate the seeded 12 × 10 network. Coordinates measure metres east and south. Segment lengths follow polyline geometry rounded with a small upward margin. Try Main Gate to Central Library, then close r0. The looping bypass wins on hops. Campus roads close both ways.

Optional in an existing OSMnx 2 environment, run python -m backend.scripts.import_osm --center 30.356 76.364 --radius 600 near Thapar, Patiala. Requires internet. Set $env:ROUTEWISE_GRAPH="backend/data/osm.json" before starting Python. Unset it to restore campus. Geographic x/y are longitude/latitude. Reciprocal two-way records with matching endpoint set, way ID and rounded length collapse to one road. Directed records remain independent. Simplified edges can overlap visually. No tiles are required. Respect provider limits. Imported data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The import was not run because OSMnx was unavailable and installation was excluded.
