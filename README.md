# Double-Slit Interference Simulator

This is my project simulating Young's double-slit experiment in Python without using external libraries. All the math and physics logic is written from scratch (using my own `sinus`, `cosinus`, and `ComplexNumber` implementations instead of Python's `math` module), and the GUI is built with `tkinter`.

## Project Structure

I organized the code into a 3-tier architecture so each part has a clear responsibility and is easy to test:

- `maths/` – custom `ComplexNumber` class and Taylor-series trigonometric functions (`sinus`, `cosinus`, `PI`).
- `services/` – `DoubleSlitService`, which handles wave superposition, intensity calculations, and input validation.
- `gui/` – the main window (`main_window.py`) with the live `tkinter` animation, 2D and 3D views, sliders, and controls.
- `tests/` – unit and integration tests for the `maths/` and `services/` layers.
- `docs/` – UI screenshots and (optionally) code coverage proof.
- `main.py` – entry point to run the app.

## Requirements

- **Python 3.10 or newer** (`tkinter` comes built-in with Python on Windows and macOS; on Linux you might need to install `python3-tk`).
- No third-party packages are needed to run the simulator itself.
- Optional, if you want to run the code coverage report for the tests:
  ```bash
  pip install coverage
  ```

## How to Install and Run

1. Clone the repository and go into the project folder:
   ```bash
   git clone <YOUR-REPO-URL>
   cd double-slit-simulator
   ```
2. Run the application:
   ```bash
   py main.py
   ```
   *(On macOS/Linux, use `python3 main.py`.)*

## How to Use It

- **2D / 3D Toggle (top right):** The app starts in **2D** mode (top-down view showing incoming plane waves, circular wavefronts from the slits, particle hits, and the intensity histogram). Clicking **3D** switches to a perspective view with the emitter, 3D slit barrier, flying particles, and detector wall. In 3D mode, you can drag left or right with the mouse to rotate the scene **360°**.
- **Particle (`Photons` / `Electrons`):** Switches between photons and electrons.
- **Which-path detector (`Off` / `On`):** When it's **Off**, you get the quantum interference pattern. Turning it **On** destroys the interference and shows the two classical bands.
- **Wavelength (400–700 nm):** Adjusts the wavelength and updates the wavefront spacing, momentum, and fringe spacing in real time.
- **Slit separation (0.15–0.80 mm):** Changes the distance between the two slits.
- **Pause/Play (`||` / `▶`) and `Clear screen`:** Pause or resume the animation, or clear the accumulated hits on the detector.

## Running Tests & Coverage

To run all unit and integration tests and see the coverage report:

```bash
py -m coverage run -m unittest discover tests
py -m coverage report -m
```

## Screenshots

![2D Mode](docs/screenshot_2d.png)
![3D Mode](docs/screenshot_3d.png)