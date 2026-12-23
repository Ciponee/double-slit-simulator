# Animated GUI layer for the Double-Slit Interference Simulator using tkinter.

import random
import tkinter as tk
from services.double_slit_service import DoubleSlitService

class DoubleSlitApp:
    """
    Interactive tkinter application for visualizing double-slit interference.
    """
    def __init__(self, root: tk.Tk):
        """
        Initialize the main window, state variables, and UI layout.

        Args:
            root (tk.Tk): The root tkinter window.
        """
        self.root = root
        self.root.title("Double-Slit Interference Simulator")
        
        # Dark navy background for high contrast with teal/magenta/emerald visuals
        self.root.configure(bg="#0d1117")
        self.root.geometry("940x690")
        
        # Fixed window size so all canvas coordinates remain aligned
        self.root.resizable(False, False)
        
        
        """ 
        Simulation state variables 
        """
        
        # Controls Play/Pause animation
        self.is_running: bool = True
        
        # "Photons" or "Electrons"
        self.particle_mode: str = "Photons"
        
        # False = interference, True = two classical bands
        self.detector_on: bool = False
        
        # Wavelength in nanometers (400 - 700 nm)
        self.wavelength_nm: float = 510.00
        
        # Distance between slits in millimeters
        self.slit_sep_mm: float = 0.35
        
        # Distance from barrier to screen (L = 1 m)
        self.screen_distance_m: float = 1.0
        
        # Narrower visible screen width (6 mm) makes interference fringes wider and clearly separated
        self.screen_width_m: float = 0.006
        
        
        """
        Animation and histogram state
        """
        
        # Advances every frame to animate moving wavefronts
        self.wave_phase: float = 0.0
        
        # Number of vertical slices (bins) on the screen
        self.num_bins: int = 64
        
        # Counts how many particles hit each bin
        self.hits: list[int] = [0] * self.num_bins
        
        # Total particle hits since last clear
        self.total_hits: int = 0
        
        # Stores (x, y) coords of visible dots
        self.hit_points: list[tuple[float, float]] = []
        
        # Theoretical intensity I(x) from DoubleSlitService
        self.intensities: list[float] = []
        
        # Maximum intensity for scaling the curve
        self.max_intensity: float = 4.0
        
        
        """
        Build UI components in top-to-bottom order
        """
        
        self._build_legend()
        self._build_canvas()
        self._build_stats_bar()
        self._build_controls()
        
        
        """
        Compute initial physics curve and start the animation loop
        """
        self._recompute_physics()
        self._animate()
        
    def _build_legend(self):
        """
        Build the top legend bar explaining colors used on the canvas.
        """
        legend = tk.Frame(self.root, bg="#0d1117", padx=20, pady=8)
        legend.pack(fill=tk.X)
        
        tk.Label(legend, text="●", fg="#34d399", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text=" Wave intensity   ", fg="#e2e8f0", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text="●", fg="#f472b6", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text=" Particle hits   ", fg="#e2e8f0", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Label(legend, text="■", fg="#6d28d9", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text=" Hit distribution", fg="#e2e8f0", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        
    def _build_canvas(self):
        """
        Build the dark simulation canvas and the Pause/Play button.
        """
        self.canvas_w = 900
        self.canvas_h = 350
        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_w,
            height=self.canvas_h,
            bg="#11161f",
            highlightthickness=1,
            highlightbackground="#1e293b",
        )
        self.canvas.pack(padx=20)
        
        # Overlay a Pause/Play button in the top-right corner of the canvas
        self.pause_btn = tk.Button(
            self.canvas,
            text="||",
            command=self._toggle_pause,
            bg="#1e293b",
            fg="#2dd4bf",
            activebackground="#334155",
            activeforeground="white",
            relief=tk.FLAT,
            font=("Segoe UI", 10, "bold"),
            width=3,
        )
        self.canvas.create_window(self.canvas_w - 30, 30, window=self.pause_btn)
        

        """
        Key horizontal positions (in pixels) used across _draw_scene()
        """
        
        # Left wave/particle emitter
        self.source_x = 55
        
        # Barrier containing the two slits
        self.barrier_x = 280
        
        # Center of the detector screen band
        self.screen_x = 610
        
        # Vertical center of the canvas (integer pixel)
        self.center_y = self.canvas_h // 2
        
    def _build_stats_bar(self) -> None:
        """
        Build the read-only live physics metrics bar below the canvas.
        """
        stats = tk.Frame(self.root, bg="#0d1117", padx=20, pady=12)
        stats.pack(fill=tk.X)

        # Give all 3 columns equal width so labels stay nicely centered
        for i in range(3):
            stats.columnconfigure(i, weight=1)

        tk.Label(stats, text="Wavelength", fg="#94a3b8", bg="#0d1117", font=("Segoe UI", 9)).grid(row=0, column=0)
        self.lbl_wavelength = tk.Label(stats, text="510 nm", fg="#2dd4bf", bg="#0d1117", font=("Segoe UI", 12, "bold"))
        self.lbl_wavelength.grid(row=1, column=0)

        tk.Label(stats, text="Momentum", fg="#94a3b8", bg="#0d1117", font=("Segoe UI", 9)).grid(row=0, column=1)
        self.lbl_momentum = tk.Label(stats, text="2.43 eV/c", fg="#f472b6", bg="#0d1117", font=("Segoe UI", 12, "bold"))
        self.lbl_momentum.grid(row=1, column=1)

        tk.Label(stats, text="Fringe spacing", fg="#94a3b8", bg="#0d1117", font=("Segoe UI", 9)).grid(row=0, column=2)
        self.lbl_fringe = tk.Label(stats, text="1.46 mm", fg="#34d399", bg="#0d1117", font=("Segoe UI", 12, "bold"))
        self.lbl_fringe.grid(row=1, column=2)

    def _build_controls(self) -> None:
        """
        Build toggle buttons, sliders, hit counter, and Clear button.
        """
        panel = tk.Frame(self.root, bg="#0d1117", padx=30, pady=6)
        panel.pack(fill=tk.X)
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)

        # Row 0: Labels for the two toggle groups
        tk.Label(panel, text="Particle", fg="#cbd5e1", bg="#0d1117", font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        tk.Label(panel, text="Which-path detector", fg="#cbd5e1", bg="#0d1117", font=("Segoe UI", 10)).grid(
            row=0, column=1, sticky="w", padx=(20, 0), pady=(0, 4)
        )

        # Row 1 (left): Particle toggle (Photons vs Electrons)
        p_frame = tk.Frame(panel, bg="#1e293b", padx=2, pady=2)
        p_frame.grid(row=1, column=0, sticky="we", pady=(0, 12))
        self.btn_photons = tk.Button(
            p_frame, text="Photons", command=lambda: self._set_particle("Photons"),
            relief=tk.FLAT, font=("Segoe UI", 10, "bold"), pady=5
        )
        self.btn_photons.pack(side=tk.LEFT, expand=True, fill=tk.X)
        self.btn_electrons = tk.Button(
            p_frame, text="Electrons", command=lambda: self._set_particle("Electrons"),
            relief=tk.FLAT, font=("Segoe UI", 10, "bold"), pady=5
        )
        self.btn_electrons.pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Row 1 (right): Which-path detector toggle (Off vs On)
        d_frame = tk.Frame(panel, bg="#1e293b", padx=2, pady=2)
        d_frame.grid(row=1, column=1, sticky="we", padx=(20, 0), pady=(0, 12))
        self.btn_det_off = tk.Button(
            d_frame, text="Off", command=lambda: self._set_detector(False),
            relief=tk.FLAT, font=("Segoe UI", 10, "bold"), pady=5
        )
        self.btn_det_off.pack(side=tk.LEFT, expand=True, fill=tk.X)
        self.btn_det_on = tk.Button(
            d_frame, text="On", command=lambda: self._set_detector(True),
            relief=tk.FLAT, font=("Segoe UI", 10, "bold"), pady=5
        )
        self.btn_det_on.pack(side=tk.LEFT, expand=True, fill=tk.X)

        self._update_toggle_styles()

        # Row 2-3 (left): Wavelength slider (400 - 700 nm visible spectrum)
        wl_header = tk.Frame(panel, bg="#0d1117")
        wl_header.grid(row=2, column=0, sticky="we")
        tk.Label(wl_header, text="Wavelength", fg="#cbd5e1", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        self.lbl_wl_slider = tk.Label(wl_header, text="510 nm", fg="#2dd4bf", bg="#0d1117", font=("Segoe UI", 10, "bold"))
        self.lbl_wl_slider.pack(side=tk.RIGHT)

        self.wl_slider = tk.Scale(
            panel, from_=400, to=700, orient=tk.HORIZONTAL, showvalue=False,
            bg="#0d1117", troughcolor="#1e293b", activebackground="#2dd4bf",
            highlightthickness=0, command=self._on_slider_change
        )
        self.wl_slider.set(510)
        self.wl_slider.grid(row=3, column=0, sticky="we", pady=(0, 10))

        # Row 2-3 (right): Slit separation slider (15..80 maps to 0.15..0.80 mm)
        slit_header = tk.Frame(panel, bg="#0d1117")
        slit_header.grid(row=2, column=1, sticky="we", padx=(20, 0))
        tk.Label(slit_header, text="Slit separation", fg="#cbd5e1", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        self.lbl_slit_slider = tk.Label(slit_header, text="0.35 mm", fg="#2dd4bf", bg="#0d1117", font=("Segoe UI", 10, "bold"))
        self.lbl_slit_slider.pack(side=tk.RIGHT)

        self.slit_slider = tk.Scale(
            panel, from_=15, to=80, orient=tk.HORIZONTAL, showvalue=False,
            bg="#0d1117", troughcolor="#1e293b", activebackground="#2dd4bf",
            highlightthickness=0, command=self._on_slider_change
        )
        self.slit_slider.set(35)
        self.slit_slider.grid(row=3, column=1, sticky="we", padx=(20, 0), pady=(0, 10))

        # Bottom bar: hit counter on the left, Clear button on the right
        footer = tk.Frame(self.root, bg="#0d1117", padx=30, pady=8)
        footer.pack(fill=tk.X)
        self.lbl_hits = tk.Label(footer, text="Detected hits: 0", fg="#94a3b8", bg="#0d1117", font=("Segoe UI", 10))
        self.lbl_hits.pack(side=tk.LEFT)

        tk.Button(
            footer, text="Clear screen", command=self.clear_screen,
            bg="#1e293b", fg="#f8fafc", activebackground="#334155", activeforeground="white",
            relief=tk.FLAT, font=("Segoe UI", 10), padx=14, pady=4
        ).pack(side=tk.RIGHT)

    def _update_toggle_styles(self) -> None:
        """
        Highlight the active button in each toggle group with teal color.
        """
        active_bg, active_fg = "#2dd4bf", "#0f172a"
        idle_bg, idle_fg = "#1e293b", "#cbd5e1"

        self.btn_photons.configure(
            bg=active_bg if self.particle_mode == "Photons" else idle_bg,
            fg=active_fg if self.particle_mode == "Photons" else idle_fg,
        )
        self.btn_electrons.configure(
            bg=active_bg if self.particle_mode == "Electrons" else idle_bg,
            fg=active_fg if self.particle_mode == "Electrons" else idle_fg,
        )
        self.btn_det_off.configure(
            bg=active_bg if not self.detector_on else idle_bg,
            fg=active_fg if not self.detector_on else idle_fg,
        )
        self.btn_det_on.configure(
            bg=active_bg if self.detector_on else idle_bg,
            fg=active_fg if self.detector_on else idle_fg,
        )

    def _set_particle(self, mode: str) -> None:
        """
        Switch between Photons and Electrons mode and reset the screen.

        Args:
            mode (str): Either 'Photons' or 'Electrons'.
        """
        self.particle_mode = mode
        self._update_toggle_styles()
        self.clear_screen()
        self._recompute_physics()

    def _set_detector(self, enabled: bool) -> None:
        """
        Toggle the which-path detector on or off and reset the screen.

        Args:
            enabled (bool): True to turn detector on (no interference), False for off.
        """
        self.detector_on = enabled
        self._update_toggle_styles()
        self.clear_screen()
        self._recompute_physics()

    def _toggle_pause(self) -> None:
        """
        Pause or resume the wave and particle animation.
        """
        self.is_running = not self.is_running
        self.pause_btn.configure(text="||" if self.is_running else "▶")

    def _on_slider_change(self, _value: str) -> None:
        """
        Handle wavelength or slit separation slider movement.

        Args:
            _value (str): Unused slider callback argument passed automatically by tkinter.
        """
        self.wavelength_nm = float(self.wl_slider.get())
        self.slit_sep_mm = float(self.slit_slider.get()) / 100.0
        self.lbl_wl_slider.configure(text=f"{int(self.wavelength_nm)} nm")
        self.lbl_slit_slider.configure(text=f"{self.slit_sep_mm:.2f} mm")
        # Reset accumulated dots so the new pattern builds up cleanly
        self.clear_screen()
        self._recompute_physics()

    def clear_screen(self) -> None:
        """
        Reset particle hits, histogram bins, and the hit counter.
        """
        self.hits = [0] * self.num_bins
        self.total_hits = 0
        self.hit_points.clear()
        self.lbl_hits.configure(text="Detected hits: 0")

    def _recompute_physics(self) -> None:
        """
        Recompute the theoretical intensity curve using DoubleSlitService.
        """
        # Convert UI units (nm, mm) to SI units (meters) for the physics service
        wl_m = self.wavelength_nm * 1e-9
        d_m = self.slit_sep_mm * 1e-3

        service = DoubleSlitService(
            wavelength=wl_m,
            slit_distance=d_m,
            screen_distance=self.screen_distance_m,
        )
        positions, raw_intensities = service.generate_pattern(
            screen_width=self.screen_width_m,
            num_points=self.num_bins,
        )

        if self.detector_on:
            # When we observe which slit the particle passes through, interference disappears.
            # We approximate the classical result as two smooth Gaussian bumps behind the slits.
            self.intensities = []
            for pos in positions:
                b1 = 2.0 ** (-((pos - d_m * 3.0) / (self.screen_width_m * 0.16)) ** 2)
                b2 = 2.0 ** (-((pos + d_m * 3.0) / (self.screen_width_m * 0.16)) ** 2)
                self.intensities.append((b1 + b2) * 2.0)
        else:
            # Detector off: use exact quantum wave superposition from DoubleSlitService
            self.intensities = raw_intensities

        self.max_intensity = max(self.intensities) if max(self.intensities) > 0 else 1.0

        # Update live metrics displayed under the canvas:
        #   Momentum (photons): p = h / lambda  ->  (hc / lambda) / c ≈ 1239.84 / lambda_nm [eV/c]
        #   Fringe spacing:     delta_y = (lambda * L) / d
        momentum_evc = 1239.84 / self.wavelength_nm
        fringe_mm = (wl_m * self.screen_distance_m / d_m) * 1000.0
        self.lbl_wavelength.configure(text=f"{int(self.wavelength_nm)} nm")
        if self.particle_mode == "Photons":
            self.lbl_momentum.configure(text=f"{momentum_evc:.2f} eV/c")
        else:
            self.lbl_momentum.configure(text=f"{momentum_evc:.2f} eV/c (e⁻)")
        self.lbl_fringe.configure(text=f"{fringe_mm:.2f} mm")

    def _spawn_particles(self, count: int = 3) -> None:
        """
        Sample new particle hits according to the intensity probability distribution.

        Args:
            count (int, optional): Number of particles to emit per animation frame. Defaults to 3.
        """
        if not self.intensities:
            return
        indices = list(range(self.num_bins))
        # random.choices picks bins with probability proportional to self.intensities
        chosen = random.choices(indices, weights=self.intensities, k=count)
        for idx in chosen:
            self.hits[idx] += 1
            self.total_hits += 1
            # Map bin index to vertical pixel coordinate and add random spread so dots don't overlap
            bin_h = (self.canvas_h - 44) / self.num_bins
            y_pos = 22 + idx * bin_h + random.uniform(0.0, bin_h)
            x_jitter = random.uniform(-22, 22)
            self.hit_points.append((self.screen_x + x_jitter, y_pos))
        # Cap stored dots so the canvas stays readable and animation stays smooth
        if len(self.hit_points) > 650:
            self.hit_points = self.hit_points[-650:]
        self.lbl_hits.configure(text=f"Detected hits: {self.total_hits}")

    def _draw_scene(self) -> None:
        """
        Render the animated waves, barrier, particle hits, histogram, and curve.
        """
        self.canvas.delete("all")
        # Visual spacing between slits and wavefronts scales with the sliders
        slit_gap_px = 20 + (self.slit_sep_mm - 0.15) * 95
        slit1_y = self.center_y - slit_gap_px / 2
        slit2_y = self.center_y + slit_gap_px / 2
        wave_spacing = 15 + (self.wavelength_nm - 400) * 0.045

        # 1. Source emitter box on the left and horizontal center guideline
        self.canvas.create_rectangle(
            self.source_x - 24, self.center_y - 16, self.source_x + 14, self.center_y + 16,
            fill="#1e293b", outline="#2dd4bf"
        )
        self.canvas.create_line(
            self.source_x + 14, self.center_y, self.screen_x - 26, self.center_y,
            fill="#334155", dash=(4, 4)
        )

        # 2. Incoming plane waves traveling from source to the barrier
        offset = self.wave_phase % wave_spacing
        x = self.source_x + 35 + offset
        while x < self.barrier_x - 4:
            self.canvas.create_line(x, 35, x, self.canvas_h - 35, fill="#14b8a6", width=1.4)
            x += wave_spacing

        # 3. Circular wavefronts emerging from each slit (diffraction + overlap)
        r = offset
        max_r = (self.screen_x - 26) - self.barrier_x + 15
        while r < max_r:
            if r > 4:
                self.canvas.create_arc(
                    self.barrier_x - r, slit1_y - r, self.barrier_x + r, slit1_y + r,
                    start=-80, extent=160, style=tk.ARC, outline="#0d9488", width=1.2
                )
                self.canvas.create_arc(
                    self.barrier_x - r, slit2_y - r, self.barrier_x + r, slit2_y + r,
                    start=-80, extent=160, style=tk.ARC, outline="#0d9488", width=1.2
                )
            r += wave_spacing

        # 4. Vertical barrier split into 3 solid segments leaving 2 open slits
        slit_h = 10
        self.canvas.create_rectangle(self.barrier_x - 4, 15, self.barrier_x + 4, slit1_y - slit_h, fill="#e2e8f0", outline="")
        self.canvas.create_rectangle(self.barrier_x - 4, slit1_y + slit_h, self.barrier_x + 4, slit2_y - slit_h, fill="#e2e8f0", outline="")
        self.canvas.create_rectangle(self.barrier_x - 4, slit2_y + slit_h, self.barrier_x + 4, self.canvas_h - 15, fill="#e2e8f0", outline="")
        self.canvas.create_text(self.barrier_x, self.canvas_h - 8, text="Slits (d)", fill="#94a3b8", font=("Segoe UI", 8))

        # 5. Detector screen band and individual magenta particle hits
        self.canvas.create_rectangle(
            self.screen_x - 26, 18, self.screen_x + 26, self.canvas_h - 18,
            fill="#161b26", outline="#334155", width=1
        )
        self.canvas.create_text(self.screen_x, self.canvas_h - 8, text="Screen", fill="#94a3b8", font=("Segoe UI", 8))
        for hx, hy in self.hit_points:
            self.canvas.create_oval(hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5, fill="#f472b6", outline="")

        # 6. Histogram bars (violet) + theoretical intensity curve (emerald green)
        hist_start_x = self.screen_x + 36
        max_bar_w = 210
        max_hit = max(self.hits) if max(self.hits) > 0 else 1
        curve_pts: list[float] = []
        bin_h = (self.canvas_h - 44) / self.num_bins

        for i in range(self.num_bins):
            y_mid = 22 + i * bin_h + bin_h / 2
            bar_w = (self.hits[i] / max_hit) * max_bar_w
            if bar_w > 1:
                self.canvas.create_rectangle(
                    hist_start_x, y_mid - bin_h / 2 + 0.8,
                    hist_start_x + bar_w, y_mid + bin_h / 2 - 0.8,
                    fill="#5b21b6", outline=""
                )
            # Compute theoretical curve point aligned horizontally with each histogram bin
            curve_x = hist_start_x + (self.intensities[i] / self.max_intensity) * max_bar_w
            curve_pts.extend([curve_x, y_mid])

        if len(curve_pts) >= 4:
            self.canvas.create_line(curve_pts, fill="#34d399", width=2.2)

    def _animate(self) -> None:
        """
        Main animation loop scheduled repeatedly using tkinter after().
        """
        if self.is_running:
            self.wave_phase += 2.2
            self._spawn_particles(count=3)
        self._draw_scene()
        # Schedule the next frame in 45 milliseconds (~22 FPS)
        self.root.after(45, self._animate)