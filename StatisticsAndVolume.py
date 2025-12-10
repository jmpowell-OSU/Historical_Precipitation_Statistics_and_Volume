import arcpy
import os
import csv
import numpy as np

# -------------------------------------------------------------------------
# USER INPUTS
# -------------------------------------------------------------------------

# Parent folder containing:
#   annual/
#   monthly/01/, 02/, ... 12/
input_raster_folder = r"C:\ output folder from ClipBoundary.py"

clip_shapefile = r"C:\ path to regional shapefile WITHIN previous clipped extent (author used Hill Country of Central Texas)"

# Clipped raster outputs parent
output_clipras_folder = r"C:\ choose an output folder for clipped rasters"

# Output parent folder—subfolders will be created inside it
output_statistics_folder = r"Choose an output location for statistics csv files"


arcpy.env.overwriteOutput = False #Keeps Greater-region .tifs unclipped for future use

# -------------------------------------------------------------------------
# Projection
# -------------------------------------------------------------------------
projected_cs = arcpy.SpatialReference(6580)

arcpy.CheckOutExtension("Spatial")


# -------------------------------------------------------------------------
# HELPER: process a single folder of rasters (month or annual)
# -------------------------------------------------------------------------
def process_raster_folder(in_folder, out_stats_folder, out_clip_folder):
   
    os.makedirs(out_stats_folder, exist_ok=True)
    os.makedirs(out_clip_folder, exist_ok=True)

    arcpy.env.workspace = in_folder
    rasters = arcpy.ListRasters("*.tif")

    if not rasters:
        print(f"   No rasters found in {in_folder}, skipping.")
        return

    print(f"\n📁 Processing folder: {in_folder}")
    print(f"   Found {len(rasters)} rasters")

    raw_stats = []
    clip_stats = []

    for ras in rasters:
        in_ras = os.path.join(in_folder, ras)
        base_name = os.path.splitext(ras)[0]

        print(f"   → Processing raster: {ras}")
     # ---------------------------------------------------------------
        # 1. ORIGINAL RASTER STATS
        # ---------------------------------------------------------------
        r = arcpy.Raster(in_ras)
        raw_stats.append([
            base_name,
            r.minimum, r.maximum, r.mean, r.median
        ])

        # ---------------------------------------------------------------
        # 2. CLIP RASTER
        # ---------------------------------------------------------------
        clipped_path = os.path.join(out_clip_folder, f"{base_name}_clipped.tif")

        arcpy.management.Clip(
            in_ras, "#", clipped_path,
            clip_shapefile, "",
            "ClippingGeometry",
            "MAINTAIN_EXTENT"
        )

        # ---------------------------------------------------------------
        # 3. PROJECT CLIPPED RASTER
        # ---------------------------------------------------------------
        projected_path = os.path.join(out_clip_folder, f"{base_name}_clipped_proj.tif")

        arcpy.management.ProjectRaster(
            clipped_path,
            projected_path,
            projected_cs,
            resampling_type="BILINEAR"
        )

        # ---------------------------------------------------------------
        # 4. STATS FOR PROJECTED RASTER
        # ---------------------------------------------------------------
        pr = arcpy.Raster(projected_path)

        arr = arcpy.RasterToNumPyArray(pr, nodata_to_value=np.nan)
        valid = arr[~np.isnan(arr)]
        cell_area = pr.meanCellHeight * pr.meanCellWidth
        volume = float(valid.sum() * cell_area / 1000)

        clip_stats.append([
            base_name,
            pr.minimum, pr.maximum, pr.mean, pr.median, volume
        ])

    # ---------------------------------------------------------------
    # WRITE MASTER CSVs
    # ---------------------------------------------------------------
    raw_csv = os.path.join(out_stats_folder, "raw_stats_master.csv")
    clipped_csv = os.path.join(out_stats_folder, "clipped_stats_master.csv")

    with open(raw_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Raster", "Minimum", "Maximum", "Mean", "Median"])
        w.writerows(raw_stats)

    with open(clipped_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Raster", "Minimum", "Maximum", "Mean", "Median", "Volume"])
        w.writerows(clip_stats)

    print(f"   ✔ Master stats written to: {raw_csv}")
    print(f"   ✔ Master clipped stats written to: {clipped_csv}")


# -------------------------------------------------------------------------
# MAIN LOOP — search recursively through folder tree
# -------------------------------------------------------------------------

for root, dirs, files in os.walk(input_raster_folder):

    # Only process folders that contain at least one .tif
    tif_list = [f for f in files if f.lower().endswith(".tif")]

    if not tif_list:
        continue  # skip folders with no rasters

    # Determine relative path (e.g. "monthly/01" or "annual")
    rel_path = os.path.relpath(root, input_raster_folder)

    # Build parallel output paths
    out_stats = os.path.join(output_statistics_folder, rel_path)
    out_clip = os.path.join(output_clipras_folder, rel_path)

    print("\n===================================================")
    print(f"Processing folder: {rel_path}")
    print("===================================================")

    # Process this folder
    process_raster_folder(root, out_stats, out_clip)

print("\n🎉 All folders processed successfully!")
