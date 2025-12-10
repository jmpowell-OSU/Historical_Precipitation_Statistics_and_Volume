import arcpy
import os

# --- INPUTS ---
input_folder = r"C:\ data download folder"
output_folder = r"C:\ choose an output folder"
texas_border = r"C:\ path to First Clip shapefile (author used TX state bundary, so variables are TX themed)"

# Create output folder if missing
os.makedirs(output_folder, exist_ok=True)

# ArcPy environment
arcpy.env.overwriteOutput = False #Keeps CONUS .tifs unclipped for future use


def process_folder(in_dir, out_dir):
    """
    Clips all rasters in a single folder and writes them to out_dir.
    """
    os.makedirs(out_dir, exist_ok=True)
    arcpy.env.workspace = in_dir

    rasters = arcpy.ListRasters("*", "tif")
    print(f"\n📁 Processing folder: {in_dir}")
    print(f"   Found {len(rasters)} rasters")

    for ras in rasters:
        input_raster = os.path.join(in_dir, ras)
        out_raster = os.path.join(out_dir, f"TX_{ras}")

        print(f"   - Clipping {ras} → {out_raster}")

        arcpy.management.Clip(
            in_raster=input_raster,
            rectangle="#",
            out_raster=out_raster,
            in_template_dataset=texas_border,
            nodata_value="0",
            clipping_geometry="ClippingGeometry",
            maintain_clipping_extent="MAINTAIN_EXTENT"
        )


# ----------------------------------------------------
# MAIN ITERATION THROUGH SUBFOLDERS
# ----------------------------------------------------

for root, dirs, files in os.walk(input_folder):

    # Only process directories that contain rasters
    tif_files = [f for f in files if f.lower().endswith(".tif")]
    if len(tif_files) == 0:
        continue  # skip folders with no rasters

    # Compute relative folder structure after "input_folder"
    rel_path = os.path.relpath(root, input_folder)

    # Build matching output path
    out_path = os.path.join(output_folder, rel_path)

    process_folder(root, out_path)

print("\n✔️ All rasters clipped successfully into monthly folders.")