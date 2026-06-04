#!/usr/bin/env python3
"""
PingPong Bounce Mania
A complete Pong-style game using Python and tkinter.
"""

import tkinter as tk
from tkinter import messagebox
import random
import math
import sys
import platform

# =============================================================================
# CONSTANTS
# =============================================================================

WIDTH = 800
HEIGHT = 600
BALL_RADIUS = 15
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
PADDLE_SPEED = 8
INITIAL_BALL_SPEED = 5
MAX_BALL_SPEED = 15
BALL_SPEED_INCREMENT = 0.5
WIN_SCORE = 10
FPS = 60
FRAME_DELAY = 16  # milliseconds (~60 FPS)

# Colors
BG_COLOR = "#1a1a2e"
BALL_COLOR = "#ffffff"
BALL_GLOW_COLOR = "#e0e0ff"
PADDLE1_COLOR = "#00d4ff"  # Cyan
PADDLE2_COLOR = "#ff00ff"  # Magenta
TEXT_COLOR = "#ffffff"
CENTER_LINE_COLOR = "#404060"
PAUSE_OVERLAY_COLOR = "#000000"
WIN_FLASH_COLOR = "#ffff00"

# AI difficulty settings
AI_DIFFICULTIES = {
    "Easy": {"reaction_delay": 15, "accuracy_error": 40, "speed_multiplier": 0.6},
    "Medium": {"reaction_delay": 8, "accuracy_error": 20, "speed_multiplier": 0.85},
    "Hard": {"reaction_delay": 3, "accuracy_error": 5, "speed_multiplier": 1.0},
}


# =============================================================================
# MAIN GAME CLASS
# =============================================================================

class PingPongGame:
    """Main controller class for the PingPong Bounce Mania game."""

    def __init__(self, root):
        """Initialize the game window, canvas, and all game variables."""
        self.root = root
        self.root.title("PingPong Bounce Mania")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        # Prevent window close without cleanup
        self.root.protocol("WM_DELETE_WINDOW", self.quit_game)

        # Game state variables
        self.game_state = "menu"  # "menu", "playing", "paused", "gameover"
        self.game_mode = "2player"  # "2player" or "vs_cpu"
        self.ai_difficulty = "Medium"
        self.is_running = False

        # Score tracking
        self.player1_score = 0
        self.player2_score = 0

        # Ball position and velocity
        self.ball_x = WIDTH // 2
        self.ball_y = HEIGHT // 2
        self.ball_dx = 0
        self.ball_dy = 0
        self.current_ball_speed = INITIAL_BALL_SPEED
        self.ball_hits = 0

        # Paddle positions (top-left y coordinate)
        self.left_paddle_y = HEIGHT // 2 - PADDLE_HEIGHT // 2
        self.right_paddle_y = HEIGHT // 2 - PADDLE_HEIGHT // 2

        # Keyboard input state for simultaneous key presses
        self.keys_pressed = set()

        # AI state
        self.ai_reaction_counter = 0
        self.ai_target_y = HEIGHT // 2

        # Particle effects list
        self.particles = []

        # Sound availability flag
        self.sound_available = False
        self._init_sound()

        # Canvas widget IDs (for updating positions)
        self.ball_id = None
        self.ball_glow_id = None
        self.left_paddle_id = None
        self.right_paddle_id = None
        self.score_text_id = None
        self.speed_text_id = None
        self.center_line_id = None
        self.particle_ids = []
        self.menu_widget_ids = []
        self.gameover_widget_ids = []
        self.pause_text_id = None
        self.flash_rect_id = None

        # Create all UI widgets
        self.create_widgets()

        # Bind keyboard events
        self.bind_events()

        # Show start screen
        self.draw_start_screen()

    # =========================================================================
    # INITIALIZATION & WIDGET CREATION
    # =========================================================================

    def _init_sound(self):
        """Initialize sound system if available (Windows winsound)."""
        if platform.system() == "Windows":
            try:
                import winsound
                self.winsound = winsound
                self.sound_available = True
            except ImportError:
                self.sound_available = False
        else:
            self.sound_available = False

    def create_widgets(self):
        """Create and layout all tkinter widgets."""
        # Main canvas for game rendering
        self.canvas = tk.Canvas(
            self.root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
            bd=0
        )
        self.canvas.pack(padx=10, pady=10)

        # Status bar below canvas
        self.status_bar = tk.Label(
            self.root,
            text="PingPong Bounce Mania - Ready",
            font=("Helvetica", 10),
            bg=BG_COLOR,
            fg="#8888aa"
        )
        self.status_bar.pack(pady=(0, 5))

    def bind_events(self):
        """Bind all keyboard and window events."""
        # Key press and release for simultaneous movement
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)

        # Prevent focus loss issues
        self.canvas.focus_set()

    # =========================================================================
    # EVENT HANDLERS
    # =========================================================================

    def on_key_press(self, event):
        """Handle key press events by adding to pressed keys set."""
        key = event.keysym.lower()
        self.keys_pressed.add(key)

        # Global controls
        if key == "p":
            self.toggle_pause()
        elif key == "space":
            if self.game_state == "menu":
                self.start_game()
            elif self.game_state == "gameover":
                self.restart_game()
        elif key == "escape":
            if self.game_state in ("playing", "paused"):
                self.return_to_menu()

    def on_key_release(self, event):
        """Handle key release events by removing from pressed keys set."""
        key = event.keysym.lower()
        self.keys_pressed.discard(key)

    # =========================================================================
    # START SCREEN
    # =========================================================================

    def draw_start_screen(self):
        """Draw the main menu/start screen with mode selection."""
        self.canvas.delete("all")
        self.menu_widget_ids.clear()

        # Title
        title_id = self.canvas.create_text(
            WIDTH // 2, 100,
            text="PingPong Bounce Mania",
            font=("Helvetica", 36, "bold"),
            fill=PADDLE1_COLOR,
            tags="menu"
        )
        self.menu_widget_ids.append(title_id)

        # Subtitle
        subtitle_id = self.canvas.create_text(
            WIDTH // 2, 150,
            text="Choose Your Game Mode",
            font=("Helvetica", 18),
            fill=TEXT_COLOR,
            tags="menu"
        )
        self.menu_widget_ids.append(subtitle_id)

        # Mode selection buttons (canvas-based for consistency)
        # Two-Player Button
        self.btn_2p = tk.Button(
            self.root,
            text="2-Player Mode",
            font=("Helvetica", 14, "bold"),
            bg=PADDLE1_COLOR,
            fg="black",
            width=20,
            height=2,
            command=self.select_2player_mode,
            cursor="hand2"
        )
        btn_2p_window = self.canvas.create_window(
            WIDTH // 2, 250,
            window=self.btn_2p,
            tags="menu"
        )
        self.menu_widget_ids.append(btn_2p_window)

        # VS CPU Button
        self.btn_cpu = tk.Button(
            self.root,
            text="VS Computer",
            font=("Helvetica", 14, "bold"),
            bg=PADDLE2_COLOR,
            fg="black",
            width=20,
            height=2,
            command=self.select_cpu_mode,
            cursor="hand2"
        )
        btn_cpu_window = self.canvas.create_window(
            WIDTH // 2, 320,
            window=self.btn_cpu,
            tags="menu"
        )
        self.menu_widget_ids.append(btn_cpu_window)

        # Difficulty selector (only visible when CPU mode selected)
        self.difficulty_var = tk.StringVar(value="Medium")
        self.difficulty_frame = tk.Frame(self.root, bg=BG_COLOR)

        diff_label = tk.Label(
            self.difficulty_frame,
            text="AI Difficulty:",
            font=("Helvetica", 12),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        )
        diff_label.pack(side=tk.LEFT, padx=5)

        for diff in ["Easy", "Medium", "Hard"]:
            rb = tk.Radiobutton(
                self.difficulty_frame,
                text=diff,
                variable=self.difficulty_var,
                value=diff,
                font=("Helvetica", 11),
                bg=BG_COLOR,
                fg=TEXT_COLOR,
                selectcolor=BG_COLOR,
                activebackground=BG_COLOR,
                activeforeground=PADDLE2_COLOR
            )
            rb.pack(side=tk.LEFT, padx=5)

        self.difficulty_window = self.canvas.create_window(
            WIDTH // 2, 390,
            window=self.difficulty_frame,
            tags="menu",
            state="hidden"
        )
        self.menu_widget_ids.append(self.difficulty_window)

        # Instructions - using triple quotes to avoid newline issues
        instructions = (
            "Controls:\n"
            "Player 1 (Left): W / S keys\n"
            "Player 2 (Right): Up / Down arrow keys\n"
            "P = Pause  |  ESC = Return to Menu  |  SPACE = Start"
        )
        inst_id = self.canvas.create_text(
            WIDTH // 2, 480,
            text=instructions,
            font=("Helvetica", 12),
            fill="#8888aa",
            justify=tk.CENTER,
            tags="menu"
        )
        self.menu_widget_ids.append(inst_id)

        # Start prompt
        start_id = self.canvas.create_text(
            WIDTH // 2, 560,
            text="Press SPACE to Start",
            font=("Helvetica", 16, "bold"),
            fill=WIN_FLASH_COLOR,
            tags="menu"
        )
        self.menu_widget_ids.append(start_id)

        # Blink effect for start prompt
        self._blink_start_text(start_id)

    def _blink_start_text(self, text_id):
        """Create blinking effect for start prompt."""
        if self.game_state != "menu":
            return
        current = self.canvas.itemcget(text_id, "fill")
        new_color = BG_COLOR if current == WIN_FLASH_COLOR else WIN_FLASH_COLOR
        self.canvas.itemconfig(text_id, fill=new_color)
        self.root.after(500, lambda: self._blink_start_text(text_id))

    def select_2player_mode(self):
        """Select two-player mode."""
        self.game_mode = "2player"
        self.canvas.itemconfig(self.difficulty_window, state="hidden")
        self.status_bar.config(text="Mode: 2-Player | Press SPACE to Start")

    def select_cpu_mode(self):
        """Select vs CPU mode and show difficulty selector."""
        self.game_mode = "vs_cpu"
        self.canvas.itemconfig(self.difficulty_window, state="normal")
        self.status_bar.config(text="Mode: VS Computer | Press SPACE to Start")

    # =========================================================================
    # GAME INITIALIZATION
    # =========================================================================

    def start_game(self):
        """Initialize and start the active gameplay."""
        self.game_state = "playing"
        self.is_running = True

        # Reset scores
        self.player1_score = 0
        self.player2_score = 0

        # Reset ball
        self.current_ball_speed = INITIAL_BALL_SPEED
        self.ball_hits = 0
        self.reset_ball()

        # Reset paddles
        self.left_paddle_y = HEIGHT // 2 - PADDLE_HEIGHT // 2
        self.right_paddle_y = HEIGHT // 2 - PADDLE_HEIGHT // 2

        # Reset AI
        self.ai_reaction_counter = 0
        self.ai_target_y = HEIGHT // 2

        # Clear particles
        self.particles.clear()

        # Clear canvas and draw game elements
        self.canvas.delete("all")
        self.menu_widget_ids.clear()

        # Draw center dashed line
        self._draw_center_line()

        # Draw paddles
        self.left_paddle_id = self.canvas.create_rectangle(
            20, self.left_paddle_y,
            20 + PADDLE_WIDTH, self.left_paddle_y + PADDLE_HEIGHT,
            fill=PADDLE1_COLOR,
            outline="",
            tags="paddle"
        )
        self.right_paddle_id = self.canvas.create_rectangle(
            WIDTH - 20 - PADDLE_WIDTH, self.right_paddle_y,
            WIDTH - 20, self.right_paddle_y + PADDLE_HEIGHT,
            fill=PADDLE2_COLOR,
            outline="",
            tags="paddle"
        )

        # Draw ball with glow effect (outer circle)
        self.ball_glow_id = self.canvas.create_oval(
            self.ball_x - BALL_RADIUS - 3, self.ball_y - BALL_RADIUS - 3,
            self.ball_x + BALL_RADIUS + 3, self.ball_y + BALL_RADIUS + 3,
            fill=BALL_GLOW_COLOR,
            outline="",
            tags="ball"
        )
        self.ball_id = self.canvas.create_oval(
            self.ball_x - BALL_RADIUS, self.ball_y - BALL_RADIUS,
            self.ball_x + BALL_RADIUS, self.ball_y + BALL_RADIUS,
            fill=BALL_COLOR,
            outline="",
            tags="ball"
        )

        # Draw score
        self.score_text_id = self.canvas.create_text(
            WIDTH // 2, 40,
            text="0  |  0",
            font=("Helvetica", 48, "bold"),
            fill=TEXT_COLOR,
            tags="ui"
        )

        # Draw speed indicator
        self.speed_text_id = self.canvas.create_text(
            WIDTH // 2, HEIGHT - 20,
            text="Speed: 1.0x",
            font=("Helvetica", 12),
            fill="#666688",
            tags="ui"
        )

        # Mode indicator
        mode_text = "2-Player" if self.game_mode == "2player" else f"VS CPU ({self.ai_difficulty})"
        self.canvas.create_text(
            WIDTH // 2, 70,
            text=mode_text,
            font=("Helvetica", 12),
            fill="#666688",
            tags="ui"
        )

        # Update status bar
        self.status_bar.config(text=f"Playing - {mode_text} | P to Pause | ESC for Menu")

        # Ensure canvas has focus for keyboard input
        self.canvas.focus_set()

        # Start the game loop
        self.game_loop()

    def _draw_center_line(self):
        """Draw the center dashed line divider."""
        dash_length = 20
        gap_length = 10
        x = WIDTH // 2
        y = 0
        while y < HEIGHT:
            self.canvas.create_line(
                x, y, x, y + dash_length,
                fill=CENTER_LINE_COLOR,
                width=2,
                tags="background"
            )
            y += dash_length + gap_length

    def reset_ball(self):
        """Reset ball to center with random initial direction."""
        self.ball_x = WIDTH // 2
        self.ball_y = HEIGHT // 2

        # Random direction: left or right
        direction = random.choice([-1, 1])
        # Random vertical angle between -45 and +45 degrees
        angle = random.uniform(-math.pi / 4, math.pi / 4)

        self.ball_dx = direction * self.current_ball_speed * math.cos(angle)
        self.ball_dy = self.current_ball_speed * math.sin(angle)

    # =========================================================================
    # MAIN GAME LOOP
    # =========================================================================

    def game_loop(self):
        """Main game loop - updates and renders at ~60 FPS."""
        if not self.is_running or self.game_state != "playing":
            return

        # Update paddle positions based on input
        self.update_paddles()

        # Update AI if in vs_cpu mode
        if self.game_mode == "vs_cpu":
            self.update_ai()

        # Update ball position and handle collisions
        self.update_ball()

        # Update particles
        self.update_particles()

        # Update visual elements
        self.render()

        # Schedule next frame
        self.root.after(FRAME_DELAY, self.game_loop)

    # =========================================================================
    # PADDLE UPDATES
    # =========================================================================

    def update_paddles(self):
        """Update paddle positions based on keyboard input."""
        # Player 1 controls (Left paddle) - W/S keys
        if "w" in self.keys_pressed:
            self.left_paddle_y -= PADDLE_SPEED
        if "s" in self.keys_pressed:
            self.left_paddle_y += PADDLE_SPEED

        # Player 2 controls (Right paddle) - Arrow keys
        # Only in 2-player mode; in vs_cpu mode, AI controls right paddle
        if self.game_mode == "2player":
            if "up" in self.keys_pressed:
                self.right_paddle_y -= PADDLE_SPEED
            if "down" in self.keys_pressed:
                self.right_paddle_y += PADDLE_SPEED

        # Constrain paddles within screen boundaries
        self.left_paddle_y = max(0, min(HEIGHT - PADDLE_HEIGHT, self.left_paddle_y))
        self.right_paddle_y = max(0, min(HEIGHT - PADDLE_HEIGHT, self.right_paddle_y))

    def update_ai(self):
        """Update AI-controlled right paddle with predictive tracking."""
        ai_config = AI_DIFFICULTIES[self.ai_difficulty]
        reaction_delay = ai_config["reaction_delay"]
        accuracy_error = ai_config["accuracy_error"]
        speed_multiplier = ai_config["speed_multiplier"]

        # Only react when ball is moving toward AI (positive dx)
        if self.ball_dx > 0:
            self.ai_reaction_counter += 1

            # Update target position after reaction delay
            if self.ai_reaction_counter >= reaction_delay:
                self.ai_reaction_counter = 0

                # Predict where ball will be when it reaches the right side
                # Simple linear prediction: y = ball_y + (target_x - ball_x) * (ball_dy / ball_dx)
                if self.ball_dx != 0:
                    time_to_reach = (WIDTH - 40 - PADDLE_WIDTH - self.ball_x) / self.ball_dx
                    predicted_y = self.ball_y + self.ball_dy * time_to_reach

                    # Add bounce prediction for top/bottom walls
                    # Simplified: clamp to screen and add random error
                    predicted_y = max(0, min(HEIGHT, predicted_y))

                    # Add accuracy error based on difficulty
                    error = random.uniform(-accuracy_error, accuracy_error)
                    self.ai_target_y = predicted_y + error - PADDLE_HEIGHT // 2
                else:
                    self.ai_target_y = self.ball_y - PADDLE_HEIGHT // 2

            # Move paddle toward target
            diff = self.ai_target_y - self.right_paddle_y
            move_speed = PADDLE_SPEED * speed_multiplier

            if abs(diff) > move_speed:
                self.right_paddle_y += math.copysign(move_speed, diff)
            else:
                self.right_paddle_y = self.ai_target_y

        else:
            # Ball moving away: slowly return to center
            center_y = HEIGHT // 2 - PADDLE_HEIGHT // 2
            diff = center_y - self.right_paddle_y
            if abs(diff) > 2:
                self.right_paddle_y += math.copysign(2, diff)

        # Constrain AI paddle
        self.right_paddle_y = max(0, min(HEIGHT - PADDLE_HEIGHT, self.right_paddle_y))

    # =========================================================================
    # BALL UPDATE & COLLISION DETECTION
    # =========================================================================

    def update_ball(self):
        """Update ball position and handle all collisions."""
        # Move ball
        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy

        # --- Top and Bottom Boundary Collision ---
        if self.ball_y - BALL_RADIUS <= 0:
            self.ball_y = BALL_RADIUS + 1  # Push out of boundary
            self.ball_dy = abs(self.ball_dy)  # Bounce down
        elif self.ball_y + BALL_RADIUS >= HEIGHT:
            self.ball_y = HEIGHT - BALL_RADIUS - 1
            self.ball_dy = -abs(self.ball_dy)  # Bounce up

        # --- Left Paddle Collision (AABB with angle reflection) ---
        left_paddle_x = 20
        left_paddle_top = self.left_paddle_y
        left_paddle_bottom = self.left_paddle_y + PADDLE_HEIGHT

        # Check if ball is within paddle's horizontal range
        if (self.ball_x - BALL_RADIUS <= left_paddle_x + PADDLE_WIDTH and
            self.ball_x + BALL_RADIUS >= left_paddle_x and
            self.ball_y >= left_paddle_top - BALL_RADIUS and
            self.ball_y <= left_paddle_bottom + BALL_RADIUS and
            self.ball_dx < 0):  # Only collide when moving left

            # Calculate relative hit position (-1 to 1, where 0 is center)
            paddle_center = left_paddle_top + PADDLE_HEIGHT / 2
            relative_hit = (self.ball_y - paddle_center) / (PADDLE_HEIGHT / 2)
            relative_hit = max(-1, min(1, relative_hit))  # Clamp

            # Increase speed
            self.current_ball_speed = min(MAX_BALL_SPEED,
                                          self.current_ball_speed + BALL_SPEED_INCREMENT)
            self.ball_hits += 1

            # Calculate new angle: center = 0 degrees, edges = up to 60 degrees
            max_bounce_angle = math.pi / 3  # 60 degrees
            bounce_angle = relative_hit * max_bounce_angle

            # Set new velocity (moving right now)
            self.ball_dx = self.current_ball_speed * math.cos(bounce_angle)
            self.ball_dy = self.current_ball_speed * math.sin(bounce_angle)

            # Push ball out of paddle to prevent sticking (2px buffer)
            self.ball_x = left_paddle_x + PADDLE_WIDTH + BALL_RADIUS + 2

            # Visual and audio feedback
            self.spawn_particles(self.ball_x, self.ball_y, PADDLE1_COLOR)
            self.play_sound("hit")

        # --- Right Paddle Collision ---
        right_paddle_x = WIDTH - 20 - PADDLE_WIDTH
        right_paddle_top = self.right_paddle_y
        right_paddle_bottom = self.right_paddle_y + PADDLE_HEIGHT

        if (self.ball_x + BALL_RADIUS >= right_paddle_x and
            self.ball_x - BALL_RADIUS <= right_paddle_x + PADDLE_WIDTH and
            self.ball_y >= right_paddle_top - BALL_RADIUS and
            self.ball_y <= right_paddle_bottom + BALL_RADIUS and
            self.ball_dx > 0):  # Only collide when moving right

            # Calculate relative hit position
            paddle_center = right_paddle_top + PADDLE_HEIGHT / 2
            relative_hit = (self.ball_y - paddle_center) / (PADDLE_HEIGHT / 2)
            relative_hit = max(-1, min(1, relative_hit))

            # Increase speed
            self.current_ball_speed = min(MAX_BALL_SPEED,
                                          self.current_ball_speed + BALL_SPEED_INCREMENT)
            self.ball_hits += 1

            # Calculate bounce angle
            max_bounce_angle = math.pi / 3
            bounce_angle = relative_hit * max_bounce_angle

            # Set new velocity (moving left now)
            self.ball_dx = -self.current_ball_speed * math.cos(bounce_angle)
            self.ball_dy = self.current_ball_speed * math.sin(bounce_angle)

            # Push ball out of paddle (2px buffer)
            self.ball_x = right_paddle_x - BALL_RADIUS - 2

            # Visual and audio feedback
            self.spawn_particles(self.ball_x, self.ball_y, PADDLE2_COLOR)
            self.play_sound("hit")

        # --- Scoring (ball passes left or right edge) ---
        if self.ball_x + BALL_RADIUS < 0:
            # Player 2 scores
            self.player2_score += 1
            self.play_sound("score")
            self.flash_screen()
            self.update_score()
            if self.check_win():
                return
            self.reset_ball()

        elif self.ball_x - BALL_RADIUS > WIDTH:
            # Player 1 scores
            self.player1_score += 1
            self.play_sound("score")
            self.flash_screen()
            self.update_score()
            if self.check_win():
                return
            self.reset_ball()

    # =========================================================================
    # SCORING & WIN SYSTEM
    # =========================================================================

    def update_score(self):
        """Update the score display on canvas."""
        self.canvas.itemconfig(
            self.score_text_id,
            text=f"{self.player1_score}  |  {self.player2_score}"
        )

        # Update speed indicator
        speed_multiplier = round(self.current_ball_speed / INITIAL_BALL_SPEED, 1)
        self.canvas.itemconfig(
            self.speed_text_id,
            text=f"Speed: {speed_multiplier}x"
        )

        # Change ball glow color based on speed
        if speed_multiplier >= 2.0:
            glow_color = "#ff4444"  # Red for high speed
        elif speed_multiplier >= 1.5:
            glow_color = "#ffaa00"  # Orange for medium speed
        else:
            glow_color = BALL_GLOW_COLOR
        self.canvas.itemconfig(self.ball_glow_id, fill=glow_color)

    def check_win(self):
        """Check if either player has reached the win score."""
        if self.player1_score >= WIN_SCORE:
            self.draw_game_over("Player 1 Wins!", PADDLE1_COLOR)
            return True
        elif self.player2_score >= WIN_SCORE:
            winner_text = "Player 2 Wins!" if self.game_mode == "2player" else "Computer Wins!"
            self.draw_game_over(winner_text, PADDLE2_COLOR)
            return True
        return False

    # =========================================================================
    # RENDERING
    # =========================================================================

    def render(self):
        """Update all visual elements on the canvas."""
        # Update ball position
        self.canvas.coords(
            self.ball_id,
            self.ball_x - BALL_RADIUS, self.ball_y - BALL_RADIUS,
            self.ball_x + BALL_RADIUS, self.ball_y + BALL_RADIUS
        )
        self.canvas.coords(
            self.ball_glow_id,
            self.ball_x - BALL_RADIUS - 3, self.ball_y - BALL_RADIUS - 3,
            self.ball_x + BALL_RADIUS + 3, self.ball_y + BALL_RADIUS + 3
        )

        # Update left paddle
        self.canvas.coords(
            self.left_paddle_id,
            20, self.left_paddle_y,
            20 + PADDLE_WIDTH, self.left_paddle_y + PADDLE_HEIGHT
        )

        # Update right paddle
        self.canvas.coords(
            self.right_paddle_id,
            WIDTH - 20 - PADDLE_WIDTH, self.right_paddle_y,
            WIDTH - 20, self.right_paddle_y + PADDLE_HEIGHT
        )

    # =========================================================================
    # PARTICLE EFFECTS
    # =========================================================================

    def spawn_particles(self, x, y, color):
        """Spawn particle effects at collision point."""
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            particle = {
                "x": x,
                "y": y,
                "dx": math.cos(angle) * speed,
                "dy": math.sin(angle) * speed,
                "life": 20,
                "max_life": 20,
                "color": color,
                "size": random.randint(3, 6)
            }
            self.particles.append(particle)

    def update_particles(self):
        """Update and render all particles."""
        # Remove old particle canvas items
        for pid in self.particle_ids:
            self.canvas.delete(pid)
        self.particle_ids.clear()

        # Update particle physics
        new_particles = []
        for p in self.particles:
            p["x"] += p["dx"]
            p["y"] += p["dy"]
            p["dy"] += 0.2  # Gravity
            p["life"] -= 1

            if p["life"] > 0:
                # Calculate alpha based on remaining life
                alpha = p["life"] / p["max_life"]
                size = p["size"] * alpha
                if size > 0.5:
                    pid = self.canvas.create_oval(
                        p["x"] - size, p["y"] - size,
                        p["x"] + size, p["y"] + size,
                        fill=p["color"],
                        outline="",
                        tags="particle"
                    )
                    self.particle_ids.append(pid)
                new_particles.append(p)

        self.particles = new_particles

    # =========================================================================
    # SCREEN FLASH EFFECT
    # =========================================================================

    def flash_screen(self):
        """Create a brief flash effect when a point is scored."""
        if self.flash_rect_id is not None:
            self.canvas.delete(self.flash_rect_id)

        self.flash_rect_id = self.canvas.create_rectangle(
            0, 0, WIDTH, HEIGHT,
            fill=WIN_FLASH_COLOR,
            stipple="gray50",
            tags="flash"
        )
        # Remove flash after 100ms
        self.root.after(100, self._remove_flash)

    def _remove_flash(self):
        """Remove the screen flash effect."""
        if self.flash_rect_id is not None:
            self.canvas.delete(self.flash_rect_id)
            self.flash_rect_id = None

    # =========================================================================
    # SOUND EFFECTS
    # =========================================================================

    def play_sound(self, sound_type):
        """Play sound effect if available."""
        if not self.sound_available:
            return

        try:
            if sound_type == "hit":
                # High beep for paddle hit
                self.winsound.Beep(800, 50)
            elif sound_type == "score":
                # Lower tone for score
                self.winsound.Beep(400, 150)
        except Exception:
            pass  # Silently fail if sound doesn't work

    # =========================================================================
    # PAUSE SYSTEM
    # =========================================================================

    def toggle_pause(self):
        """Toggle between paused and playing states."""
        if self.game_state == "playing":
            self.game_state = "paused"
            self.pause_text_id = self.canvas.create_text(
                WIDTH // 2, HEIGHT // 2,
                text="PAUSED\nPress P to Resume",
                font=("Helvetica", 32, "bold"),
                fill=TEXT_COLOR,
                justify=tk.CENTER,
                tags="pause"
            )
            # Semi-transparent overlay
            self.pause_overlay_id = self.canvas.create_rectangle(
                0, 0, WIDTH, HEIGHT,
                fill=PAUSE_OVERLAY_COLOR,
                stipple="gray25",
                tags="pause"
            )
            # Lower overlay below text
            self.canvas.tag_lower(self.pause_overlay_id, self.pause_text_id)
            self.status_bar.config(text="Paused - Press P to Resume")

        elif self.game_state == "paused":
            self.game_state = "playing"
            self.canvas.delete("pause")
            self.pause_text_id = None
            self.status_bar.config(text="Playing | P to Pause | ESC for Menu")
            # Resume game loop
            self.game_loop()

    # =========================================================================
    # GAME OVER SCREEN
    # =========================================================================

    def draw_game_over(self, winner_text, winner_color):
        """Draw the game over screen with winner announcement."""
        self.game_state = "gameover"
        self.is_running = False
        self.play_sound("score")

        # Dark overlay
        overlay_id = self.canvas.create_rectangle(
            0, 0, WIDTH, HEIGHT,
            fill=PAUSE_OVERLAY_COLOR,
            stipple="gray50",
            tags="gameover"
        )
        self.gameover_widget_ids.append(overlay_id)

        # Winner text
        winner_id = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 - 80,
            text="GAME OVER",
            font=("Helvetica", 42, "bold"),
            fill=TEXT_COLOR,
            tags="gameover"
        )
        self.gameover_widget_ids.append(winner_id)

        # Winner announcement
        announce_id = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 - 20,
            text=winner_text,
            font=("Helvetica", 28, "bold"),
            fill=winner_color,
            tags="gameover"
        )
        self.gameover_widget_ids.append(announce_id)

        # Final score
        score_id = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 + 30,
            text=f"Final Score: {self.player1_score} - {self.player2_score}",
            font=("Helvetica", 20),
            fill=TEXT_COLOR,
            tags="gameover"
        )
        self.gameover_widget_ids.append(score_id)

        # Play Again button
        btn_again = tk.Button(
            self.root,
            text="Play Again",
            font=("Helvetica", 14, "bold"),
            bg=winner_color,
            fg="black",
            width=15,
            command=self.restart_game,
            cursor="hand2"
        )
        again_window = self.canvas.create_window(
            WIDTH // 2 - 100, HEIGHT // 2 + 100,
            window=btn_again,
            tags="gameover"
        )
        self.gameover_widget_ids.append(again_window)

        # Main Menu button
        btn_menu = tk.Button(
            self.root,
            text="Main Menu",
            font=("Helvetica", 14, "bold"),
            bg="#444466",
            fg=TEXT_COLOR,
            width=15,
            command=self.return_to_menu,
            cursor="hand2"
        )
        menu_window = self.canvas.create_window(
            WIDTH // 2 + 100, HEIGHT // 2 + 100,
            window=btn_menu,
            tags="gameover"
        )
        self.gameover_widget_ids.append(menu_window)

        # Space to restart prompt
        restart_id = self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 + 160,
            text="Press SPACE to Play Again",
            font=("Helvetica", 14),
            fill="#8888aa",
            tags="gameover"
        )
        self.gameover_widget_ids.append(restart_id)

        self.status_bar.config(text=f"Game Over - {winner_text} | Press SPACE to Restart")

    # =========================================================================
    # GAME FLOW CONTROL
    # =========================================================================

    def restart_game(self):
        """Restart the game from the beginning."""
        # Clean up game over widgets
        for widget_id in self.gameover_widget_ids:
            self.canvas.delete(widget_id)
        self.gameover_widget_ids.clear()

        # Reset state and start
        self.start_game()

    def return_to_menu(self):
        """Return to the main menu screen."""
        self.is_running = False
        self.game_state = "menu"
        self.keys_pressed.clear()

        # Clean up all canvas items
        self.canvas.delete("all")
        self.gameover_widget_ids.clear()
        self.particles.clear()
        self.particle_ids.clear()

        # Reset scores
        self.player1_score = 0
        self.player2_score = 0

        self.draw_start_screen()
        self.status_bar.config(text="PingPong Bounce Mania - Ready")

    def quit_game(self):
        """Gracefully exit the game."""
        self.is_running = False
        self.root.destroy()
        sys.exit(0)


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    """Create and run the PingPong Bounce Mania game."""
    root = tk.Tk()
    game = PingPongGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
