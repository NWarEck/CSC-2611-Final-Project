import geopandas as gpd
import numpy as np
from shapely.geometry import box
from pipeline import config
import pandas as pd

def make_grid(crs):
    rows = []
    for lat in np.arange(config.LAT_MIN, config.LAT_MAX, config.TILE_DEG):
        for lon in np.arange(config.LON_MIN, config.LON_MAX, config.TILE_DEG):
            rows.append({
                "tile_id": f"{lat}_{lon}",
                "lat_min": lat,
                "lon_min": lon,
                "center_lat": lat + config.TILE_DEG / 2,
                "center_lon": lon + config.TILE_DEG / 2,
                "geometry": box(lon, lat, lon + config.TILE_DEG, lat + config.TILE_DEG),
            })
    return gpd.GeoDataFrame(rows, crs=crs)

def unit_to_period(code):
    if(code[0].islower()):
        code = code[1:]

    if not (code[0].isupper() and code[1].isupper()):
        if(code[0] == "A"):
            return "Amazonian"
        if(code[0]== "N"):
            return "Noachian"
        if(code[0] == "H"):
            return "Hesperian"
        else:
            return "Unknown"
    
    return "Mixed"


def label_tiles(grid, geology):
    geology = geology.copy()
    geology["period"] = geology["Unit"].apply(unit_to_period)
    geology = geology[geology["period"].isin(config.PERIODS)]
    geology["geometry"] = geology.simplify(0.01)

    pieces = gpd.overlay(grid, geology[["period", "geometry"]], how="intersection")
    pieces["area"] = pieces.geometry.area

    results = []
    for tile_id, tile_pieces in pieces.groupby("tile_id"):
        area_by_period = tile_pieces.groupby("period")["area"].sum()
        winner = area_by_period.idxmax()
        purity = area_by_period[winner] / (config.TILE_DEG ** 2)
        results.append({"tile_id": tile_id, "period": winner, "purity": purity})

    labels = pd.DataFrame(results)
    return grid.merge(labels, on="tile_id")