---
title: HMI and instrument cluster patterns
description: Common HMI archetypes — gauges, layouts, indicators, warning icons — and the node structures that implement them.
tags: [hmi, instrument, cluster, gauge, speedometer, tachometer, warning, indicator]
source: [curated]
kanzi_version: 4.1.0-alpha2
---
HMI / Instrument Cluster Patterns

PURPOSE
When a user asks for a "speedometer", "fuel gauge", or "warning light", the request maps onto a small set of recurring HMI archetypes. This reference documents the archetype catalogue so you can create sensible starting structures and ask meaningful clarifying questions.

GAUGE TYPES

  speed        Speedometer
               Naming patterns: SpeedGauge, Speedometer, Speed
               Typical range: 0-260 km/h, 0-180 mph
               Primary gauge

  rpm          Tachometer
               Naming patterns: RpmGauge, Tachometer, RPM
               Typical range: 0-8000 rpm
               Primary gauge

  fuel         Fuel level gauge
               Naming patterns: FuelGauge, FuelLevel, Fuel
               Typical range: 0-100 (percent)
               Secondary gauge

  temperature  Coolant temperature gauge
               Naming patterns: TempGauge, Temperature, Coolant
               Typical range: 0-120 (celsius)
               Secondary gauge

CLUSTER LAYOUTS

  classic_dual    Two primary gauges side-by-side (speed + rpm), horizontal
  digital_speed   Digital speed readout with analog rpm
  full_analog     Four-gauge analog layout (speed + rpm + fuel + temperature) in quadrants
  minimal         Single digital panel, no analog gauges

WARNING ICONS

  check_engine   Patterns: CheckEngine, MIL, EngineWarning
                 Signal source: vehicle.CheckEngine
  oil_pressure   Patterns: OilPressure, OilWarning
                 Signal source: vehicle.OilPressure
  battery        Patterns: BatteryWarning, Charging
                 Signal source: vehicle.BatteryStatus
  fuel_low       Patterns: FuelLow, LowFuel
                 Signal source: vehicle.FuelLow
  seatbelt       Patterns: SeatbeltWarning, Seatbelt
                 Signal source: vehicle.SeatbeltFastened
  abs            Patterns: ABSWarning, ABS
                 Signal source: vehicle.ABSActive

TURN / BEAM INDICATORS
Not gauges, not warnings — simple boolean indicators:
  TurnSignalLeft, TurnSignalRight, HighBeam, LowBeam, Hazard

TYPICAL HIERARCHY

  InstrumentCluster (Viewport 2D or Page)
  |-- background (Image 2D or custom material)
  |-- gauges
  |   |-- SpeedGauge
  |   |-- RpmGauge
  |   |-- FuelGauge
  |   +-- TempGauge
  |-- indicators
  |   |-- TurnSignalLeft
  |   |-- TurnSignalRight
  |   |-- HighBeam
  |   +-- LowBeam
  |-- warning_icons
  |   |-- CheckEngine
  |   |-- OilPressure
  |   |-- BatteryWarning
  |   +-- FuelLow
  +-- overlays (modal messages, popups)

WIRING
Gauge needles are typically driven by a binding from a vehicle-state property (float in range) to `Node3D.LayoutTransformation` rotation or to a Node2D angle — see the binding-expressions entry for the expression syntax. Warning icons toggle visibility (Node.Visible) from a boolean signal, usually via a PropertyBinding.
