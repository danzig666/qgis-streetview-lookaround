# Street View & Look Around for QGIS

Open **Google Street View** or **Apple Look Around** from any point on the QGIS map. Click to open the nearest panorama, or **click and drag to set the viewing direction**. While a tool is active, the coverage map for that service is shown, so you can see where panoramas exist.

Works with **QGIS 3.28+ and QGIS 4** (Qt5 and Qt6).

![Google Street View coverage with a drag to set the viewing direction](docs/screenshots/google-drag-direction.jpg)

## Features

- **Two toolbar buttons, nothing else:** Google Street View and Apple Look Around.

  ![Toolbar](docs/screenshots/toolbar.png)

- **Click or drag:** a click opens the panorama nearest to the point. Dragging from the point opens it looking in the drag direction, and the bearing is shown in the status bar while you drag.
- **Coverage while the tool is active:** pressing a button adds that service's coverage layer. Choosing any other map tool removes it again.
  - **Google:** Street View lines, as on Google Maps.
  - **Apple:** worldwide Look Around coverage as vector tiles. **Green** lines show car coverage and **purple** lines show trekker (on foot) coverage. When zoomed out, an overview layer is shown instead.
- **Opens in a clean browser window:** by default a tab-less Microsoft Edge or Google Chrome app window, or your default browser.
- **Apple Look Around on every platform:** it opens in the open-source [lookmap](https://github.com/sk-zk/lookaround-map) viewer, which goes straight into the panorama in any browser, with no Mac needed.

| Apple Look Around coverage (green: car, purple: on foot) | Apple coverage overview |
|---|---|
| ![Apple Look Around coverage](docs/screenshots/apple-coverage.jpg) | ![Apple coverage overview](docs/screenshots/apple-coverage-overview.jpg) |

| Google Street View coverage overview | Plugins menu |
|---|---|
| ![Google coverage overview](docs/screenshots/google-coverage-overview.jpg) | ![Plugins menu](docs/screenshots/plugins-menu.png) |

## Installation

1. Download `streetview_lookaround.zip` from the [latest release](../../releases/latest).
2. In QGIS: **Plugins → Manage and Install Plugins… → Install from ZIP**, then choose the file.
3. Make sure **Street View & Look Around** is ticked in the Installed tab.

## Usage

| Action | Result |
|---|---|
| Press the **G** or **A** button | The tool is active and the coverage layer is shown |
| Click on the map | Opens the nearest panorama |
| Click and drag | Opens the panorama looking in the drag direction |
| Esc or right-click while dragging | Cancels the drag |
| Esc, or choose another map tool | Leaves the tool and removes the coverage layer |

## Settings

Open **Plugins → Street View & Look Around → Settings…**

![Settings](docs/screenshots/settings.png)

| Setting | Default |
|---|---|
| Open views in | Browser app window (Edge/Chrome, no tabs). Alternatively, your default web browser |
| Apple viewer | lookmap (opens the panorama directly). Alternatively, Apple Maps on the web |
| Camera pitch | 0° |
| Google field of view | 90° |
| Keep the tool active after a pick | on |
| Mark the picked position and direction on the map | on |

## Data sources and limitations

Neither Google nor Apple offers an official free API for this, so the plugin uses public but **unofficial** endpoints. They may change or stop working at any time.

| What | Source |
|---|---|
| Google coverage | `mts2.google.com/mapslt?lyrs=svv…` raster tiles |
| Apple coverage, zoomed in (z8–14) | `boskop.skzk.dev/vector/{z}/{x}/{y}/` vector tiles, layer `panos` (`coverage_type` 2 = car, 3 = trekker) |
| Apple coverage, zoomed out (z3–7) | `boskop.skzk.dev/raster/{z}/{x}/{y}/` raster tiles |
| Google viewer | `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=…&heading=…` |
| Apple viewer | `https://lookmap.skzk.dev/#c=…&p=lat/lon&a=heading/pitch` |

The Apple coverage data and viewer come from [sk-zk/lookaround-map](https://github.com/sk-zk/lookaround-map). Please use them considerately.

## Credits

- **[StreetView](https://github.com/saccon/streetview-plugin)** by Saccon Fabio (GPL-2.0-or-later): the original plugin and its drag-to-set-direction interaction. This plugin is derived from it, and also includes the improvements from its open pull requests: the Google coverage layer by Thorsten Dunker, `qgis.PyQt` imports, and removal of an unused import.
- **[Look Around](https://github.com/KSSteinbach/Look-Around)** by Karl Stephan Steinbach (MIT): the idea of adding Apple Look Around with the lookmap viewer.
- **[lookaround-map](https://github.com/sk-zk/lookaround-map)** by sk-zk: Apple Look Around coverage tiles and the web viewer.
- Map data in the screenshots © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.

## License

[GNU General Public License v2.0 or later](LICENSE).
