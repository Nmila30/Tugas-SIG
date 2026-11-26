import json
import urllib.request
from django.shortcuts import render

BMKG_URLS = [
    "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json",
    "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json",
]


def _ambil_json_bmkg():
    last_err = None
    for url in BMKG_URLS:
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/131.0.0.0 Safari/537.36"
                    ),
                    "Accept": "application/json,text/plain,*/*",
                    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8",
                    "Referer": "https://www.bmkg.go.id/",
                },
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            raw_gempa = data.get("Infogempa", {}).get("gempa", [])
            if isinstance(raw_gempa, dict):
                return [raw_gempa]
            if isinstance(raw_gempa, list) and raw_gempa:
                return raw_gempa[:15]
        except Exception as e:
            last_err = e
    raise last_err


def gempaterkini(request):
    gempa_list = []
    error_msg = None

    try:
        items = _ambil_json_bmkg()
        for idx, g in enumerate(items, start=1):
            lintang_str = g.get("Lintang", "")
            bujur_str = g.get("Bujur", "")

            lat = float(lintang_str.split()[0])
            if "LS" in lintang_str.upper():
                lat = -abs(lat)

            lon = float(bujur_str.split()[0])
            if "BB" in bujur_str.upper():
                lon = -abs(lon)

            kedalaman_str = g.get("Kedalaman", "0 km")
            try:
                kedalaman_km = float(kedalaman_str.split()[0])
            except ValueError:
                kedalaman_km = 0.0

            try:
                mag = float(g.get("Magnitude", 0))
            except ValueError:
                mag = 0.0

            gempa_list.append({
                "no": idx,
                "tanggal": g.get("Tanggal", ""),
                "jam": g.get("Jam", ""),
                "datetime": g.get("DateTime", ""),
                "magnitude": mag,
                "kedalaman": kedalaman_str,
                "kedalaman_km": kedalaman_km,
                "wilayah": g.get("Wilayah", ""),
                "potensi": g.get("Potensi", ""),
                "lintang": lintang_str,
                "bujur": bujur_str,
                "lat": lat,
                "lon": lon,
            })
    except Exception as e:
        error_msg = f"Gagal memuat data BMKG: {e}"

    context = {
        "gempa_list": gempa_list,
        "gempa_json": json.dumps(gempa_list),
        "error_msg": error_msg,
    }
    return render(request, "gempabumi/gempaterkini.html", context)