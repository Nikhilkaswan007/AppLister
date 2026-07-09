# AppLister

A lightweight, native Windows desktop application to audit, search, and export installed applications and directories. 

## Features
- **Zero External Dependencies**: Built using Python's standard `tkinter` library. Requires only a standard Python installation to run.
- **Dynamic Context**: Automatically scans the folders inside whichever directory the utility is executed in (useful for backup tracking!).
- **Fast Registry Scan**: Scans 32-bit and 64-bit windows registry paths for all installed software.
- **Search & Filter**: Real-time filtering as you type.
- **Clean Export**: Generates a clean text report (`installed_apps.txt`) listing your directories, standard applications, and Microsoft winget packages.

## How to Run
1. Simply double-click **`run.bat`** to launch the GUI window.
2. Enter keywords in the search bar at the top to filter results in real-time.
3. Click the **Export List** button to save a text file report (`installed_apps.txt`) of your applications.

## Requirements
- Windows OS
- Python 3.x installed on the system path.
