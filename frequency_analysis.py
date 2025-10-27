# The load_events function is adapted from the lectures by Yeshwanth Bethi

import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import tkinter as tk
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset
import re

# Choose the file for analysis
from tkinter.filedialog import askopenfilenames, askopenfilename
#event_file = askopenfilename(title="Select Event File")
event_file = "d:/Western_Sydney/COMP6002_Neuromorphic_Sensing/recordings/90Hz(2).csv"

# Load events from CSV
def load_events(file_path):
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Events file not found: {file_path}")
    
    data = []
    with p.open('r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('t'):
                continue
            parts = line.split(',')
            if len(parts) != 4:
                continue
            t, x, y, pol = parts
            t = float(t)
            x = int(x)
            y = int(y)
            pol = -1 if int(pol) == 0 else 1   # 1 = ON, -1 = OFF
            data.append((y, x, t, pol))
    events_np = np.array(data, dtype=np.float64)
    events_np = events_np[events_np[:, 2].argsort()]  # Sort by time
    return events_np

# Function to save the plot with appropriate filename
def save_plot(fig, filename, event_type, zoom=False):
    match = re.search(r'(\d+)Hz', filename)

    if match:
        frequency = int(match.group(1))
    else:
        frequency = 80
    # Search for the frequency in the filename
    base = re.search(r'baseline', filename)
    static = re.search(r'static', filename)
    second = re.search(r'\((2)\)', filename)

        # Save the plot
    output_dir = Path("individual_plots/fft")
    if zoom:
        output_dir = output_dir / "zoomed"
        
    output_dir.mkdir(parents=True, exist_ok=True)

    if event_type == 1:
        output_dir = output_dir / "ON"
    elif event_type == -1:
        output_dir = output_dir / "OFF"
    else:
        output_dir = output_dir / "BOTH"

    output_dir.mkdir(exist_ok=True) 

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


events = load_events(event_file)

# Normalise time to start at 0
events[:, 2] -= events[:, 2].min()
match = re.search(r'(\d+)Hz', event_file)

if match:
    frequency = int(match.group(1))
else:
    frequency = 80

print(f"Number of events at {frequency} Hz:", events.shape[0])

# Zoom in time
x1, x2 = 86, 100
y1, y2 = 213, 232
rows = x2 - x1
cols = y2 - y1

focused_events = np.array([
    e for e in events 
    if x1 <= e[0] < x2 and y1 <= e[1] < y2 and e[2] <= 6000000
])

# Normalise x, y, time
focused_events[:, 0] -= x1
focused_events[:, 1] -= y1

# Define four regions of interest
# Region 1
# 7 pixels: 2x4 window with coordinates (3,5) to (4,8) but minus pixel (3,8)
roi1 = np.array([
    e for e in focused_events 
    if (e[0] == 3 and 5 <= e[1] <= 7) or (e[0] == 4 and 5 <= e[1] <= 8)
])

# Region 2
# 10 pixels: 2x5 window with (7,2) to (8,6)
roi2 = np.array([
    e for e in focused_events
    if 7 <= e[0] <= 8 and 2 <= e[1] <= 6
])

# Region 3
# 6 pixels: 2x3 window with (7,14) to (8,16)
roi3 = np.array([
    e for e in focused_events
    if 7 <= e[0] <= 8 and 14 <= e[1] <= 16
])

# Region 4
# 2 pixels: (8, 15) and (8, 16)
roi4 = np.array([
    e for e in focused_events
    if e[0] == 8 and 15 <= e[1] <= 16
])

rois = [roi1, roi2, roi3, roi4]
event_type = 0 # 1 for ON events, -1 for OFF events, 0 for both

for i, roi in enumerate(rois, start=1):
    # Determine ROI bounds
    x_min, x_max = int(roi[:, 0].min()), int(roi[:, 0].max())
    y_min, y_max = int(roi[:, 1].min()), int(roi[:, 1].max())
    rows = x_max - x_min + 1
    cols = y_max - y_min + 1

    # Print ROI shape for comparisons
    print(roi.shape)

    # Normalise ROI coordinates to start at (0,0)
    roi[:, 0] -= x_min
    roi[:, 1] -= y_min

    # Frame stacking 
    bin_size = int(200000)
    frame_stack = np.zeros(bin_size)

    # Accumulating all of the events of different bins into one
    for x, y, t, p in roi:
        if p == event_type or event_type == 0:
            frame_stack[int(t) % bin_size] += p

    # Accumulate the events for signal reconstruction
    accumulated_events = np.cumsum(frame_stack)

    # Plot the accumulated events
    plt.plot(accumulated_events, label=f"{frequency} Hz")
    plt.xlabel("Time (us)")
    plt.ylabel("Accumulated signal in ROI")
    plt.title(f"Accumulated for {frequency} Hz in ROI")
    #save_plot(plt, event_file, event_type)
    plt.show()
    plt.close()

    # Normalise the accumulated signal
    norm_signal = np.zeros(len(accumulated_events))
    window_size = 11111
    for start in range(0, len(accumulated_events), window_size):
        end = min(start + window_size, len(accumulated_events))
        window = accumulated_events[start:end]
        norm_signal[start:end] = (window - np.min(window)) / (np.max(window) - np.min(window) + 1e-10)
        norm_signal[start:end] -= np.mean(norm_signal[start:end])
    
    # Plot the normalised signal
    plt.plot(norm_signal, label=f"{frequency} Hz")
    plt.xlabel("Time (us)")
    plt.ylabel("Accumulated signal in ROI")
    plt.title(f"Accumulated for {frequency} Hz in ROI")
    plt.show()
    plt.close()

    # Now let's try FFT on the normalised signal
    fft_values = np.fft.fft(norm_signal)
    fft_freq = np.fft.fftfreq(len(norm_signal), d=1e-6)
    fft_magnitude = np.abs(fft_values)
    print(f"The dominant frequency in ROI {i} is {fft_freq[np.argmax(fft_magnitude[:len(fft_magnitude)//2])]} Hz with magnitude {np.max(fft_magnitude[:len(fft_magnitude)//2])}")
    # Plot the FFT magnitude spectrum only to the first 500 values
    plt.plot(fft_freq[:200], fft_magnitude[:200])
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude")
    plt.title(f"FFT of Accumulated Events for {(bin_size)} us in ROI")
    save_plot(plt, event_file, event_type)
    plt.show()
    plt.close()

    # Only do the first ROI for speed
    break