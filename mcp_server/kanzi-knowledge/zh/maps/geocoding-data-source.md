---
title: Using the Geocoding Data Source
description: Use the Geocoding Data Source to get map features from geocoding results.
tags: [maps, plugin, html]
source: [plugin]
kanzi_version: 3.9.x/4.1.x
---

# Using the Geocoding Data Source 
Use the Geocoding Data Source to get map features from geocoding results.
To create a Geocoding Data Source:
- 
In the Data Sources window, click Create Data Source and set the Data Source Type to Kanzi.Maps.GeocodingDataSource. ![../../_images/create-data-source2.png](../../_images/create-data-source2.png) ![../../_images/create-geocoding-data-source.png](../../_images/create-geocoding-data-source.png) 
- 
Next to the Geocoding Data Source that you created, click ![reload-data-source](../../_images/reload-data-source1.png) to create these data objects:
- 
text contains a textual representation of the map feature.
- 
address contains an optional street address of the map feature.
- 
type contains the type of the map feature.
- 
subtype contains the subtype of the map feature. The subtype depends on the map backend.
- 
latitude contains the latitude coordinate of the center point of the map feature.
- 
longitude contains the longitude coordinate of the center point of the map feature.
- 
latlong contains the latitude-longitude coordinates of the center point of the map feature in string format.
- 
request_latitude contains the latitude coordinate of the geocoding request.
- 
request_longitude contains the longitude coordinate of the geocoding request.
- 
request_latlong contains the latitude-longitude coordinates of the geocoding request in string format. ![../../_images/data-sources-geocoding-data-source.png](../../_images/data-sources-geocoding-data-source.png) 
- 
To restrict the geocoding result to a specific type of map feature, next to the Geocoding Data Source that you created, click ![configure-data-source](../../_images/quick-edit-properties.png) and set the Feature Type property to one of the available values:
- 
Country
- 
Region
- 
Postcode
- 
District
- 
Place
- 
Locality
- 
Neighborhood
- 
Address
- 
Poi
- 
Landmark ![../../_images/data-sources-geocoding-data-source-feature-type.png](../../_images/data-sources-geocoding-data-source-feature-type.png) 
- 
To populate the Geocoding Data Source with a map feature, use the Set Reverse Geocoding Location action where you set the WGS84 latitude-longitude coordinate of the location for which you want to get map features.
## See also 
Using the Navigation Data Source
Using the Route Data Source
Using the Tile Data Source
Using the XML Data Source Using the Kanzi Maps assets Previous Using elevation data Contents 
- Using the Geocoding Data Source 
- See also
