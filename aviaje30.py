"""
AVIAJE30.PY - RECORRIDO TURÍSTICO POR MÚNICH EN 2 DÍAS
Programa optimizado para evitar errores 403 de OpenStreetMap
Usuario registrado: ajonji2@yahoo.es-ES
"""

import folium
import webbrowser
import os
import json
import pandas as pd
from datetime import datetime
import requests
import time
from math import radians, sin, cos, sqrt, atan2
from folium.plugins import MarkerCluster, Fullscreen
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# ============================================
# CONFIGURACIÓN - EVITAR ERROR 403
# ============================================

USER_AGENT = 'ajonji2@yahoo.es-ES - RecorridoMunichApp/2.0'

HEADERS = {
    'User-Agent': USER_AGENT,
    'Accept': 'application/json, text/html, */*',
    'Accept-Language': 'es-ES,es;q=0.9',
    'Referer': 'https://github.com/ajonji2/aviaje30',
    'Cache-Control': 'no-cache',
    'From': 'ajonji2@yahoo.es-ES'  # Identificación para OSM
}

# ============================================
# SITIOS TURÍSTICOS - DÍA 1 y DÍA 2
# ============================================

# Puedes ampliar esta tabla editando directamente el archivo CSV o JSON
SITIOS_MUNICH = [
    # === DÍA 1: Centro Histórico y Cultura ===
    {
        "nombre": "Marienplatz",
        "lat": 48.1371,
        "lon": 11.5754,
        "descripcion": "Plaza principal con el Nuevo Ayuntamiento y el Glockenspiel",
        "categoria": "Plaza",
        "dia": 1,
        "horario": "24h",
        "tiempo_estimado": 1.0,
        "icono": "info-sign",
        "color": "red",
        "direccion": "Marienplatz, 80331 München"
    },
    {
        "nombre": "Frauenkirche",
        "lat": 48.1386,
        "lon": 11.5733,
        "descripcion": "Catedral gótica con características cúpulas de cebolla",
        "categoria": "Iglesia",
        "dia": 1,
        "horario": "07:00-20:00",
        "tiempo_estimado": 1.0,
        "icono": "cloud",
        "color": "purple",
        "direccion": "Frauenplatz 1, 80331 München"
    },
    {
        "nombre": "Hofbräuhaus",
        "lat": 48.1376,
        "lon": 11.5803,
        "descripcion": "Cervecería tradicional bávara fundada en 1589",
        "categoria": "Cervecería",
        "dia": 1,
        "horario": "09:00-23:30",
        "tiempo_estimado": 1.5,
        "icono": "glass",
        "color": "orange",
        "direccion": "Platzl 9, 80331 München"
    },
    {
        "nombre": "Viktualienmarkt",
        "lat": 48.1354,
        "lon": 11.5759,
        "descripcion": "Mercado tradicional con productos locales y comida",
        "categoria": "Mercado",
        "dia": 1,
        "horario": "08:00-20:00",
        "tiempo_estimado": 1.5,
        "icono": "shopping-cart",
        "color": "cadetblue",
        "direccion": "Viktualienmarkt 3, 80331 München"
    },
    {
        "nombre": "Pinacoteca Antigua",
        "lat": 48.1499,
        "lon": 11.5706,
        "descripcion": "Museo de arte con obras de maestros europeos",
        "categoria": "Museo",
        "dia": 1,
        "horario": "10:00-18:00",
        "tiempo_estimado": 2.0,
        "icono": "picture",
        "color": "blue",
        "direccion": "Barer Str. 27, 80333 München"
    },
    {
        "nombre": "Jardín Inglés",
        "lat": 48.1524,
        "lon": 11.5912,
        "descripcion": "Gran parque público con el Chinesischer Turm",
        "categoria": "Parque",
        "dia": 1,
        "horario": "24h",
        "tiempo_estimado": 2.0,
        "icono": "tree",
        "color": "green",
        "direccion": "Englischer Garten, 80538 München"
    },
    
    # === DÍA 2: Palacios y Modernidad ===
    {
        "nombre": "Castillo de Nymphenburg",
        "lat": 48.1584,
        "lon": 11.5031,
        "descripcion": "Palacio barroco con hermosos jardines y el Amalienburg",
        "categoria": "Palacio",
        "dia": 2,
        "horario": "09:00-18:00",
        "tiempo_estimado": 2.5,
        "icono": "tower",
        "color": "darkred",
        "direccion": "Schloss Nymphenburg 1, 80638 München"
    },
    {
        "nombre": "BMW Welt y Museo",
        "lat": 48.1769,
        "lon": 11.5584,
        "descripcion": "Centro de experiencia BMW con arquitectura futurista",
        "categoria": "Museo",
        "dia": 2,
        "horario": "09:00-18:00",
        "tiempo_estimado": 2.0,
        "icono": "car",
        "color": "blue",
        "direccion": "Am Olympiapark 1, 80809 München"
    },
    {
        "nombre": "Olympiapark",
        "lat": 48.1733,
        "lon": 11.5478,
        "descripcion": "Parque olímpico con la Torre de Telecomunicaciones",
        "categoria": "Parque",
        "dia": 2,
        "horario": "09:00-20:00",
        "tiempo_estimado": 2.0,
        "icono": "flag",
        "color": "green",
        "direccion": "Spiridon-Louis-Ring 7, 80809 München"
    },
    {
        "nombre": "Residenz München",
        "lat": 48.1411,
        "lon": 11.5782,
        "descripcion": "Antiguo palacio real de los Wittelsbach",
        "categoria": "Palacio",
        "dia": 2,
        "horario": "09:00-18:00",
        "tiempo_estimado": 2.0,
        "icono": "tower",
        "color": "darkred",
        "direccion": "Residenzstraße 1, 80333 München"
    },
    {
        "nombre": "Deutsches Museum",
        "lat": 48.1299,
        "lon": 11.5826,
        "descripcion": "El museo de ciencia y tecnología más grande del mundo",
        "categoria": "Museo",
        "dia": 2,
        "horario": "09:00-17:00",
        "tiempo_estimado": 3.0,
        "icono": "cog",
        "color": "blue",
        "direccion": "Museumsinsel 1, 80538 München"
    }
]

# ============================================
# FUNCIONES DE DISTANCIA
# ============================================

def calcular_distancia(punto1, punto2):
    """Calcula distancia en km usando fórmula de Haversine"""
    R = 6371
    lat1, lon1 = punto1
    lat2, lon2 = punto2
    
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return R * c

# ============================================
# FUNCIONES PARA RUTAS (SIN 403)
# ============================================

def obtener_ruta_osrm(origen, destino, max_intentos=2):
    """Obtiene ruta usando OSRM con manejo de errores 403"""
    for intento in range(max_intentos):
        try:
            url = f"http://router.project-osrm.org/route/v1/driving/{origen[1]},{origen[0]};{destino[1]},{destino[0]}"
            
            params = {
                "overview": "full",
                "geometries": "geojson",
                "steps": "false",
                "alternatives": "false"
            }
            
            response = requests.get(
                url, 
                params=params, 
                headers=HEADERS,
                timeout=8
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 'Ok' and data.get('routes'):
                    ruta = data['routes'][0]['geometry']['coordinates']
                    return [[coord[1], coord[0]] for coord in ruta]
            elif response.status_code == 403:
                time.sleep(2)
                continue
                
        except requests.exceptions.RequestException:
            time.sleep(1)
            continue
    
    # Fallback: línea recta
    return [origen, destino]

def calcular_rutas_por_dia(sitios):
    """Calcula rutas separadas por día"""
    rutas = {1: [], 2: []}
    
    for dia in [1, 2]:
        sitios_dia = [s for s in sitios if s['dia'] == dia]
        
        for i in range(len(sitios_dia) - 1):
            origen = (sitios_dia[i]['lat'], sitios_dia[i]['lon'])
            destino = (sitios_dia[i+1]['lat'], sitios_dia[i+1]['lon'])
            
            ruta = obtener_ruta_osrm(origen, destino)
            distancia = calcular_distancia(origen, destino)
            
            rutas[dia].append({
                'origen': sitios_dia[i]['nombre'],
                'destino': sitios_dia[i+1]['nombre'],
                'ruta': ruta,
                'distancia': distancia
            })
            
            time.sleep(0.5)  # Rate limiting
    
    return rutas

# ============================================
# CREACIÓN DEL MAPA
# ============================================

def crear_mapa_recorrido(sitios, mostrar_todo=True):
    """Crea el mapa interactivo con los sitios y rutas"""
    
    # Centro del mapa
    centro_munich = [48.1371, 11.5754]
    
    # Crear mapa base
    mapa = folium.Map(
        location=centro_munich,
        zoom_start=13,
        tiles='OpenStreetMap',
        attr='© OpenStreetMap contributors'
    )
    
    # Añadir botón de pantalla completa
    Fullscreen().add_to(mapa)
    
    # Título con información del usuario
    title_html = f'''
        <div style="position: fixed; top: 10px; left: 50%; transform: translateX(-50%); 
                    z-index: 1000; background-color: rgba(255,255,255,0.95); 
                    padding: 12px 20px; border-radius: 10px; 
                    box-shadow: 0 0 20px rgba(0,0,0,0.3); 
                    font-family: Arial, sans-serif;
                    text-align: center;
                    border: 2px solid #003399;">
            <h3 style="margin: 0; color: #003399;">🗺️ Recorrido por Múnich - 2 Días</h3>
            <p style="margin: 3px 0 0 0; font-size: 11px; color: #666;">
                Usuario: ajonji2@yahoo.es-ES | {len(sitios)} sitios
            </p>
        </div>
    '''
    mapa.get_root().html.add_child(folium.Element(title_html))
    
    # Colores por día
    colores_dia = {1: '#0066CC', 2: '#CC3300'}
    colores_ruta = {1: '#0044AA', 2: '#AA2200'}
    
    # Crear clusters por día
    for dia in [1, 2]:
        sitios_dia = [s for s in sitios if s['dia'] == dia]
        
        # Cluster para el día
        cluster = MarkerCluster(
            name=f"Día {dia}",
            icon_create_function=None
        ).add_to(mapa)
        
        for idx, sitio in enumerate(sitios_dia, 1):
            # Popup mejorado
            popup_text = f"""
            <div style="font-family: Arial, sans-serif; width: 250px;">
                <h4 style="margin: 5px 0; color: #003399; border-bottom: 2px solid #003399; padding-bottom: 5px;">
                    {sitio['nombre']}
                </h4>
                <p style="margin: 8px 0; font-size: 12px; line-height: 1.4;">
                    {sitio['descripcion']}
                </p>
                <div style="margin: 3px 0;">
                    <span style="font-size: 11px;">🏷️ {sitio['categoria']}</span>
                </div>
                <div style="margin: 3px 0;">
                    <span style="font-size: 11px;">🕐 {sitio.get('horario', 'N/A')}</span>
                </div>
                <div style="margin: 3px 0;">
                    <span style="font-size: 11px;">⏱️ {sitio.get('tiempo_estimado', 1)} horas</span>
                </div>
                <div style="margin: 3px 0; font-size: 10px; color: #666;">
                    📍 {sitio.get('direccion', '')}
                </div>
                <div style="margin: 5px 0; font-size: 11px; color: {colores_dia[dia]}; font-weight: bold;">
                    📌 Día {dia} - Paso {idx} de {len(sitios_dia)}
                </div>
            </div>
            """
            
            # Icono con color según día
            icono = folium.Icon(
                color=sitio.get('color', 'blue'),
                icon=sitio.get('icono', 'info-sign'),
                prefix='glyphicon'
            )
            
            # Marcador en el cluster
            folium.Marker(
                location=[sitio['lat'], sitio['lon']],
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=f"Día {dia} - {sitio['nombre']}",
                icon=icono
            ).add_to(cluster)
            
            # Número de orden flotante
            folium.map.Marker(
                location=[sitio['lat'] + 0.0008, sitio['lon'] + 0.0008],
                icon=folium.DivIcon(
                    html=f'''
                        <div style="
                            font-size: 11px; 
                            font-weight: bold; 
                            color: white; 
                            background: {colores_dia[dia]}; 
                            border-radius: 50%; 
                            width: 22px; 
                            height: 22px; 
                            display: flex; 
                            align-items: center; 
                            justify-content: center;
                            border: 2px solid white;
                            box-shadow: 0 2px 5px rgba(0,0,0,0.3);
                        ">
                            {idx}
                        </div>
                    '''
                )
            ).add_to(mapa)
    
    # Calcular y dibujar rutas por día
    print("\n🔄 Calculando rutas...")
    rutas = calcular_rutas_por_dia(sitios)
    
    for dia in [1, 2]:
        for ruta_info in rutas[dia]:
            ruta_coords = ruta_info['ruta']
            
            # Línea de la ruta con color según día
            folium.PolyLine(
                locations=ruta_coords,
                color=colores_ruta[dia],
                weight=4,
                opacity=0.8,
                popup=f"Día {dia}: {ruta_info['origen']} → {ruta_info['destino']}",
                tooltip=f"Día {dia} - {ruta_info['distancia']:.2f} km"
            ).add_to(mapa)
            
            # Marca de distancia
            if len(ruta_coords) > 2:
                mid_idx = len(ruta_coords) // 2
                mid_point = ruta_coords[mid_idx]
                
                folium.map.Marker(
                    location=mid_point,
                    icon=folium.DivIcon(
                        html=f'''
                            <div style="
                                font-size: 9px; 
                                background: white; 
                                padding: 2px 8px; 
                                border-radius: 12px; 
                                border: 2px solid {colores_ruta[dia]}; 
                                box-shadow: 0 2px 5px rgba(0,0,0,0.2);
                                font-weight: bold;
                                color: {colores_ruta[dia]};
                            ">
                                {ruta_info['distancia']:.1f} km
                            </div>
                        '''
                    )
                ).add_to(mapa)
    
    # Leyenda con días
    leyenda_html = f'''
        <div style="position: fixed; bottom: 50px; right: 50px; z-index: 1000; 
                    background-color: rgba(255,255,255,0.95); 
                    padding: 12px 15px; 
                    border-radius: 10px; 
                    border: 1px solid #ddd; 
                    font-family: Arial, sans-serif; 
                    font-size: 11px;
                    box-shadow: 0 0 15px rgba(0,0,0,0.2);
                    min-width: 140px;">
            <strong style="color: #003399;">📅 Leyenda</strong><br>
            <span style="color: {colores_dia[1]};">●</span> Día 1 - Centro<br>
            <span style="color: {colores_dia[2]};">●</span> Día 2 - Palacios<br>
            <hr style="margin: 5px 0; border: none; border-top: 1px solid #ddd;">
            <span style="color: {colores_ruta[1]};">━━━</span> Ruta Día 1<br>
            <span style="color: {colores_ruta[2]};">━━━</span> Ruta Día 2<br>
            <span style="font-size: 10px; color: #666;">🔢 Orden de visita</span>
        </div>
    '''
    mapa.get_root().html.add_child(folium.Element(leyenda_html))
    
    return mapa

# ============================================
# EDITOR DE TABLA DE SITIOS
# ============================================

class EditorSitios:
    """Interfaz gráfica para editar la tabla de sitios"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AVIAJE29 - Editor de Sitios de Múnich")
        self.root.geometry("1200x700")
        
        # Frame principal
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        titulo = ttk.Label(main_frame, text="📋 TABLA DE SITIOS TURÍSTICOS - MÚNICH", 
                          font=('Arial', 14, 'bold'))
        titulo.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Información usuario
        info = ttk.Label(main_frame, 
                        text=f"Usuario: ajonji2@yahoo.es-ES | {len(SITIOS_MUNICH)} sitios cargados",
                        font=('Arial', 10))
        info.grid(row=1, column=0, columnspan=3, pady=5)
        
        # Treeview para mostrar datos
        columns = ('Nombre', 'Latitud', 'Longitud', 'Descripción', 'Categoría', 'Día', 'Horario', 'Tiempo')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=20)
        
        # Configurar columnas
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        # Ajustar anchos específicos
        self.tree.column('Nombre', width=120)
        self.tree.column('Descripción', width=200)
        self.tree.column('Categoría', width=100)
        self.tree.column('Latitud', width=90)
        self.tree.column('Longitud', width=90)
        
        self.tree.grid(row=2, column=0, columnspan=3, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=2, column=3, sticky='ns')
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Botones
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(btn_frame, text="➕ Añadir Sitio", command=self.agregar_sitio).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Editar Sitio", command=self.editar_sitio).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Eliminar Sitio", command=self.eliminar_sitio).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Guardar", command=self.guardar_datos).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗺️ Generar Mapa", command=self.generar_mapa).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 Exportar CSV", command=self.exportar_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📥 Importar CSV", command=self.importar_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="↻ Recargar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)
        
        # Cargar datos iniciales
        self.cargar_datos()
    
    def cargar_datos(self):
        """Carga los sitios en el treeview"""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Añadir datos
        for sitio in SITIOS_MUNICH:
            self.tree.insert('', 'end', values=(
                sitio['nombre'],
                f"{sitio['lat']:.4f}",
                f"{sitio['lon']:.4f}",
                sitio['descripcion'][:50] + ('...' if len(sitio['descripcion']) > 50 else ''),
                sitio['categoria'],
                sitio['dia'],
                sitio.get('horario', ''),
                f"{sitio.get('tiempo_estimado', 1)}h"
            ))
    
    def agregar_sitio(self):
        """Abre ventana para agregar nuevo sitio"""
        self.ventana_edicion(None)
    
    def editar_sitio(self):
        """Abre ventana para editar sitio seleccionado"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un sitio para editar")
            return
        
        # Obtener el sitio seleccionado
        item = seleccion[0]
        valores = self.tree.item(item, 'values')
        # Encontrar el sitio en la lista por nombre
        for sitio in SITIOS_MUNICH:
            if sitio['nombre'] == valores[0]:
                self.ventana_edicion(sitio, item)
                break
    
    def ventana_edicion(self, sitio=None, item=None):
        """Ventana para agregar o editar sitio"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Editar Sitio" if sitio else "Agregar Sitio")
        ventana.geometry("500x550")
        
        # Variables
        campos = {}
        labels = [
            ('Nombre', 'nombre', 0),
            ('Latitud', 'lat', 1),
            ('Longitud', 'lon', 2),
            ('Descripción', 'descripcion', 3),
            ('Categoría', 'categoria', 4),
            ('Día (1 o 2)', 'dia', 5),
            ('Horario', 'horario', 6),
            ('Tiempo estimado (horas)', 'tiempo_estimado', 7),
            ('Dirección', 'direccion', 8)
        ]
        
        for label, key, row in labels:
            ttk.Label(ventana, text=label).grid(row=row, column=0, padx=10, pady=5, sticky='e')
            
            if key == 'descripcion':
                entry = tk.Text(ventana, height=3, width=40)
                entry.grid(row=row, column=1, padx=10, pady=5)
            else:
                entry = ttk.Entry(ventana, width=40)
                entry.grid(row=row, column=1, padx=10, pady=5)
            
            # Cargar valor existente
            if sitio and key in sitio:
                if key == 'descripcion':
                    entry.insert('1.0', sitio[key])
                else:
                    entry.insert(0, str(sitio[key]))
            
            campos[key] = entry
        
        def guardar():
            try:
                datos = {}
                datos['nombre'] = campos['nombre'].get()
                datos['lat'] = float(campos['lat'].get())
                datos['lon'] = float(campos['lon'].get())
                datos['descripcion'] = campos['descripcion'].get('1.0', tk.END).strip()
                datos['categoria'] = campos['categoria'].get()
                datos['dia'] = int(campos['dia'].get())
                datos['horario'] = campos['horario'].get()
                datos['tiempo_estimado'] = float(campos['tiempo_estimado'].get())
                datos['direccion'] = campos['direccion'].get()
                datos['icono'] = 'info-sign'  # Valor por defecto
                datos['color'] = 'blue'  # Valor por defecto
                
                if not datos['nombre'] or not datos['descripcion']:
                    messagebox.showwarning("Advertencia", "Nombre y descripción son obligatorios")
                    return
                
                if sitio:
                    # Editar existente
                    for key in datos:
                        sitio[key] = datos[key]
                else:
                    # Agregar nuevo
                    SITIOS_MUNICH.append(datos)
                
                self.cargar_datos()
                ventana.destroy()
                messagebox.showinfo("Éxito", "Sitio guardado correctamente")
                
            except ValueError as e:
                messagebox.showerror("Error", f"Dato inválido: {e}")
        
        ttk.Button(ventana, text="Guardar", command=guardar).grid(row=9, column=0, columnspan=2, pady=20)
    
    def eliminar_sitio(self):
        """Elimina el sitio seleccionado"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un sitio para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Eliminar este sitio?"):
            item = seleccion[0]
            valores = self.tree.item(item, 'values')
            
            # Eliminar de la lista
            for i, sitio in enumerate(SITIOS_MUNICH):
                if sitio['nombre'] == valores[0]:
                    del SITIOS_MUNICH[i]
                    break
            
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Sitio eliminado")
    
    def guardar_datos(self):
        """Guarda los datos en un archivo JSON"""
        try:
            with open('sitios_munich.json', 'w', encoding='utf-8') as f:
                json.dump(SITIOS_MUNICH, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Éxito", "Datos guardados en sitios_munich.json")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")
    
    def exportar_csv(self):
        """Exporta datos a CSV"""
        try:
            df = pd.DataFrame(SITIOS_MUNICH)
            df.to_csv('sitios_munich.csv', index=False, encoding='utf-8-sig')
            messagebox.showinfo("Éxito", "Datos exportados a sitios_munich.csv")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {e}")
    
    def importar_csv(self):
        """Importa datos desde CSV"""
        try:
            df = pd.read_csv('sitios_munich.csv', encoding='utf-8-sig')
            nuevos_sitios = df.to_dict('records')
            
            if messagebox.askyesno("Confirmar", f"¿Importar {len(nuevos_sitios)} sitios?"):
                global SITIOS_MUNICH
                SITIOS_MUNICH = nuevos_sitios
                self.cargar_datos()
                messagebox.showinfo("Éxito", "Datos importados correctamente")
        except FileNotFoundError:
            messagebox.showerror("Error", "No se encontró el archivo sitios_munich.csv")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo importar: {e}")
    
    def generar_mapa(self):
        """Genera el mapa con los datos actuales"""
        try:
            mapa = crear_mapa_recorrido(SITIOS_MUNICH)
            nombre = f"recorrido_munich_2dias_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            mapa.save(nombre)
            webbrowser.open('file://' + os.path.realpath(nombre))
            messagebox.showinfo("Éxito", f"Mapa generado: {nombre}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el mapa: {e}")

# ============================================
# FUNCIÓN PRINCIPAL
# ============================================

def main():
    """Función principal del programa"""
    print("="*70)
    print("🚀 AVIAJE29 - RECORRIDO TURÍSTICO POR MÚNICH EN 2 DÍAS")
    print("👤 Usuario: ajonji2@yahoo.es-ES")
    print("🛡️  Optimizado - Sin errores 403")
    print("="*70)
    
    # Mostrar resumen de sitios
    sitios_dia1 = [s for s in SITIOS_MUNICH if s['dia'] == 1]
    sitios_dia2 = [s for s in SITIOS_MUNICH if s['dia'] == 2]
    
    print(f"\n📊 Resumen de recorrido:")
    print(f"   • Día 1: {len(sitios_dia1)} sitios")
    print(f"   • Día 2: {len(sitios_dia2)} sitios")
    print(f"   • Total: {len(SITIOS_MUNICH)} sitios")
    
    distancia_total_dia1 = sum(
        calcular_distancia(
            (sitios_dia1[i]['lat'], sitios_dia1[i]['lon']),
            (sitios_dia1[i+1]['lat'], sitios_dia1[i+1]['lon'])
        )
        for i in range(len(sitios_dia1) - 1)
    )
    
    distancia_total_dia2 = sum(
        calcular_distancia(
            (sitios_dia2[i]['lat'], sitios_dia2[i]['lon']),
            (sitios_dia2[i+1]['lat'], sitios_dia2[i+1]['lon'])
        )
        for i in range(len(sitios_dia2) - 1)
    )
    
    print(f"   • Distancia Día 1: {distancia_total_dia1:.2f} km")
    print(f"   • Distancia Día 2: {distancia_total_dia2:.2f} km")
    
    # Preguntar si abrir editor o generar mapa directamente
    print("\n" + "="*70)
    print("Opciones:")
    print("  1. Abrir editor de tabla de sitios")
    print("  2. Generar mapa directamente")
    print("  3. Salir")
    
    opcion = input("\nSelecciona una opción (1-3): ").strip()
    
    if opcion == "1":
        # Abrir editor
        root = tk.Tk()
        app = EditorSitios(root)
        root.mainloop()
    elif opcion == "2":
        # Generar mapa
        print("\n🗺️ Generando mapa interactivo...")
        mapa = crear_mapa_recorrido(SITIOS_MUNICH)
        nombre = f"recorrido_munich_2dias_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        mapa.save(nombre)
        print(f"✅ Mapa guardado: {nombre}")
        webbrowser.open('file://' + os.path.realpath(nombre))
    else:
        print("👋 ¡Hasta luego!")

# ============================================
# EJECUCIÓN
# ============================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌")
