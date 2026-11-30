import geopandas as gpd
import pandas as pd
import rasterio

from pipeline import config
from pipeline.labels import make_grid, label_tiles
from pipeline.image_tiles import crop_tile, save_tile


def main():
    for path in [config.GEOLOGY_PATH, config.MOSAIC_PATH]:
        if not path.exists():
            print(f"Missing: {path}")
            print("Run: python -m pipeline.download_data, or message Noah for help")
            return
    
    #label tiles
    print("Labeling tiles...")
    geology = gpd.read_file(config.GEOLOGY_PATH)
    grid = make_grid(geology.crs)
    labeled = label_tiles(grid, geology)

    #cut the image for each labelled tile
    print("Cutting images...")
    mosaic = rasterio.open(config.MOSAIC_PATH)
    rows = []
    for i, tile in labeled.iterrows():
        if i % 1000 == 0:
            print(f"{i} / {len(labeled)}")

        arr = crop_tile(mosaic, tile["lat_min"], tile["lon_min"])
        if (arr == 0).mean() > config.MAX_BLANK:
            continue

        path = save_tile(arr, tile["tile_id"])
        rows.append({
            "tile_id": tile["tile_id"],
            "filename": path.name,
            "center_lat": tile["center_lat"],
            "center_lon": tile["center_lon"],
            "period": tile["period"],
            "purity": tile["purity"],
        })

    #write the csv
    config.LABELS_PATH.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(config.LABELS_PATH, index=False)
    print(f"Done: saved {len(rows)} tiles")


if __name__ == "__main__":
    main()