# Catamaran concept v0

Concept only: generated mesh (not a Fusion parametric model), not printed, not float-tested.

- Hulls 250 × 64 × 58 mm, 180 mm apart (centre to centre). Combined hull volume ≈ 1.19 L, so at most ≈ 1.2 kg of buoyancy in seawater if fully submerged. Real payload must stay well below that.
- Electronics box inner 110 × 80 × 45 mm, 2.5 mm wall, lid with locating lip, 9 mm hole for the probe tube. Not yet sealed (needs gasket or O-ring groove).
- Board and GPS blocks are size estimates; measure real parts first.
- STL files in `stl/` (one hull; print twice). Regenerate with `concept_model.py` (needs trimesh + manifold3d).
- Next: rebuild parametrically in Fusion with named parameters, add gasket groove, screw bosses, battery bay, and a waterline check from real weights.
