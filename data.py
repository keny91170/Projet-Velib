import json

#Phase 1 : Collecte et préparation des données

# ca c'est pour charger les données
with open("station_information.json", "r", encoding="utf-8") as f:
    velib = json.load(f)

stations_data = velib['data']['stations']

# Extraction des coordonnées 
coordinates = [(s["station_id"], s["lat"], s["lon"]) for s in stations_data]

# Phase 2 : Génération du graphe via Delaunay

#Triangulation de Delaunay
import numpy as np
from scipy.spatial import Delaunay

points = np.array([[s["lat"], s["lon"]] for s in stations_data])
tri = Delaunay(points)

#Phase 3 : Visualisation cartographique

#Carte avec Folium
import folium

m = folium.Map(location=[48.8566, 2.3522], zoom_start=12)

# Ajouter les stations
for s in stations_data:
    folium.CircleMarker(
        location=[s["lat"], s["lon"]],
        radius=s["capacity"] // 4,
        color='blue',
        fill=True,
        fill_color='blue'
    ).add_to(m)

m.save("velib_stations_map.html")


#Phase 4 : Construction de la liste d’adjacence

# À partir de tri.simplices
from collections import defaultdict

adj_list = defaultdict(set)

for simplex in tri.simplices:
    for i in range(3):
        a = simplex[i]
        b = simplex[(i+1) % 3]
        adj_list[a].add(b)
        adj_list[b].add(a)


#Phase 5 : Analyse

# Calcul de l’indice de répartition (Ir)





