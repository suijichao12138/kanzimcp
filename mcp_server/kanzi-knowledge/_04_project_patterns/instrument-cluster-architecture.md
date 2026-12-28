---
title: Instrument cluster architecture pattern
description: Kanzi architecture pattern for speed, RPM, fuel, warning lights, modes, and data-bound instrument cluster projects.
tags: [project-pattern, instrument-cluster, dashboard, gauge, speedometer, datasource, binding, state-manager, hmi]
---
Instrument Cluster Architecture Pattern

WHEN TO USE
Use this when the user asks to design a dashboard, instrument cluster, speedometer, RPM gauge, 4WD status panel, or warning-light panel.

ARCHITECTURE GOALS
  - Separate data model, visual widgets, and screen layout.
  - Make every externally driven value explicit.
  - Keep gauges reusable as prefabs.
  - Keep warning states and modes testable.

RECOMMENDED STRUCTURE
  Root 2D / Page
    ClusterLayout
      SpeedGauge Prefab View
      RpmGauge Prefab View
      FuelGauge Prefab View
      WarningLights
      ModePanel
      4WDPanel when needed

DATA CONTRACT
Create or document properties for:
  - VehicleSpeed
  - EngineRpm
  - FuelLevel
  - Gear
  - DriveMode
  - FourWheelDriveMode
  - Warning flags
  - Theme or day/night mode

WIDGET PATTERN
Each gauge prefab should own:
  - value property
  - min/max range
  - needle or arc visual
  - binding expression that maps value to rotation, sweep, or text
  - optional state manager for warning/disabled/error mode

BINDING RULE
Use bindings for value-to-visual transformations, but keep the source paths discoverable. When debugging, trace from DataContext or custom property to the widget property, then to the final visual property.

VALIDATION
  - Test minimum, midpoint, maximum, and out-of-range values.
  - Verify text formatting separately from gauge motion.
  - Verify warning lights on/off.
  - If the user asks for a Data Source sequence diagram, distinguish static bindings from runtime timing evidence.
