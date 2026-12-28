## Purpose

Help an observer record, revisit and exchange a site inspection without assigning false precision to a bird collision.

## ADDED Requirements

### Requirement: Local visits
The user SHALL be able to pin a location on a specific building, record inspection time, effort, findings and notes, save locally, reopen that location, edit or remove the record and exchange a versioned file.

#### Scenario: Repeat visit
- **WHEN** a second observer imports the exported visits
- **THEN** the same building, point and recorded observation can be recovered, and reimporting identical records does not duplicate observations.

#### Scenario: Invalid intake
- **WHEN** an import contains incompatible, malformed or conflicting data
- **THEN** the app identifies the problem and preserves prior valid visits.

### Requirement: Scientific boundaries
The system SHALL separate explicit zero detections from incomplete searches, preserve location and time provenance, and exclude unregistered visual glass from measured exposure and validated risk estimates.

#### Scenario: Review patrol effort
- **WHEN** a team reviews an interrupted search alongside a completed zero
- **THEN** only the completed visit contributes a zero and unverified locations remain candidates until a reviewed physical mapping supports monitoring intake.
