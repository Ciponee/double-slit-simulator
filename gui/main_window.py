# Animated GUI layer for the Double-Slit Interference Simulator using tkinter.


import random
import tkinter as tk
from maths.trigonometry import cosinus, sinus
from services.double_slit_service import DoubleSlitService


class DoubleSlitApp:
    """
    Interactive animated tkinter simulator with 2D top-down and 3D perspective views.
    """

    def __init__(self, root: tk.Tk):
        """
        Initialize the main window, state variables, and UI layout.

        Args:
            root (tk.Tk): The root tkinter window.
        """
        self.root = root
        self.root.title("Double-Slit Interference Simulator")
        self.root.configure(bg="#0d1117")
        self.root.geometry("940x690")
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
        
        # Start in 2D mode       
        self.view_mode: str = "2D"   
        
        # Horizontal rotation angle for 3D view           
        self.yaw_angle: float = 0.45     
        
        # Tracks mouse drag for rotating 3D view       
        self.drag_start_x: int | None = None 
        
        # Wavelength in nanometers (400 - 700 nm)   
        self.wavelength_nm: float = 510.0  
        
        # Distance between slits in millimeters     
        self.slit_sep_mm: float = 0.35  
        
        # Distance from barrier to screen (L = 1 m)        
        self.screen_distance_m: float = 1.0  
        
        # 6 mm visible screen width for clear fringes   
        self.screen_width_m: float = 0.006      


        """
        Animation & histogram state
        """
        
        # Advances every frame to animate waves/particles
        self.wave_phase: float = 0.0   
        
        # Number of slices (bins) on the screen         
        self.num_bins: int = 64                
         
        self.hits: list[int] = [0] * self.num_bins
        self.total_hits: int = 0
        
        # 2D hit dots (canvas_x, canvas_y)
        self.hit_points_2d: list[tuple[float, float]] = []
        
        # 3D hit dots stored in normalized screen coordinates (z_pos in [-1, 1], y_pos in [0, 1])
        self.hit_points_3d: list[tuple[float, float]] = []
        
        # Flying particles in 3D: [progress 0..1, slit_sign (-1/+1), target_z, target_y]
        self.flying_3d: list[list[float]] = []

        self.intensities: list[float] = []
        self.max_intensity: float = 4.0

        self._build_legend()
        self._build_canvas()
        self._build_stats_bar()
        self._build_controls()

        self._recompute_physics()
        self._animate()

    def _build_legend(self):
        """
        Build the top legend bar and the 2D/3D view mode toggle.
        """
        legend = tk.Frame(self.root, bg="#0d1117", padx=20, pady=8)
        legend.pack(fill=tk.X)

        tk.Label(legend, text="●", fg="#34d399", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text=" Wave intensity   ", fg="#e2e8f0", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Label(legend, text="●", fg="#f472b6", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text=" Particle hits   ", fg="#e2e8f0", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Label(legend, text="■", fg="#6d28d9", bg="#0d1117", font=("Segoe UI", 11)).pack(side=tk.LEFT)
        tk.Label(legend, text=" Hit distribution", fg="#e2e8f0", bg="#0d1117", font=("Segoe UI", 10)).pack(side=tk.LEFT)

        # View mode toggle (2D / 3D) on the right side of the legend bar
        view_frame = tk.Frame(legend, bg="#1e293b", padx=2, pady=2)
        view_frame.pack(side=tk.RIGHT)
        self.btn_2d = tk.Button(
            view_frame, text="2D", command=lambda: self._set_view_mode("2D"),
            relief=tk.FLAT, font=("Segoe UI", 9, "bold"), width=4
        )
        self.btn_2d.pack(side=tk.LEFT)
        self.btn_3d = tk.Button(
            view_frame, text="3D", command=lambda: self._set_view_mode("3D"),
            relief=tk.FLAT, font=("Segoe UI", 9, "bold"), width=4
        )
        self.btn_3d.pack(side=tk.LEFT)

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

        # Drag left/right on the canvas to rotate the 3D view
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)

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

        # Key 2D horizontal positions (in pixels)
        self.source_x = 55
        self.barrier_x = 280
        self.screen_x = 610
        self.center_y = self.canvas_h // 2  # Vertical center of the canvas (integer pixel)

    def _build_stats_bar(self):
        """
        Build the read-only live physics metrics bar below the canvas.
        """
        stats = tk.Frame(self.root, bg="#0d1117", padx=20, pady=12)
        stats.pack(fill=tk.X)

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

    def _build_controls(self):
        """
        Build toggle buttons, sliders, hit counter, and Clear button.
        """
        panel = tk.Frame(self.root, bg="#0d1117", padx=30, pady=6)
        panel.pack(fill=tk.X)
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)

        tk.Label(panel, text="Particle", fg="#cbd5e1", bg="#0d1117", font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        tk.Label(panel, text="Which-path detector", fg="#cbd5e1", bg="#0d1117", font=("Segoe UI", 10)).grid(
            row=0, column=1, sticky="w", padx=(20, 0), pady=(0, 4)
        )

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

        footer = tk.Frame(self.root, bg="#0d1117", padx=30, pady=8)
        footer.pack(fill=tk.X)
        self.lbl_hits = tk.Label(footer, text="Detected hits: 0", fg="#94a3b8", bg="#0d1117", font=("Segoe UI", 10))
        self.lbl_hits.pack(side=tk.LEFT)

        tk.Button(
            footer, text="Clear screen", command=self.clear_screen,
            bg="#1e293b", fg="#f8fafc", activebackground="#334155", activeforeground="white",
            relief=tk.FLAT, font=("Segoe UI", 10), padx=14, pady=4
        ).pack(side=tk.RIGHT)

    def _update_toggle_styles(self):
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
        self.btn_2d.configure(
            bg=active_bg if self.view_mode == "2D" else idle_bg,
            fg=active_fg if self.view_mode == "2D" else idle_fg,
        )
        self.btn_3d.configure(
            bg=active_bg if self.view_mode == "3D" else idle_bg,
            fg=active_fg if self.view_mode == "3D" else idle_fg,
        )

    def _set_view_mode(self, mode: str):
        """
        Switch between 2D top-down view and 3D perspective view.
        """
        self.view_mode = mode
        self._update_toggle_styles()

    def _on_mouse_down(self, event: tk.Event):
        """
        Store initial mouse X position when starting a 3D rotation drag.
        """
        self.drag_start_x = event.x

    def _on_mouse_drag(self, event: tk.Event):
        """
        Rotate the 3D scene freely (360 degrees) while dragging in 3D mode.
        """
        if self.view_mode != "3D" or self.drag_start_x is None:
            return
        dx = event.x - self.drag_start_x
        self.yaw_angle += dx * 0.01
        self.drag_start_x = event.x

    def _set_particle(self, mode: str):
        """
        Switch between Photons and Electrons mode and reset the screen.
        """
        self.particle_mode = mode
        self._update_toggle_styles()
        self.clear_screen()
        self._recompute_physics()

    def _set_detector(self, enabled: bool):
        """
        Toggle the which-path detector on or off and reset the screen.
        """
        self.detector_on = enabled
        self._update_toggle_styles()
        self.clear_screen()
        self._recompute_physics()

    def _toggle_pause(self):
        """
        Pause or resume the wave and particle animation.
        """
        self.is_running = not self.is_running
        self.pause_btn.configure(text="||" if self.is_running else "▶")

    def _on_slider_change(self, _value: str):
        """
        Handle wavelength or slit separation slider movement.
        """
        self.wavelength_nm = float(self.wl_slider.get())
        self.slit_sep_mm = float(self.slit_slider.get()) / 100.0
        self.lbl_wl_slider.configure(text=f"{int(self.wavelength_nm)} nm")
        self.lbl_slit_slider.configure(text=f"{self.slit_sep_mm:.2f} mm")
        self.clear_screen()
        self._recompute_physics()

    def clear_screen(self):
        """
        Reset particle hits, histogram bins, flying particles, and hit counter.
        """
        self.hits = [0] * self.num_bins
        self.total_hits = 0
        self.hit_points_2d.clear()
        self.hit_points_3d.clear()
        self.flying_3d.clear()
        self.lbl_hits.configure(text="Detected hits: 0")

    def _recompute_physics(self):
        """
        Recompute the theoretical intensity curve using DoubleSlitService.
        """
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
            self.intensities = []
            for pos in positions:
                b1 = 2.0 ** (-((pos - d_m * 3.0) / (self.screen_width_m * 0.16)) ** 2)
                b2 = 2.0 ** (-((pos + d_m * 3.0) / (self.screen_width_m * 0.16)) ** 2)
                self.intensities.append((b1 + b2) * 2.0)
        else:
            self.intensities = raw_intensities

        self.max_intensity = max(self.intensities) if max(self.intensities) > 0 else 1.0

        momentum_evc = 1239.84 / self.wavelength_nm
        fringe_mm = (wl_m * self.screen_distance_m / d_m) * 1000.0
        self.lbl_wavelength.configure(text=f"{int(self.wavelength_nm)} nm")
        if self.particle_mode == "Photons":
            self.lbl_momentum.configure(text=f"{momentum_evc:.2f} eV/c")
        else:
            self.lbl_momentum.configure(text=f"{momentum_evc:.2f} eV/c (e⁻)")
        self.lbl_fringe.configure(text=f"{fringe_mm:.2f} mm")

    def _spawn_particles(self, count: int = 3):
        """
        Sample new particle hits and animate flying particles in 3D.
        """
        if not self.intensities:
            return
        indices = list(range(self.num_bins))
        chosen = random.choices(indices, weights=self.intensities, k=count)
        for idx in chosen:
            self.hits[idx] += 1
            self.total_hits += 1

            # 2D coordinates on the detector band
            bin_h = (self.canvas_h - 44) / self.num_bins
            y_pos_2d = 22 + idx * bin_h + random.uniform(0.0, bin_h)
            x_jitter = random.uniform(-22, 22)
            self.hit_points_2d.append((self.screen_x + x_jitter, y_pos_2d))

            # 3D normalized coordinates on the back detector wall
            z_norm = ((idx + random.uniform(0.0, 1.0)) / self.num_bins) * 2.0 - 1.0
            y_norm = random.uniform(0.18, 0.72)
            self.hit_points_3d.append((z_norm, y_norm))

            # Launch a flying particle from source toward a slit, then to the wall
            slit_sign = -1.0 if random.random() < 0.5 else 1.0
            self.flying_3d.append([0.0, slit_sign, z_norm, y_norm])

        if len(self.hit_points_2d) > 650:
            self.hit_points_2d = self.hit_points_2d[-650:]
        if len(self.hit_points_3d) > 550:
            self.hit_points_3d = self.hit_points_3d[-550:]

        # Advance flying particles along their trajectory
        updated_flying: list[list[float]] = []
        for p in self.flying_3d:
            p[0] += 0.08
            if p[0] < 1.0:
                updated_flying.append(p)
        self.flying_3d = updated_flying[-45:]

        self.lbl_hits.configure(text=f"Detected hits: {self.total_hits}")

    def _project_3d(self, x: float, y: float, z: float) -> tuple[float, float]:
        """
        Project a 3D point (x, y, z) onto the 2D canvas using custom trig.
        """
        c_yaw = cosinus(self.yaw_angle)
        s_yaw = sinus(self.yaw_angle)
        rx = x * c_yaw - z * s_yaw
        rz = x * s_yaw + z * c_yaw
        # Perspective-like projection factor
        scale = 1.0 + rz * 0.0012
        px = self.canvas_w * 0.50 + rx * scale
        py = self.canvas_h * 0.78 - y * scale + rz * 0.30
        return px, py

    def _draw_box_3d(
        self,
        x1: float, x2: float,
        y1: float, y2: float,
        z1: float, z2: float,
        fill_front: str,
        fill_top: str,
        outline: str = "#334155",
    ):
        """
        Draw a simple 3D rectangular block (used for the slit barrier pillars).
        """
        front = [
            self._project_3d(x2, y1, z1),
            self._project_3d(x2, y1, z2),
            self._project_3d(x2, y2, z2),
            self._project_3d(x2, y2, z1),
        ]
        top = [
            self._project_3d(x1, y2, z1),
            self._project_3d(x1, y2, z2),
            self._project_3d(x2, y2, z2),
            self._project_3d(x2, y2, z1),
        ]
        side = [
            self._project_3d(x1, y1, z1),
            self._project_3d(x2, y1, z1),
            self._project_3d(x2, y2, z1),
            self._project_3d(x1, y2, z1),
        ]
        self.canvas.create_polygon([c for p in side for c in p], fill="#1e293b", outline=outline)
        self.canvas.create_polygon([c for p in top for c in p], fill=fill_top, outline=outline)
        self.canvas.create_polygon([c for p in front for c in p], fill=fill_front, outline=outline)

    def _draw_scene_3d(self):
        """
        Render the 3D floor grid, glowing source, 3D slit barrier, flying particles, and screen.
        """
        self.canvas.delete("all")
        self.canvas.create_text(
            135, 22,
            text="3D View (drag left/right to rotate)",
            fill="#94a3b8",
            font=("Segoe UI", 9),
        )

        # 1. Floor grid on y = 0
        for gx in range(-280, 260, 45):
            p1 = self._project_3d(gx, 0, -180)
            p2 = self._project_3d(gx, 0, 180)
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#1e293b", width=1)
        for gz in range(-180, 181, 45):
            p1 = self._project_3d(-280, 0, gz)
            p2 = self._project_3d(240, 0, gz)
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#1e293b", width=1)

        # 2. Back detector wall (dark slate with teal border)
        wall_x = 190.0
        wall_h = 190.0
        wall_z = 175.0
        wall_pts = [
            self._project_3d(wall_x, 0, -wall_z),
            self._project_3d(wall_x, 0, wall_z),
            self._project_3d(wall_x, wall_h, wall_z),
            self._project_3d(wall_x, wall_h, -wall_z),
        ]
        self.canvas.create_polygon(
            [c for p in wall_pts for c in p],
            fill="#161b26", outline="#2dd4bf", width=2
        )

        # 3. Accumulated magenta particle hits on the back detector wall (interference bands)
        for z_norm, y_norm in self.hit_points_3d:
            px, py = self._project_3d(wall_x - 1, y_norm * wall_h, z_norm * (wall_z - 8))
            self.canvas.create_oval(px - 1.6, py - 1.6, px + 1.6, py + 1.6, fill="#f472b6", outline="")

        # 4. 3D Double-Slit Barrier (3 vertical blocks leaving 2 slits open)
        barrier_x = -35.0
        slit_offset = 18.0 + (self.slit_sep_mm - 0.15) * 45.0
        slit_half_w = 8.0
        b_h = 92.0
        self._draw_box_3d(
            barrier_x - 6, barrier_x + 6, 0, b_h, -80, -(slit_offset + slit_half_w),
            fill_front="#334155", fill_top="#475569"
        )
        self._draw_box_3d(
            barrier_x - 6, barrier_x + 6, 0, b_h, -(slit_offset - slit_half_w), (slit_offset - slit_half_w),
            fill_front="#334155", fill_top="#475569"
        )
        self._draw_box_3d(
            barrier_x - 6, barrier_x + 6, 0, b_h, (slit_offset + slit_half_w), 80,
            fill_front="#334155", fill_top="#475569"
        )

        # 5. Glowing particle/wave emitter sphere on the left
        src_x = -245.0
        sx, sy = self._project_3d(src_x, 38.0, 0.0)
        self.canvas.create_oval(sx - 18, sy - 18, sx + 18, sy + 18, fill="#0f766e", outline="#2dd4bf", width=1)
        self.canvas.create_oval(sx - 10, sy - 10, sx + 10, sy + 10, fill="#2dd4bf", outline="")

        # 6. Flying particles traveling from source -> slit -> detector wall
        for t, slit_sign, z_norm, y_norm in self.flying_3d:
            slit_z = slit_sign * slit_offset
            if t < 0.45:
                u = t / 0.45
                px3 = src_x + (barrier_x - src_x) * u
                py3 = 38.0 + (48.0 - 38.0) * u
                pz3 = slit_z * u
            else:
                u = (t - 0.45) / 0.55
                px3 = barrier_x + (wall_x - barrier_x) * u
                py3 = 48.0 + (y_norm * wall_h - 48.0) * u
                pz3 = slit_z + (z_norm * (wall_z - 8) - slit_z) * u
            px, py = self._project_3d(px3, py3, pz3)
            self.canvas.create_oval(px - 2.0, py - 2.0, px + 2.0, py + 2.0, fill="#34d399", outline="")

    def _draw_scene(self):
        """
        Render the animated 2D waves, barrier, particle hits, histogram, and curve.
        """
        self.canvas.delete("all")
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

        # 3. Circular wavefronts emerging from each slit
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
        for hx, hy in self.hit_points_2d:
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
            curve_x = hist_start_x + (self.intensities[i] / self.max_intensity) * max_bar_w
            curve_pts.extend([curve_x, y_mid])

        if len(curve_pts) >= 4:
            self.canvas.create_line(curve_pts, fill="#34d399", width=2.2)

    def _animate(self):
        """
        Main animation loop scheduled repeatedly using tkinter after().
        """
        if self.is_running:
            self.wave_phase += 2.2
            self._spawn_particles(count=3)
        if self.view_mode == "3D":
            self._draw_scene_3d()
        else:
            self._draw_scene()
        self.root.after(45, self._animate)