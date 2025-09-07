import json
import numpy as np
from scipy.spatial import Delaunay
import folium

# Fonction pour calculer l'indice de répartition
def indice_repartition(capacities, adjacence_liste):
    indices = []
    C_max = max(capacities) if capacities else 1  # Éviter la division par zéro

    for station_id, C in zip(station_ids, capacities):
        Nv = len(adjacence_liste.get(station_id, []))  # Nombre de connexions
        alpha = 0.5  # Facteur de pondération

        if Nv == 6:
            Ir = 0
        else:
            Ir = alpha * (abs(Nv - 6) / 6) + (1 - alpha) * ((C_max - C) / C_max)
        indices.append(Ir)

    return indices

# Étape 1 : Chargement des données JSON
with open("station_information.json", "r", encoding="utf-8") as f:
    velib = json.load(f)

stations_data = velib['data']['stations']

# Extraction des coordonnées et informations nécessaires
coordinates = [(s["station_id"], s["lat"], s["lon"], s["capacity"]) for s in stations_data]
station_ids = [s["station_id"] for s in stations_data]
latitudes = [s["lat"] for s in stations_data]
longitudes = [s["lon"] for s in stations_data]
capacities = [s["capacity"] for s in stations_data]

# Étape 2 : Triangulation de Delaunay et génération de la liste d'adjacence
coordonnees = [(s["lon"], s["lat"]) for s in stations_data]
points = np.array(coordonnees)
tri = Delaunay(points)

# Création de la liste d'adjacence
adj_list = {station_id: set() for station_id in station_ids}

# Ajouter les connexions entre les stations
for simplex in tri.simplices:
    s1, s2, s3 = simplex  # Indices des stations dans la liste
    id1, id2, id3 = station_ids[s1], station_ids[s2], station_ids[s3]

    adj_list[id1].update([id2, id3])
    adj_list[id2].update([id1, id3])
    adj_list[id3].update([id1, id2])

# Convertir les ensembles en listes
adjacence_liste = {station: list(neighbors) for station, neighbors in adj_list.items()}

# Calcul des indices de répartition
indice = indice_repartition(capacities, adjacence_liste)

# Vérifier les indices calculés
for station_id, ir in zip(station_ids, indice):
    print(f"Station ID: {station_id} - Indice: {ir}")

# Étape 3 : Visualisation sur une carte
map_center = [48.8566, 2.3522]
m = folium.Map(location=map_center, zoom_start=12)

# Fonction pour transformer l'indice en couleur
def indice_to_color(indice):
    red = int(255 * indice)
    green = int(255 * (1 - indice))
    return f'#{red:02x}{green:02x}00'

# Ajout des stations avec des couleurs dynamiques
for lat, lon, station_id, indice_normalise in zip(latitudes, longitudes, station_ids, indice):
    couleur = indice_to_color(indice_normalise)  
    popup_text = f"Station ID: {station_id}<br>Connectivité: {len(adjacence_liste.get(station_id, []))}"
    
    folium.CircleMarker(
        location=[lat, lon], 
        radius=5, 
        color=couleur, 
        fill=True, 
        fill_opacity=0.7, 
        popup=popup_text
    ).add_to(m)

# Ajout des triangles formés par la triangulation
for simplex in tri.simplices:
    points_triangle = [
        [points[simplex[0]][1], points[simplex[0]][0]],
        [points[simplex[1]][1], points[simplex[1]][0]],
        [points[simplex[2]][1], points[simplex[2]][0]],
        [points[simplex[0]][1], points[simplex[0]][0]],  
    ]
    folium.PolyLine(points_triangle, color="black", weight=1).add_to(m)

# Ajout d'une légende
legend_html = """
<div style="
    position: fixed;
    bottom: 50px;
    left: 50px;
    width: 250px;
    height: 100px;
    background-color: white;
    border:2px solid grey;
    z-index:9999;
    font-size:14px;
    padding: 10px;
    ">
    <b>Légende :</b><br>
    <i style="background:green; width:10px; height:10px; display:inline-block; border-radius:50%;"></i>
    Stations Vélib' (cercles verts)<br>
    <i style="background:red; width:10px; height:10px; display:inline-block; border-radius:50%;"></i>
    Stations Vélib' (cercles rouges)
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

# Sauvegarde de la carte
m.save("velib_stations_map.html")

# Sauvegarde de la liste d'adjacence
with open("liste_adjacence.json", "w", encoding="utf-8") as f:
    json.dump(adjacence_liste, f, indent=4)

print("Carte enregistrée sous 'velib_stations_map.html' et liste d'adjacence sauvegardée dans 'liste_adjacence.json'.")

