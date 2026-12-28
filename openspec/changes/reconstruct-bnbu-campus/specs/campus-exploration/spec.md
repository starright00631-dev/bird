## Purpose

Let visitors and field teams explore and revisit BNBU in an interactive offline 3D scene.

## ADDED Requirements

### Requirement: Navigate and inspect
The explorer SHALL provide an overview, searchable building selection by code or name, orbit and pedestrian controls, repeatable views, location context, lighting control and an accessible reset.

#### Scenario: Return to a landmark
- **WHEN** a user selects a building, examines it at eye level and returns to the overview
- **THEN** the selected site and nearby features remain spatially consistent and the user can return to that site without knowing coordinates.

#### Scenario: Small screen
- **WHEN** the explorer opens in a phone-sized viewport
- **THEN** controls remain reachable, touch can move the view, and panels can be dismissed to inspect the scene.

### Requirement: Reliable delivery
The release SHALL contain an offline entry point, a reusable 3D asset and reproducible build instructions. It SHALL preserve access to v89 and its evidence functions.

#### Scenario: Network disconnected
- **WHEN** the package is opened locally with remote requests disabled
- **THEN** the campus loads, navigation and field records work, and an unsupported graphics environment displays a useful message.

#### Scenario: Hosted layout
- **WHEN** the hosted package is served beneath a project path
- **THEN** the new entry and legacy routes work and building counts exclude placeholders.
