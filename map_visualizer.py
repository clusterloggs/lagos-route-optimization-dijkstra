import pandas as pd
import folium
import json

# 1. Define Coordinates for your locations (approximate Lat/Lon for Lagos)
LOCATIONS = {
    "Eko Atlantic": (6.4167, 3.4167),
    "Obalende": (6.4468, 3.4166),
    "Lekki Toll": (6.4357, 3.4862),
    "CMS": (6.4523, 3.3905),
    "Oshodi": (6.5562, 3.3532),
    "Agege": (6.6176, 3.3214),
    "Ketu": (6.5921, 3.3860),
    "Ikeja": (6.6018, 3.3515),
    "Secretariat": (6.6120, 3.3640), # Alausa
    "Meiran": (6.6730, 3.2840)
}

def generate_map(data_path, output_file="lagos_route_map.html", highlighted_path=None):
    """
    Generates an HTML map of the routes.
    
    Args:
        data_path: Path to the csv/txt file containing routes.
        output_file: Name of the output HTML file.
        highlighted_path: Optional list of location names representing the optimal route 
                          (e.g., ['Ikeja', 'Agege', 'Meiran']).
    """
    # Load the data
    df = pd.read_csv(data_path)
    
    # Initialize Map centered roughly on Lagos
    m = folium.Map(location=[6.5244, 3.3792], zoom_start=11)

    # 2. Add Nodes (Bus Stops) to the Map
    for name, coords in LOCATIONS.items():
        folium.Marker(
            location=coords,
            popup=name,
            tooltip=name,
            icon=folium.Icon(color="blue", icon="bus", prefix="fa")
        ).add_to(m)

    # 3. Add Edges (Routes) to the Map (Grey lines for all available paths)
    for index, row in df.iterrows():
        start_node = row['from']
        end_node = row['to']
        
        if start_node in LOCATIONS and end_node in LOCATIONS:
            start_coords = LOCATIONS[start_node]
            end_coords = LOCATIONS[end_node]
            
            # Draw line
            folium.PolyLine(
                locations=[start_coords, end_coords],
                color="gray",
                weight=2,
                opacity=0.5,
                tooltip=f"Price: {row['price']}, Time: {row['time']}"
            ).add_to(m)

    # 4. Highlight the Optimal Route (if provided)
    if highlighted_path:
        path_coords = [LOCATIONS[loc] for loc in highlighted_path if loc in LOCATIONS]
        if len(path_coords) > 1:
            folium.PolyLine(
                locations=path_coords,
                color="red",
                weight=5,
                opacity=0.8,
                tooltip="Optimal Route"
            ).add_to(m)

    # Save map
    m.save(output_file)
    print(f"Map saved to {output_file}")

def generate_google_map(data_path, api_key, output_file="lagos_route_google_map.html", highlighted_path=None):
    """
    Generates an HTML map using Google Maps JavaScript API.
    Requires a valid Google Maps API Key.
    """
    df = pd.read_csv(data_path)
    
    # Prepare data for JavaScript
    js_locations = []
    for name, (lat, lon) in LOCATIONS.items():
        js_locations.append({'name': name, 'lat': lat, 'lng': lon})
        
    js_edges = []
    for _, row in df.iterrows():
        start, end = row['from'], row['to']
        if start in LOCATIONS and end in LOCATIONS:
            js_edges.append({
                'start': {'lat': LOCATIONS[start][0], 'lng': LOCATIONS[start][1]},
                'end': {'lat': LOCATIONS[end][0], 'lng': LOCATIONS[end][1]},
                'info': f"Price: {row['price']}, Time: {row['time']}"
            })
            
    js_highlight = []
    if highlighted_path:
        for i in range(len(highlighted_path) - 1):
            u, v = highlighted_path[i], highlighted_path[i+1]
            if u in LOCATIONS and v in LOCATIONS:
                 js_highlight.append([
                     {'lat': LOCATIONS[u][0], 'lng': LOCATIONS[u][1]},
                     {'lat': LOCATIONS[v][0], 'lng': LOCATIONS[v][1]}
                 ])

    # HTML Template for Google Maps
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Lagos Route Optimization</title>
        <style>
            #map { height: 100%; }
            html, body { height: 100%; margin: 0; padding: 0; }
        </style>
        <script>
            function initMap() {
                const map = new google.maps.Map(document.getElementById("map"), {
                    zoom: 11,
                    center: { lat: 6.5244, lng: 3.3792 },
                });

                const locations = %s;
                const edges = %s;
                const highlight = %s;

                // Add Markers
                locations.forEach(loc => {
                    new google.maps.Marker({
                        position: {lat: loc.lat, lng: loc.lng},
                        map: map,
                        title: loc.name,
                        label: loc.name[0]
                    });
                });

                // Add All Routes (Grey)
                edges.forEach(edge => {
                    new google.maps.Polyline({
                        path: [edge.start, edge.end],
                        geodesic: true,
                        strokeColor: "#808080",
                        strokeOpacity: 0.5,
                        strokeWeight: 2
                    }).setMap(map);
                });
                
                // Add Highlighted Route (Red)
                highlight.forEach(path => {
                    new google.maps.Polyline({
                        path: path,
                        geodesic: true,
                        strokeColor: "#FF0000",
                        strokeOpacity: 1.0,
                        strokeWeight: 5
                    }).setMap(map);
                });
            }
        </script>
    </head>
    <body>
        <div id="map"></div>
        <script
            src="https://maps.googleapis.com/maps/api/js?key=%s&callback=initMap&v=weekly"
            async
        ></script>
    </body>
    </html>
    """ % (json.dumps(js_locations), json.dumps(js_edges), json.dumps(js_highlight), api_key)

    with open(output_file, "w") as f:
        f.write(html_template)
    print(f"Google Map saved to {output_file}")

if __name__ == "__main__":
    # Example usage: Just plot the network
    generate_map("paths.txt", output_file="lagos_network.html")
    
    # Example usage: Plot with a specific route highlighted (e.g., output from Dijkstra)
    # generate_map("paths.txt", output_file="lagos_solution.html", highlighted_path=["Ikeja", "Agege", "Meiran"])

    # Example usage for Google Maps (Replace 'YOUR_API_KEY' with your actual key)
    # generate_google_map("paths.txt", api_key="YOUR_API_KEY", highlighted_path=["Ikeja", "Agege", "Meiran"])