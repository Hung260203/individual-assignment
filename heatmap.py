# The load_events_from_text function is adapted from the lectures by Yeshwanth Bethi

# A library for picking the event file
# If you do not want to download tkinter or use this, just replace it with the path to the event file
import re
from tkinter.filedialog import askopenfilenames
event_files = askopenfilenames(title="Select Event File")

import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.patches import Rectangle
matplotlib.use('TkAgg')

# Load events files adapted from Yeshwanth lecture
def load_events_from_text(file_path):
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Events file not found: {file_path}")
    
    data = []
    with p.open('r') as f:
        # Strip the first line if it's a header
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('t'):
                continue
            parts = line.split(sep=',')
            if len(parts) != 4:
                continue
            t, x, y, pol = parts
            t = float(t)
            x = int(x)
            y = int(y)
            pol = -1 if int(pol) == 0 else 1
            # Reverse x and y cause the plotting is flipped for some reason
            data.append((y, x, t, pol))
    if not data:
        raise ValueError("No valid events parsed from text file.")
    events_np = np.asarray(data, dtype=np.float64)
    
    rows = 260
    cols = 346
    # sort by time (column 2)
    events_np = events_np[events_np[:, 2].argsort()]
    return events_np, rows, cols

def save_plot(fig, filename, event_type):
    # Search for the frequency in the filename
    match = re.search(r'(\d+)Hz', event_file)

    if match:
        frequency = int(match.group(1))
    else:
        frequency = 80
    base = re.search(r'baseline', filename)
    static = re.search(r'static', filename)
    second = re.search(r'\((2)\)', filename)

        # Save the plot
    output_dir = Path("individual_plots/ROIs")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Create subdirectory based on event type
    if event_type == 1:
        output_dir = output_dir / "ON"
    elif event_type == -1:
        output_dir = output_dir / "OFF"
    else:
        output_dir = output_dir / "BOTH"

    output_dir.mkdir(exist_ok=True) 

    # Save the plot with appropriate name
    if base:
        plt.savefig(output_dir / f"baseline.png")
    elif static:
        plt.savefig(output_dir / f"static.png")
    else:
        if second:
            plt.savefig(output_dir / f"{frequency}Hz(2).png")
        else:
            plt.savefig(output_dir / f"{frequency}Hz.png")
    return

# Loop through each selected event file
for event_file in event_files:
    events, rows, cols = load_events_from_text(event_file)

    # Sort events by timestamp
    events = events[events[:, 2].argsort()]

    # Normalise time to start at 0
    match = re.search(r'(\d+)Hz', event_file)

    if match:
        frequency = int(match.group(1))
    else:
        frequency = 80

    print(f"Number of events at {frequency} Hz:", events.shape[0])

    event_type = -1 # 1 for ON events, -1 for OFF events, 0 for both

    # Zoom in time
    x1, x2 = 86, 100
    y1, y2 = 213, 232
    rows = x2 - x1
    cols = y2 - y1

    focused_events = np.array([
        e for e in events 
        if x1 <= e[0] < x2 and y1 <= e[1] < y2 and e[3] == (event_type if event_type != 0 else e[3])
    ])

    #Normalise
    focused_events[:, 0] -= x1
    focused_events[:, 1] -= y1

    # Create a full heatmap to show where the zoomed region is
    full_heatmap = np.zeros((260, 346))
    for x, y, t, p in events:
        x, y = int(x), int(y)
        if p == event_type or event_type == 0:
            full_heatmap[x, y] += p

    # Plot the full heatmap with the zoomed region highlighted
    plt.figure(figsize=(10, 8))
    plt.title(f"Full Event Heatmap ({frequency} Hz) with Zoomed Region Highlighted")

    plt.imshow(full_heatmap, cmap="viridis")
    plt.colorbar(label="Event Intensity")

    # Draw red rectangle around zoomed region
    rect = Rectangle(
        (y1, x1),           
        y2 - y1,            
        x2 - x1,            
        linewidth=2,
        edgecolor='red',
        facecolor='none'
    )
    plt.gca().add_patch(rect)

    plt.show()
    #save_plot(plt, event_file, event_type)
    plt.close()

    # Accumulate events into heatmap
    heatmap = np.zeros((rows, cols))
    for x, y, t, p in focused_events:
        x, y = int(x), int(y)
        if p == event_type or event_type == 0:
            heatmap[x, y] += p

    # This coordinate is reverse
    hottest_x, hottest_y = np.unravel_index(np.argmax(np.abs(heatmap)), heatmap.shape)
    print("Hottest pixel:", (hottest_x, hottest_y))

    plt.figure(figsize=(10, 8))
    plt.title(f"Event Heatmap at {frequency} Hz for {'ON' if event_type == 1 else 'OFF' if event_type == -1 else 'BOTH'} Events")
    # Plot the heatmap
    plt.imshow(heatmap, cmap="viridis")
    plt.colorbar()
    plt.show()
    #save_plot(plt, event_file, event_type)
    plt.close()

    # --- Draw the zoomed-in heatmap with ROI overlays ---
    plt.figure(figsize=(10, 8))
    plt.title(f"Zoomed Heatmap ({frequency} Hz) — {'ON' if event_type == 1 else 'OFF' if event_type == -1 else 'BOTH'} Events")

    plt.imshow(heatmap, cmap="viridis")
    plt.colorbar(label="Event Intensity")

    # ROI definitions in (row, col) coordinates for Rectangle()
    roi_boxes = [
        # ROI 1: (3,5)–(4,8) minus (3,8)
        {"x": 5-0.5, "y": 3-0.5, "width": 8 - 5 + 1, "height": 4 - 3 + 1, "color": "red", "label": "ROI 1"},
        # ROI 2: (7,2)–(8,6)
        {"x": 2-0.5, "y": 7-0.5, "width": 6 - 2 + 1, "height": 8 - 7 + 1, "color": "orange", "label": "ROI 2"},
        # ROI 3: (7,14)–(8,16)
        {"x": 14-0.5, "y": 7-0.5, "width": 16 - 14 + 1, "height": 8 - 7 + 1, "color": "lime", "label": "ROI 3"},
        # ROI 4: (8,15)–(8,16)
        {"x": 15-0.5, "y": 8-0.5, "width": 16 - 15 + 1, "height": 1, "color": "cyan", "label": "ROI 4"},
    ]

    # Draw rectangles for each ROI
    ax = plt.gca()
    for roi in roi_boxes:
        rect = Rectangle(
            (roi["x"], roi["y"]), 
            roi["width"], 
            roi["height"] if roi["height"] > 0 else 1,  # ensure visible even if single row
            linewidth=2,
            edgecolor=roi["color"],
            facecolor="none",
            label=roi["label"]
        )
        ax.add_patch(rect)

    # Add ROI labels (optional)
    for roi in roi_boxes:
        plt.text(
            roi["x"], roi["y"] - 0.5, roi["label"],
            color=roi["color"], fontsize=10, weight="bold"
        )

    plt.legend(loc="upper right")
    #save_plot(plt, event_file, event_type)
    plt.show()
    plt.close()