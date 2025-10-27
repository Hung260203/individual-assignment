# Event-Based Interferometry for Acoustic Signal Reconstruction and Vibration Amplitude
## Scripts
This repository has the Python scripts used to analyse the data coollected for the Event-based Interferometry for Acoustic Imaging and Signal Reconstruction project.
All of the scripts in the repository follows these common initial processing steps:
1. Load the event data files.
2. A function to save the generated plots as a png file.
3. Filter the data by the event polarities with either ON, OFF, or BOTH types of event.

The scripts for the individual project is focused only on the 90Hz(2) frequency file. 
The individual script functionality is as follow:
- amplitude_analysis.py: Stack all events into one temporal bin, plot the dirac impulses and exponential time surface
- frequency_analysis.py: Stack all events into one temporal bin, normalise the accumulated signal, then apply FFT on the normalised signal
- heatmap.py: Produce the heatmap highlighting the regions of interest
- preprocessing.py: Draw heatmaps of the ROIs, stack all events into one temporal bin, plot the dirac impulses and the accumulated events signal

## Data
The data is following link: https://studentuwsedu-my.sharepoint.com/:f:/g/personal/20599616_student_westernsydney_edu_au/EoQLunsXG4VNp3fumEM0NRABhCZolOas3k1rSoWsDaszWA?e=6VW0Nf
