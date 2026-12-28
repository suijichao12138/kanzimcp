---
title: Recipe — data source setup workflow
description: How to create data sources, write schemas, bind properties to data, and handle runtime data updates.
tags: [recipe, datasource, data, schema, binding, runtime, dynamic]
source: [docs, plugin]
kanzi_version: "4.1.0"
---

Data Source Setup Workflow

WHEN TO USE
The user wants to connect UI elements to dynamic data — display live values, populate lists from data, or create forms that read/write structured data. Use this when the request mentions "data source", "data binding", "schema", "dynamic content", "live data", or "data-driven UI".

DATA SOURCE CONCEPTS
Kanzi data sources provide structured data that UI elements bind to:

```
Data Source (resource)
  └── Schema (defines data structure)
       ├── Field "title" (string)
       ├── Field "value" (float)
       └── Field "active" (bool)
```

UI nodes bind their properties to data source fields using `{DataContext.FieldName}` syntax in binding expressions.

STEPS

### Step 1: Create a Data Source

```
create_resource(resource_name="AppData", resource_category="Data Sources", resource_type="Data Source")
```

### Step 2: Define the Schema

Add properties to the data source that define its fields:

```
// Add a string field
set_property(target_kind="resource", resource_name="AppData", resource_type="data_source",
    property_name="DataSource.Title", value="Dashboard")

// Add numeric fields
set_property(target_kind="resource", resource_name="AppData", resource_type="data_source",
    property_name="DataSource.Speed", value=0)
set_property(target_kind="resource", resource_name="AppData", resource_type="data_source",
    property_name="DataSource.RPM", value=0)

// Add a boolean field
set_property(target_kind="resource", resource_name="AppData", resource_type="data_source",
    property_name="DataSource.IsActive", value=true)
```

### Step 3: Assign Data Source to a Node Tree

```
set_property(target_kind="node", node_path="RootPage",
    property_name="Node.DataContext", value="AppData")
```

The data source flows down the node tree — children inherit their parent's DataContext.

### Step 4: Bind UI Properties to Data Fields

```
// Bind text to a string field
create_binding(target_kind="node", node_path="RootPage/TitleLabel",
    property_name="TextConcept.Text", property_field="WHOLE_PROPERTY",
    expression="{DataContext.Title}")

// Bind opacity to a boolean field
create_binding(target_kind="node", node_path="RootPage/StatusLight",
    property_name="Node.Opacity", property_field="WHOLE_PROPERTY",
    expression="bool({DataContext.IsActive}) ? 1.0 : 0.3")

// Bind rotation to a numeric field (speedometer needle)
create_binding(target_kind="node", node_path="RootPage/Needle",
    property_name="RenderTransformation", property_field="ROTATION_Z",
    expression="float({DataContext.Speed}) * 2.5 - 125")
```

### Step 5: Update Data at Runtime

Data source values can be updated programmatically:
```
set_property(target_kind="resource", resource_name="AppData", resource_type="data_source",
    property_name="DataSource.Speed", value=120)
```

All bound properties automatically reflect the new value.

BINDING EXPRESSION PATTERNS FOR DATA

| Pattern | Expression |
|---|---|
| Direct value | `{DataContext.Speed}` |
| With formatting | `format("Speed: {} km/h", int({DataContext.Speed}))` |
| Conditional | `bool({DataContext.IsActive}) ? "Active" : "Inactive"` |
| Scaled | `float({DataContext.Speed}) / 100.0` |
| Color from data | `bool({DataContext.IsWarning}) ? Color4(1,0,0,1) : Color4(0,1,0,1)` |

MULTI-OBJECT DATA (Object Source)
For lists and collections, use Object Sources:

```
create_resource(resource_name="ItemListSource", resource_type="Object Source")
```

Object Sources provide arrays of data items that drive Grid List Box and List Box content.

COMMON MISTAKES
1. **DataContext not set**: Without assigning a DataContext to a parent node, `{DataContext.*}` bindings resolve to nothing.
2. **Wrong field name**: The binding expression field name must exactly match the data source property name. Use `DataSource.` prefix when setting values.
3. **Type mismatch in expressions**: Data source fields are untyped. Wrap in explicit conversions: `float()`, `int()`, `bool()`, `string()`.
4. **Missing binding refresh**: After changing a data source value, bound properties update automatically via Kanzi's binding system. No manual refresh needed.

query_knowledge: binding-expressions
query_knowledge: datasource-binding-impact-analysis
query_knowledge: datasource-runtime-evidence
