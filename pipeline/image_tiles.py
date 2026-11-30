from rasterio.windows import Window
from PIL import Image
from pipeline import config


def crop_tile(mosaic, lat_min, lon_min):
    size = int(config.TILE_DEG * config.PXLS_PER_DEG)

    top_lat = lat_min + config.TILE_DEG
    col = int((lon_min + 180) * config.PXLS_PER_DEG)
    row = int((90 - top_lat) * config.PXLS_PER_DEG)

    window = Window(col, row, size, size)
    return mosaic.read(1, window=window)


def save_tile(array, tile_id):
    config.TILES_DIR.mkdir(parents=True, exist_ok=True)
    path = config.TILES_DIR / f"{tile_id}.png"
    Image.fromarray(array).save(path)
    return path