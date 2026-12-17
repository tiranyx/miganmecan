# Changelog — MiganMecan

## Unreleased

- `uji_berdampak --rencana --rinci` reports changed, added and removed input paths;
  older caches remain readable and detailed plans never write the cache.

- Generalized research notes, replaced example data with synthetic fixtures, and added
  contribution instructions in English and Indonesian for the MIT release.
- `transmisi.pilih_pasangan_sama` now takes the caller's module series in `modul_mm`.
  This lets users select the applicable gear catalogue or licensed standard.
- `celah_tangan` checks guard openings and finds the largest opening for a stated distance
  using a table with caller-supplied provenance. `susunan_as` checks bore clearance and
  whether a part can be removed without taking out the shaft.
- `sisi_operator` checks left and right labels against an operator's position and heading.
  Label mappings let existing model exports retain their source identifiers.
- `umpan_manual` reports the theoretical capacities of the machine and manual feed separately.
  It also checks allowable cycle time, labour intensity, and the number of machines needed.
- `uji_berdampak` reruns affected checks using input fingerprints, command changes, and
  dependencies. A failed prerequisite prevents downstream checks from running.
- `geometri_rol` distinguishes counter-rotating rollers whose relative phase can vary from those
  fixed in phase. For same-hand helices the axial sweep accounts for all relative phases when
  the roller is long enough. Fixed-phase screening includes tip, root, and radial tooth segments
  where enough geometry is supplied. Results report model and grid limits.
- `transmisi` checks equal spur-gear pairs and blade-nut thread direction. Forced deceleration
  triggers a mechanical retention requirement. The older `ada_rem_motor` input is supported.
- `kriteria_sim` supports checking registered simulation targets. Pass criteria cover feed,
  duration, warm-up, jams, queue growth, output, and repeat runs.
- `mekanik` adds reducer output and stall torque checks. `listrik` adds a staggered-start current
  budget to help distinguish running loads from startup loads.
- `pengadaan` adds services, fractions for measured quantities, and price provenance. Its CSV
  reader accepts the optional `harga_sumber` field.
- Derived evidence status follows the weakest input. Tests exercise the combinations in the
  calculator and deterministic evaluator.
- Drawing, simulation, and frozen-model procedures describe the source revision, bounds of an
  analytic result, and what to check in CAD or on a physical rig.

## 0.5.0 · 2026-12-13

- Added granular screw torque, contact power, sample order statistics, and an I/O list checker.
  These extend the screening workflows beyond static sizing.
- Added BOM CSV import, purchase-to-order items, and a stock-size tolerance check. The checker
  derives availability classes from source and lead-time evidence.
- Hardened evaluation of numeric inputs, status, units, and file hashes. The evaluator can flag
  a mismatch between a written question and its machine-readable data.
- Added package metadata in `pyproject.toml` and recorded the version in evaluation reports.
- Improved mutation reports to distinguish assertion failures from invalid mutants.

## 0.4.0 · 2026-12-13

- Added drawing and BOM checkers to catch missing scales, title fields, crossed callouts,
  unsupported part references, and incomplete procurement evidence before fabrication review.
- Added a purchasing skill and a drawing readability check for workshop users.
- Added question evidence fields for quoted input values and their status. This helps catch
  omitted numbers, unit prefixes, and unsupported evidence claims during oracle validation.

## 0.3.0 · 2026-12-13

- Added a deterministic evaluation harness with golden cases for the engineering roles,
  metamorphic checks, answer mutations, and Wilson intervals for reported scores.
- Hardened the harness against invalid numbers, incompatible units and status, duplicate keys
  or IDs, missing sets, and mismatched question text. Set fingerprints support reproducibility.
- Fixed domains for impossible conveyor geometry and shaft torque magnitude.
- Added a source confidentiality check for staged files. Each maintainer supplies their own
  private list of confidential terms.
- Documented runtime, data model, CAD verification, and licensing decisions for the skill library.

## 0.2.0 · 2026-12-13

- Recorded the CAD tool, evidence status, and calculator maintenance decisions.
- Added calibrated evidence to the value model and required provenance for calibrated and measured inputs.
  This keeps results traceable to their source.

## 0.1.1 · 2026-12-13

- Added a method inventory and a STEP comparison plan to reuse existing tools and verify their exports.

## 0.1.0 · 2026-12-13

- Started the engineering library with role cards, work procedures, and screening calculators.
  These give teams a shared way to review what supports a design number before drafting.
