import pandas as pd
import geopandas as gpd
import folium
from folium.plugins import MarkerCluster
from haversine import haversine
import requests
from io import BytesIO

# Şarj istasyonları verisini URL'den çekme
geojson_url = "https://data.ibb.gov.tr/dataset/79b0e26e-e923-498b-a675-453382274178/resource/726e9d82-37f7-4142-8fa0-4f70a5530188/download/sarj_istasyonlari.geojson"
response = requests.get(geojson_url)
sarj_gdf = gpd.read_file(BytesIO(response.content))
print("Şarj istasyonları verisi başarıyla yüklendi.")

# Hava verileri CSV'sini okuma
hava_df = pd.read_csv("hava_verileri.csv")
print("Hava verileri başarıyla yüklendi.")

# SO2 satırını filtreleme
so2_row = hava_df[hava_df["Parametre"] == "SO2 (µg m³)"].copy()

# Hava değerlerini istasyon adlarına göre eşleştirme
hava_values = {}
for col in hava_df.columns:
    if "(Deger)" in col:
        istasyon = col.replace(" (Deger)", "").strip()
        so2_val = so2_row[col].iloc[0] if col in so2_row.columns and not so2_row.empty else None
        if pd.notna(so2_val):
            hava_values[istasyon] = {
                "SO2": round(float(so2_val), 2)
            }
print("Hava değerleri istasyonlara göre eşleştirildi.")

# Hava istasyonu koordinatları
hava_istasyon_coords = {
    "Aksaray": (41.0106, 28.9402), "Alibeykoy": (41.0779, 28.9409), "Arnavutkoy": (41.1847, 28.7402),
    "Avcilar": (40.9790, 28.7229), "Bagcilar": (41.0390, 28.8567), "Basaksehir": (41.0945, 28.8026),
    "Besiktas": (41.0438, 29.0094), "Buyukada": (40.8694, 29.1202), "Catladikapi": (41.0053, 28.9768),
    "Esenler": (41.0451, 28.8881), "Esenyurt": (41.0343, 28.6787), "Goztepe": (40.9676, 29.0705),
    "Kadikoy": (40.9917, 29.0276), "Kagithane 1": (41.0787, 28.9800), "Kagithane 2": (41.0790, 28.9860),
    "Kandilli 1": (41.0731, 29.0574), "Kandilli 2": (41.0751, 29.0554), "Kartal": (40.8997, 29.1776),
    "Kumkoy": (41.2804, 28.5239), "Maslak": (41.1096, 29.0204), "Mecidiyekoy": (41.0704, 28.9870),
    "Sancaktepe": (40.9922, 29.2319), "Sariyer": (41.1651, 29.0492), "Selimiye": (41.0031, 29.0149),
    "Silivri": (41.0735, 28.2474), "Sultanbeyli": (40.9602, 29.2667), "Sultangazi 1": (41.0928, 28.8688),
    "Sultangazi 2": (41.0950, 28.8750), "Sultangazi 3": (41.0967, 28.8692), "Sultangazi 4": (41.0978, 28.8711),
    "Sile": (41.1761, 29.6144), "Sirinevler": (40.9957, 28.8506), "Tuzla": (40.8613, 29.3102),
    "Umraniye 1": (41.0161, 29.1244), "Umraniye 2": (41.0182, 29.1301), "Uskudar 1": (41.0245, 29.0346),
    "Uskudar 2": (41.0266, 29.0360), "Yenibosna": (40.9992, 28.8458)
}
print("Hava istasyonu koordinatları tanımlandı.")

# İstanbul haritası ve marker cluster başlat
istanbul_map = folium.Map(location=[41.0082, 28.9784], zoom_start=11)
marker_cluster = MarkerCluster().add_to(istanbul_map)
print("Harita nesnesi oluşturuldu.")

# Şarj istasyonlarını haritaya ekle
for _, row in sarj_gdf.iterrows():
    if row.geometry is None:
        continue

    sarj_koordinat = (row.geometry.y, row.geometry.x)

    yakin_istasyon = None
    min_mesafe = float("inf")
    for isim, koordinat in hava_istasyon_coords.items():
        mesafe = haversine(sarj_koordinat, koordinat)
        if mesafe < min_mesafe:
            min_mesafe = mesafe
            yakin_istasyon = isim

    hava_bilgisi = hava_values.get(yakin_istasyon, {})
    so2 = hava_bilgisi.get("SO2", "veri yok")

    istasyon_adi = row.get('AD', 'Bilinmiyor')
    adres = row.get('ADRES', 'Yok')

    popup_html = f"""  
    <b>Şarj İstasyonu:</b> {istasyon_adi}<br>
    <b>Adres:</b> {adres}<br>
    <b>En Yakın Hava Noktası:</b> {yakin_istasyon} ({round(min_mesafe, 2)} km)<br>
    <b>SO₂:</b> {so2} µg/m³<br>
    """

    folium.Marker(
        location=sarj_koordinat,
        popup=folium.Popup(popup_html, max_width=300),
        icon=folium.Icon(color="pink", icon="flash", prefix="fa")
    ).add_to(marker_cluster)

print("Şarj istasyonları haritaya eklendi.")

#---
import re

# Hava istasyonlarının koordinatları
semt_coords = {
    "Aksaray": [41.0106, 28.9402],
    "Alibeykoy": [41.0779, 28.9409],
    "Arnavutkoy": [41.1847, 28.7402],
    "Avcilar": [40.9790, 28.7229],
    "Bagcilar": [41.0390, 28.8567],
    "Basaksehir": [41.0945, 28.8026],
    "Besiktas": [41.0438, 29.0094],
    "Buyukada": [40.8694, 29.1202],
    "Catladikapi": [41.0053, 28.9768],
    "Esenler": [41.0451, 28.8881],
    "Esenyurt": [41.0343, 28.6787],
    "Goztepe": [40.9676, 29.0705],
    "Kadikoy": [40.9917, 29.0276],
    "Kagithane 1": [41.0787, 28.9800],
    "Kagithane 2": [41.0790, 28.9860],
    "Kandilli 1": [41.0731, 29.0574],
    "Kandilli 2": [41.0751, 29.0554],
    "Kartal": [40.8997, 29.1776],
    "Kumkoy": [41.2804, 28.5239],
    "Maslak": [41.1096, 29.0204],
    "Mecidiyekoy": [41.0704, 28.9870],
    "Sancaktepe": [40.9922, 29.2319],
    "Sariyer": [41.1651, 29.0492],
    "Selimiye": [41.0031, 29.0149],
    "Silivri": [41.0735, 28.2474],
    "Sultanbeyli": [40.9602, 29.2667],
    "Sultangazi 1": [41.0928, 28.8688],
    "Sultangazi 2": [41.0950, 28.8750],
    "Sultangazi 3": [41.0967, 28.8692],
    "Sultangazi 4": [41.0978, 28.8711],
    "Sile": [41.1761, 29.6144],
    "Sirinevler": [40.9957, 28.8506],
    "Tuzla": [40.8613, 29.3102],
    "Umraniye 1": [41.0161, 29.1244],
    "Umraniye 2": [41.0182, 29.1301],
    "Uskudar 1": [41.0245, 29.0346],
    "Uskudar 2": [41.0266, 29.0360],
    "Yenibosna": [40.9992, 28.8458]
}

# HTML içeriğini oku
with open("harita.html", "r", encoding="utf-8") as f:
    html_content = f.read()

# Folium harita değişken adını bul (örneğin map_abc123456 gibi)
match = re.search(r"var (map_[a-f0-9]+) = L\.map", html_content)
if match:
    map_var = match.group(1)

    # <option> HTML elemanlarını oluştur
    select_options = ''.join([f'<option value="{s}">{s}</option>' for s in semt_coords])

    # JavaScript + HTML kutusu
    js_code = f"""
<script>
var map = window.{map_var};
var semtCoords = {{
{',\\n'.join([f'  "{k}": [{v[0]}, {v[1]}]' for k, v in semt_coords.items()])}
}};

function zoomToDistrict() {{
  var selected = document.getElementById("districtSelect").value;
  if (!selected || !semtCoords[selected]) return;
  var coords = semtCoords[selected];
  map.setView(coords, 13);
  L.marker(coords).addTo(map).bindPopup("<b>" + selected + "</b>").openPopup();
}}
</script>

<!-- Sağ üstte semt seçme kutusu -->
<div id="filter" style="z-index: 9999; position: absolute; top: 10px; right: 10px;
    background: white; padding: 10px; border-radius: 8px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.3);">
  <label for="districtSelect"><b>Semt Seçin:</b></label><br>
  <select id="districtSelect" onchange="zoomToDistrict()">
    <option value="">-- Seçin --</option>
    {select_options}
  </select>
</div>
"""

    # </body> etiketi öncesine JavaScript kodunu göm
    html_content = html_content.replace("</body>", js_code + "\n</body>")

    # Yeni HTML dosyasını kaydet
    with open("harita.html", "w", encoding="utf-8") as f:
        f.write(html_content)

    print("Semt filtre kutusu harita.html dosyasına başarıyla eklendi.")
else:
    print("Harita değişkeni bulunamadı.")


# Haritayı kaydet
istanbul_map.save("harita.html")
print("Harita başarıyla oluşturuldu: harita.html")

