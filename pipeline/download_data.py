import urllib.request
import zipfile
from pipeline import config

MOSAIC_URL = "https://planetarymaps.usgs.gov/mosaic/Mars_Viking_MDIM21_Mosaic_global_232m.tif"
GEOLOGY_ZIP_URL = "https://pubs.usgs.gov/sim/3292/downloads/sim3292_database.zip"


def main():
    opener = urllib.request.build_opener()
    opener.addheaders = [("User-Agent", "Mozilla/5.0")]
    urllib.request.install_opener(opener)

    config.MOSAIC_PATH.parent.mkdir(parents=True, exist_ok=True)

    #Image Mosaic
    if not config.MOSAIC_PATH.exists():
        print("Downloading mosaic (about 4 GB)...")
        urllib.request.urlretrieve(MOSAIC_URL, config.MOSAIC_PATH)

    #Geologic map, unzip the specific bit we need 
    if not config.GEOLOGY_PATH.exists():
        zip_path = config.MOSAIC_PATH.parent / "sim3292_database.zip"
        print("Downloading geologic map (about 800 MB)...")
        urllib.request.urlretrieve(GEOLOGY_ZIP_URL, zip_path)

        config.GEOLOGY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path) as z:
            for name in z.namelist():
                if "Shapefiles/SIM3292_Global_Geology." in name:
                    out = config.GEOLOGY_PATH.parent / name.split("/")[-1]
                    out.write_bytes(z.read(name))

    print("Done")


if __name__ == "__main__":
    main()