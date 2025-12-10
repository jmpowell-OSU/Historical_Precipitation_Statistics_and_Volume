import os
import requests
from bs4 import BeautifulSoup
import zipfile
import shutil

BASE_URL = "https://data.prism.oregonstate.edu/time_series/us/an/800m/ppt/monthly/"
START_YEAR = <Input start year> #YYYY format, as early at 1895
END_YEAR = <Input end year> #YYYY format, as late as 2024 for full year

OUTPUT_DIR = "C:\\ SET OUTPUT FOLDER"

# Create folder structure
MONTH_DIRS = [f"{OUTPUT_DIR}/monthly/{str(m).zfill(2)}" for m in range(1, 13)]
for d in MONTH_DIRS:
    os.makedirs(d, exist_ok=True)

ANNUAL_DIR = f"{OUTPUT_DIR}/annual"
os.makedirs(ANNUAL_DIR, exist_ok=True)

def list_files(url):
    """Get all filenames in a prism directory listing."""
    resp = requests.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    files = []

    for link in soup.find_all("a"):
        href = link.get("href")
        if href and href.endswith(".zip"):
            files.append(href)

    return files

def download_file(url, out_path):
    """Download a file if it does not already exist."""
    if os.path.exists(out_path):
        print(f"Already exists: {out_path}")
        return

    print(f"Downloading {url} → {out_path}")
    r = requests.get(url, stream=True)
    r.raise_for_status()
    with open(out_path, "wb") as f:
        shutil.copyfileobj(r.raw, f)

def unzip_and_clean(zip_path, dest_dir):
    """Unzip file and delete everything except .tif files."""
    print(f"Unzipping {zip_path}")

    # Extract ZIP
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(dest_dir)

    # Delete non-.tif files in extracted content
    for root, dirs, files in os.walk(dest_dir):
        for file in files:
            # EXTREMELY IMPORTANT:
            # Only touch extracted files, NOT the ZIP itself
            full_path = os.path.join(root, file)

            if full_path == os.path.abspath(zip_path):
                # Never delete the ZIP prematurely
                continue

            if not file.lower().endswith(".tif"):
                try:
                    os.remove(full_path)
                except Exception as e:
                    print(f"Could not delete {full_path}: {e}")

    # Try deleting the ZIP at the end
    try:
        os.remove(zip_path)
    except FileNotFoundError:
        print(f"Warning: ZIP file already deleted: {zip_path}")
    except Exception as e:
        print(f"Error deleting ZIP: {zip_path}: {e}")

def main():
    for year in range(START_YEAR, END_YEAR + 1):
        year_url = f"{BASE_URL}{year}/"
        print(f"\n🔎 Checking {year_url}")

        try:
            files = list_files(year_url)
        except Exception as e:
            print(f"Failed to read directory for {year}: {e}")
            continue

        for fname in files:
            full_url = f"{year_url}{fname}"

            # monthly files look like: prism_ppt_us_30s_YYYYMM.zip
            # annual: prism_ppt_us_30s_YYYY.zip
            if fname.endswith(".zip"):
                if len(fname.split("_")[-1].replace(".zip","")) == 6:
                    # monthly
                    yyyymm = fname.split("_")[-1].replace(".zip","")
                    month = yyyymm[4:6]

                    out_folder = f"{OUTPUT_DIR}/monthly/{month}"
                    os.makedirs(out_folder, exist_ok=True)
                    out_path = os.path.join(out_folder, fname)

                else:
                    # annual
                    out_path = os.path.join(ANNUAL_DIR, fname)

                download_file(full_url, out_path)
                unzip_and_clean(out_path, os.path.dirname(out_path))

    print("\n✅ All downloads and extractions complete.")

if __name__ == "__main__":
    main()

