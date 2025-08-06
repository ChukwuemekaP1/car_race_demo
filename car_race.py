"""
Advanced Car Racing Game
========================

A professional-grade 2D car racing game with realistic visuals, sound effects,
and advanced gameplay mechanics.

Features:
- Realistic car sprites with detailed graphics
- Sound effects (engine, collision, braking)
- Particle effects and visual enhancements
- Multiple car types and AI behaviors
- Weather effects and dynamic backgrounds
- Professional game state management
- Smooth animations and physics

Author: Chukwuemeka Paul Nwokolo
Version: 2.0
"""

import pygame
import random
import math
import json
import os
import sys
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple, Optional

# Initialize Pygame and its modules
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors (Professional color palette)
COLORS = {
    'WHITE': (255, 255, 255),
    'BLACK': (0, 0, 0),
    'GRAY': (128, 128, 128),
    'DARK_GRAY': (64, 64, 64),
    'LIGHT_GRAY': (192, 192, 192),
    'YELLOW': (255, 255, 0),
    'RED': (220, 20, 20),
    'BLUE': (30, 144, 255),
    'GREEN': (34, 139, 34),
    'ORANGE': (255, 165, 0),
    'PURPLE': (138, 43, 226),
    'ROAD_GRAY': (96, 96, 96),
    'GRASS_GREEN': (107, 142, 35),
    'SKY_BLUE': (135, 206, 235),
    'SHADOW': (0, 0, 0, 100)
}

# Car specifications
CAR_WIDTH = 60
CAR_HEIGHT = 120
ROAD_WIDTH = 400
LANE_COUNT = 3
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT

class GameState(Enum):
    """Enumeration for different game states"""
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    SETTINGS = "settings"

class CarType(Enum):
    """Different types of cars with unique characteristics"""
    SPORTS = "sports"
    SEDAN = "sedan"
    TRUCK = "truck"
    POLICE = "police"

@dataclass
class CarSpec:
    """Car specifications data class"""
    name: str
    color: Tuple[int, int, int]
    secondary_color: Tuple[int, int, int]
    speed_multiplier: float
    size_multiplier: float

# Car type specifications
CAR_SPECS = {
    CarType.SPORTS: CarSpec("Sports Car", COLORS['RED'], COLORS['BLACK'], 1.2, 0.9),
    CarType.SEDAN: CarSpec("Sedan", COLORS['BLUE'], COLORS['LIGHT_GRAY'], 1.0, 1.0),
    CarType.TRUCK: CarSpec("Truck", COLORS['ORANGE'], COLORS['DARK_GRAY'], 0.8, 1.3),
    CarType.POLICE: CarSpec("Police Car", COLORS['WHITE'], COLORS['BLUE'], 1.1, 1.0),
}

class Particle:
    """Particle system for visual effects"""
    
    def __init__(self, x: float, y: float, velocity_x: float, velocity_y: float, 
                 color: Tuple[int, int, int], life_time: int, size: int = 3):
        self.x = x
        self.y = y
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.color = color
        self.life_time = life_time
        self.max_life = life_time
        self.size = size
        
    def update(self) -> bool:
        """Update particle position and life. Returns False when particle should be removed."""
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.life_time -= 1
        
        # Add gravity effect
        self.velocity_y += 0.1
        
        return self.life_time > 0
    
    def draw(self, screen: pygame.Surface):
        """Draw the particle with alpha based on remaining life"""
        if self.life_time <= 0:
            return
            
        # Calculate alpha based on remaining life
        alpha = int(255 * (self.life_time / self.max_life))
        color_with_alpha = (*self.color, alpha)
        
        # Create a surface for the particle with alpha
        particle_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(particle_surface, color_with_alpha, (self.size, self.size), self.size)
        screen.blit(particle_surface, (self.x - self.size, self.y - self.size))

class SoundManager:
    """Professional sound management system"""
    
    def __init__(self):
        self.sounds = {}
        self.music_volume = 0.7
        self.sfx_volume = 0.8
        self.engine_channel = None
        
        # Create sound effects programmatically (since we can't load external files)
        self._create_sounds()
        
    def _create_sounds(self):
        """Create sound effects programmatically using pygame's sound generation"""
        try:
            # Create engine sound (low frequency rumble)
            self._create_engine_sound()
            
            # Create collision sound (crash)
            self._create_collision_sound()
            
            # Create brake sound
            self._create_brake_sound()
            
            # Create horn sound
            self._create_horn_sound()
            
        except Exception as e:
            print(f"Warning: Could not create sounds: {e}")
    
    def _create_engine_sound(self):
        """Create a realistic engine sound using sine waves"""
        duration = 1.0
        sample_rate = 22050
        frames = int(duration * sample_rate)
        
        # Create engine sound with multiple harmonics
        arr = []
        for i in range(frames):
            time = float(i) / sample_rate
            
            # Base engine frequency with harmonics
            wave = 0
            wave += 0.5 * math.sin(2 * math.pi * 80 * time)   # Base frequency
            wave += 0.3 * math.sin(2 * math.pi * 160 * time)  # First harmonic
            wave += 0.2 * math.sin(2 * math.pi * 240 * time)  # Second harmonic
            
            # Add some noise for realism
            wave += 0.1 * (random.random() - 0.5)
            
            # Apply envelope to avoid clicks
            envelope = min(1.0, time * 10) * min(1.0, (duration - time) * 10)
            wave *= envelope
            
            # Convert to 16-bit integer
            sample = int(wave * 32767 * 0.3)  # Reduce volume
            arr.append([sample, sample])  # Stereo
        
        sound_array = pygame.sndarray.array(arr)
        self.sounds['engine'] = pygame.sndarray.make_sound(sound_array)
    
    def _create_collision_sound(self):
        """Create a collision/crash sound effect"""
        duration = 0.5
        sample_rate = 22050
        frames = int(duration * sample_rate)
        
        arr = []
        for i in range(frames):
            time = float(i) / sample_rate
            
            # Create crash sound with noise and decay
            wave = (random.random() - 0.5) * 2  # White noise
            
            # Apply exponential decay
            decay = math.exp(-time * 8)
            wave *= decay
            
            # Convert to 16-bit integer
            sample = int(wave * 32767 * 0.5)
            arr.append([sample, sample])
        
        sound_array = pygame.sndarray.array(arr)
        self.sounds['collision'] = pygame.sndarray.make_sound(sound_array)
    
    def _create_brake_sound(self):
        """Create a brake/skid sound effect"""
        duration = 0.8
        sample_rate = 22050
        frames = int(duration * sample_rate)
        
        arr = []
        for i in range(frames):
            time = float(i) / sample_rate
            
            # Create skid sound with filtered noise
            wave = (random.random() - 0.5) * 0.8
            
            # Apply band-pass filter effect
            freq_mod = math.sin(2 * math.pi * 15 * time)
            wave *= (0.5 + 0.5 * freq_mod)
            
            # Apply envelope
            envelope = min(1.0, time * 5) * min(1.0, (duration - time) * 2)
            wave *= envelope
            
            sample = int(wave * 32767 * 0.4)
            arr.append([sample, sample])
        
        sound_array = pygame.sndarray.array(arr)
        self.sounds['brake'] = pygame.sndarray.make_sound(sound_array)
    
    def _create_horn_sound(self):
        """Create a car horn sound"""
        duration = 0.3
        sample_rate = 22050
        frames = int(duration * sample_rate)
        
        arr = []
        for i in range(frames):
            time = float(i) / sample_rate
            
            # Create horn sound with two tones
            wave = 0.6 * math.sin(2 * math.pi * 440 * time)  # A note
            wave += 0.4 * math.sin(2 * math.pi * 349 * time)  # F note
            
            # Apply envelope
            envelope = min(1.0, time * 20) * min(1.0, (duration - time) * 20)
            wave *= envelope
            
            sample = int(wave * 32767 * 0.3)
            arr.append([sample, sample])
        
        sound_array = pygame.sndarray.array(arr)
        self.sounds['horn'] = pygame.sndarray.make_sound(sound_array)
    
    def play_sound(self, sound_name: str, loops: int = 0):
        """Play a sound effect"""
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            sound.set_volume(self.sfx_volume)
            
            if sound_name == 'engine':
                # Use a dedicated channel for engine sound
                if self.engine_channel is None:
                    self.engine_channel = pygame.mixer.Channel(0)
                self.engine_channel.play(sound, loops)
            else:
                sound.play(loops)
    
    def stop_sound(self, sound_name: str):
        """Stop a specific sound"""
        if sound_name == 'engine' and self.engine_channel:
            self.engine_channel.stop()

class Car:
    """Advanced car class with realistic graphics and physics"""
    
    def __init__(self, x: float, y: float, car_type: CarType, is_player: bool = False):
        self.x = x
        self.y = y
        self.car_type = car_type
        self.spec = CAR_SPECS[car_type]
        self.is_player = is_player
        
        # Dimensions based on car type
        self.width = int(CAR_WIDTH * self.spec.size_multiplier)
        self.height = int(CAR_HEIGHT * self.spec.size_multiplier)
        
        # Physics properties
        self.velocity_x = 0
        self.velocity_y = 0
        self.max_speed = 8 * self.spec.speed_multiplier
        self.acceleration = 0.3
        self.friction = 0.85
        
        # Visual properties
        self.angle = 0  # For rotation effects
        self.shadow_offset = 3
        
        # AI properties (for enemy cars)
        self.ai_target_lane = 0
        self.ai_change_timer = 0
        
    def draw_realistic_car(self, screen: pygame.Surface):
        """Draw a realistic-looking car with detailed graphics"""
        # Draw shadow first
        shadow_surface = pygame.Surface((self.width + 6, self.height + 6), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, COLORS['SHADOW'], 
                          (0, 0, self.width + 6, self.height + 6))
        screen.blit(shadow_surface, (self.x - 3, self.y + self.shadow_offset))
        
        # Main car body
        car_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        if self.is_player:
            player_color = (0, 255, 80)  # Bright green
            pygame.draw.rect(screen, player_color, car_rect, border_radius=8)
        else:
            pygame.draw.rect(screen, self.spec.color, car_rect, border_radius=8)
        
        # Car roof (slightly smaller and different color)
        roof_height = self.height // 3
        roof_y = self.y + self.height // 4
        roof_rect = pygame.Rect(self.x + 8, roof_y, self.width - 16, roof_height)
        pygame.draw.rect(screen, self.spec.secondary_color, roof_rect, border_radius=6)
        
        # Windshield (front)
        windshield_rect = pygame.Rect(self.x + 6, self.y + 5, self.width - 12, 15)
        pygame.draw.rect(screen, COLORS['LIGHT_GRAY'], windshield_rect, border_radius=3)
        
        # Rear window
        rear_window_rect = pygame.Rect(self.x + 6, self.y + self.height - 20, self.width - 12, 15)
        pygame.draw.rect(screen, COLORS['LIGHT_GRAY'], rear_window_rect, border_radius=3)
        
        # Side windows
        left_window = pygame.Rect(self.x + 2, roof_y + 3, 8, roof_height - 6)
        right_window = pygame.Rect(self.x + self.width - 10, roof_y + 3, 8, roof_height - 6)
        pygame.draw.rect(screen, COLORS['LIGHT_GRAY'], left_window, border_radius=2)
        pygame.draw.rect(screen, COLORS['LIGHT_GRAY'], right_window, border_radius=2)
        
        # Headlights
        if not self.is_player:  # Enemy cars show headlights
            left_headlight = pygame.Rect(self.x + 8, self.y + 2, 8, 6)
            right_headlight = pygame.Rect(self.x + self.width - 16, self.y + 2, 8, 6)
            pygame.draw.rect(screen, COLORS['WHITE'], left_headlight, border_radius=2)
            pygame.draw.rect(screen, COLORS['WHITE'], right_headlight, border_radius=2)
        else:  # Player car shows taillights
            left_taillight = pygame.Rect(self.x + 8, self.y + self.height - 8, 8, 6)
            right_taillight = pygame.Rect(self.x + self.width - 16, self.y + self.height - 8, 8, 6)
            pygame.draw.rect(screen, COLORS['RED'], left_taillight, border_radius=2)
            pygame.draw.rect(screen, COLORS['RED'], right_taillight, border_radius=2)
        
        # Wheels
        wheel_color = COLORS['BLACK']
        wheel_size = 8
        
        # Front wheels
        pygame.draw.circle(screen, wheel_color, 
                         (self.x + 12, self.y + 15), wheel_size)
        pygame.draw.circle(screen, wheel_color, 
                         (self.x + self.width - 12, self.y + 15), wheel_size)
        
        # Rear wheels
        pygame.draw.circle(screen, wheel_color, 
                         (self.x + 12, self.y + self.height - 15), wheel_size)
        pygame.draw.circle(screen, wheel_color, 
                         (self.x + self.width - 12, self.y + self.height - 15), wheel_size)
        
        # Wheel rims
        rim_color = COLORS['LIGHT_GRAY']
        rim_size = 4
        
        pygame.draw.circle(screen, rim_color, 
                         (self.x + 12, self.y + 15), rim_size)
        pygame.draw.circle(screen, rim_color, 
                         (self.x + self.width - 12, self.y + 15), rim_size)
        pygame.draw.circle(screen, rim_color, 
                         (self.x + 12, self.y + self.height - 15), rim_size)
        pygame.draw.circle(screen, rim_color, 
                         (self.x + self.width - 12, self.y + self.height - 15), rim_size)
        
        # Special markings for different car types
        if self.car_type == CarType.POLICE:
            # Police stripes
            stripe_rect = pygame.Rect(self.x + 4, self.y + self.height // 2 - 3, self.width - 8, 6)
            pygame.draw.rect(screen, COLORS['BLUE'], stripe_rect)
        elif self.car_type == CarType.SPORTS:
            # Racing stripes
            stripe_width = 4
            stripe_x = self.x + self.width // 2 - stripe_width // 2
            stripe_rect = pygame.Rect(stripe_x, self.y + 10, stripe_width, self.height - 20)
            pygame.draw.rect(screen, COLORS['WHITE'], stripe_rect)
    
    def update_physics(self):
        """Update car physics with improved, smooth movement"""
        # Higher friction for snappier stops
        friction_x = 0.96 if self.is_player else self.friction
        friction_y = 0.97 if self.is_player else self.friction
        self.velocity_x *= friction_x
        self.velocity_y *= friction_y

        # Velocity deadzone for snappy stop
        if self.is_player:
            if abs(self.velocity_x) < 0.08:
                self.velocity_x = 0
            if abs(self.velocity_y) < 0.08:
                self.velocity_y = 0

        # Steering inertia (easing into turns)
        if self.is_player:
            steer_ease = 0.22
            self.angle += steer_ease * self.velocity_x
            self.angle *= 0.80  # decay angle for centering

        # Update position
        self.x += self.velocity_x
        self.y += self.velocity_y

        # Keep car on screen (for player)
        if self.is_player:
            road_left = SCREEN_WIDTH // 2 - ROAD_WIDTH // 2
            road_right = SCREEN_WIDTH // 2 + ROAD_WIDTH // 2

            if self.x < road_left:
                self.x = road_left
                self.velocity_x = 0
            elif self.x + self.width > road_right:
                self.x = road_right - self.width
                self.velocity_x = 0
    
    def update_ai(self, game_speed: float):
        """Update AI behavior for enemy cars"""
        if self.is_player:
            return
        
        # Move down the screen
        self.y += game_speed * self.spec.speed_multiplier
        
        # Simple AI: occasionally change lanes
        self.ai_change_timer += 1
        if self.ai_change_timer > random.randint(120, 300):  # 2-5 seconds
            self.ai_change_timer = 0
            
            # Choose a new target lane
            road_left = SCREEN_WIDTH // 2 - ROAD_WIDTH // 2
            lanes = [
                road_left + LANE_WIDTH * 0.5 - self.width // 2,
                road_left + LANE_WIDTH * 1.5 - self.width // 2,
                road_left + LANE_WIDTH * 2.5 - self.width // 2,
            ]
            
            self.ai_target_lane = random.choice(lanes)
        
        # Move towards target lane
        if hasattr(self, 'ai_target_lane'):
            lane_diff = self.ai_target_lane - self.x
            if abs(lane_diff) > 2:
                self.velocity_x += 0.1 * (1 if lane_diff > 0 else -1)
    
    def get_rect(self) -> pygame.Rect:
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)

class ParticleSystem:
    """Advanced particle system for visual effects"""
    
    def __init__(self):
        self.particles: List[Particle] = []
    
    def add_explosion(self, x: float, y: float, intensity: int = 20):
        """Add explosion particles at given position"""
        colors = [COLORS['RED'], COLORS['ORANGE'], COLORS['YELLOW'], COLORS['WHITE']]
        
        for _ in range(intensity):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed
            
            color = random.choice(colors)
            life_time = random.randint(30, 60)
            size = random.randint(2, 5)
            
            particle = Particle(x, y, velocity_x, velocity_y, color, life_time, size)
            self.particles.append(particle)
    
    def add_smoke(self, x: float, y: float, count: int = 5):
        """Add smoke particles"""
        for _ in range(count):
            velocity_x = random.uniform(-1, 1)
            velocity_y = random.uniform(-3, -1)
            
            gray_value = random.randint(100, 150)
            color = (gray_value, gray_value, gray_value)
            life_time = random.randint(40, 80)
            size = random.randint(3, 6)
            
            particle = Particle(x, y, velocity_x, velocity_y, color, life_time, size)
            self.particles.append(particle)
    
    def update(self):
        """Update all particles and remove dead ones"""
        self.particles = [p for p in self.particles if p.update()]
    
    def draw(self, screen: pygame.Surface):
        """Draw all particles"""
        for particle in self.particles:
            particle.draw(screen)

class Game:
    """Main game class with professional architecture"""
    
    def __init__(self):
        # Initialize display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Advanced Car Racing - Professional Edition")
        self.clock = pygame.time.Clock()

        # Load background image
        self.background_image = pygame.image.load("background_demo.png").convert()
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

        # Game state management
        self.state = GameState.MENU
        self.running = True

        # Game systems
        self.sound_manager = SoundManager()
        self.particle_system = ParticleSystem()

        # Game data
        self.score = 0
        self.high_score = self.load_high_score()
        self.level = 1
        self.cars_passed = 0

        # Player car
        self.player = Car(SCREEN_WIDTH // 2 - CAR_WIDTH // 2, 
                         SCREEN_HEIGHT - 150, CarType.SPORTS, is_player=True)

        # Enemy cars
        self.enemies: List[Car] = []
        self.enemy_spawn_timer = 0
        self.enemy_spawn_delay = 90  # frames between spawns

        # Game mechanics
        self.game_speed = 4.0
        self.speed_increase_timer = 0
        self.road_offset = 0

        # Visual effects
        self.screen_shake = 0
        self.collision_flash = 0

        # Fonts
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)

        # Input handling
        self.keys_pressed = set()

        print("Advanced Car Racing Game Initialized!")
        print("=" * 50)
        print("Features:")
        print("- Realistic car graphics with shadows")
        print("- Dynamic sound effects")
        print("- Particle effects and explosions")
        print("- Advanced AI for enemy cars")
        print("- Progressive difficulty system")
        print("- Professional game state management")
        print("=" * 50)
    
    def load_high_score(self) -> int:
        """Load high score from file"""
        try:
            if os.path.exists('high_score.json'):
                with open('high_score.json', 'r') as f:
                    data = json.load(f)
                    return data.get('high_score', 0)
        except Exception as e:
            print(f"Could not load high score: {e}")
        return 0
    
    def save_high_score(self):
        """Save high score to file"""
        try:
            with open('high_score.json', 'w') as f:
                json.dump({'high_score': self.high_score}, f)
        except Exception as e:
            print(f"Could not save high score: {e}")
    
    def spawn_enemy_car(self):
        """Spawn a new enemy car with intelligent positioning"""
        # Choose car type based on level
        if self.level >= 5:
            car_types = list(CarType)
        elif self.level >= 3:
            car_types = [CarType.SEDAN, CarType.SPORTS, CarType.POLICE]
        else:
            car_types = [CarType.SEDAN, CarType.SPORTS]
        
        car_type = random.choice(car_types)
        
        # Choose lane (avoid spawning too close to other cars)
        road_left = SCREEN_WIDTH // 2 - ROAD_WIDTH // 2
        lanes = [
            road_left + LANE_WIDTH * 0.5 - CAR_WIDTH // 2,
            road_left + LANE_WIDTH * 1.5 - CAR_WIDTH // 2,
            road_left + LANE_WIDTH * 2.5 - CAR_WIDTH // 2,
        ]
        
        # Filter out lanes that have cars too close
        available_lanes = []
        for lane_x in lanes:
            too_close = False
            for enemy in self.enemies:
                if (abs(enemy.x - lane_x) < CAR_WIDTH and 
                    enemy.y > -CAR_HEIGHT * 2):
                    too_close = True
                    break
            if not too_close:
                available_lanes.append(lane_x)
        
        if not available_lanes:
            available_lanes = lanes  # Use any lane if all are blocked
        
        x = random.choice(available_lanes)
        enemy = Car(x, -CAR_HEIGHT, car_type)
        self.enemies.append(enemy)
    
    def handle_events(self):
        """Handle all pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                self.keys_pressed.add(event.key)
                
                # State-specific key handling
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.start_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_SPACE:
                        self.sound_manager.play_sound('horn')
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_r:
                        self.start_game()
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.start_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
            
            elif event.type == pygame.KEYUP:
                self.keys_pressed.discard(event.key)
    
    def handle_input(self):
        """Handle continuous input (movement)"""
        if self.state != GameState.PLAYING:
            return

        # More responsive movement and steering
        steer_accel = self.player.acceleration * 1.2
        speed_accel = self.player.acceleration * 1.0
        brake_accel = self.player.acceleration * 1.8

        # Left/right steering (arcade boost)
        if pygame.K_LEFT in self.keys_pressed or pygame.K_a in self.keys_pressed:
            if self.player.velocity_x > 0:
                self.player.velocity_x -= steer_accel * 1.5
            self.player.velocity_x -= steer_accel
        if pygame.K_RIGHT in self.keys_pressed or pygame.K_d in self.keys_pressed:
            if self.player.velocity_x < 0:
                self.player.velocity_x += steer_accel * 1.5
            self.player.velocity_x += steer_accel

        # Forward/backward speed
        if pygame.K_UP in self.keys_pressed or pygame.K_w in self.keys_pressed:
            if self.player.velocity_y > -self.player.max_speed * 0.4:
                self.player.velocity_y -= speed_accel
        if pygame.K_DOWN in self.keys_pressed or pygame.K_s in self.keys_pressed:
            if self.player.velocity_y < self.player.max_speed * 0.4:
                self.player.velocity_y += brake_accel
            # Responsive brake sound
            if random.randint(1, 7) == 1:
                self.sound_manager.play_sound('brake')

        # Limit player velocity for better control
        max_vel = self.player.max_speed * 1.0
        self.player.velocity_x = max(-max_vel, min(max_vel, self.player.velocity_x))
        self.player.velocity_y = max(-max_vel * 0.7, min(max_vel * 0.7, self.player.velocity_y))
    
    def update_game(self):
        """Update game logic"""
        if self.state != GameState.PLAYING:
            return
        
        # Update player
        self.player.update_physics()
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update_ai(self.game_speed)
            
            # Remove enemies that are off screen
            if enemy.y > SCREEN_HEIGHT + 50:
                self.enemies.remove(enemy)
                self.cars_passed += 1
                self.score += 10
                
                # Update high score
                if self.score > self.high_score:
                    self.high_score = self.score
        
        # Spawn new enemies
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_delay:
            self.spawn_enemy_car()
            self.enemy_spawn_timer = 0
        
        # Check collisions
        player_rect = self.player.get_rect()
        for enemy in self.enemies:
            if player_rect.colliderect(enemy.get_rect()):
                self.handle_collision(enemy)
                break
        
        # Update game difficulty
        self.update_difficulty()
        
        # Update visual effects
        self.update_effects()
        
        # Update particle system
        self.particle_system.update()
        
        # Update road animation
        self.road_offset += self.game_speed
        if self.road_offset >= 60:
            self.road_offset = 0
    
    def handle_collision(self, enemy_car: Car):
        """Handle collision between player and enemy car"""
        # Play collision sound
        self.sound_manager.play_sound('collision')
        self.sound_manager.stop_sound('engine')
        
        # Create explosion effect
        explosion_x = (self.player.x + enemy_car.x) // 2 + CAR_WIDTH // 2
        explosion_y = (self.player.y + enemy_car.y) // 2 + CAR_HEIGHT // 2
        self.particle_system.add_explosion(explosion_x, explosion_y, 30)
        
        # Screen shake effect
        self.screen_shake = 20
        self.collision_flash = 30
        
        # Game over
        self.state = GameState.GAME_OVER
        self.save_high_score()
        
        print(f"Collision! Final Score: {self.score}")
    
    def update_difficulty(self):
        """Update game difficulty based on progress"""
        # Increase speed over time
        self.speed_increase_timer += 1
        if self.speed_increase_timer >= 600:  # Every 10 seconds
            self.game_speed += 0.2
            self.speed_increase_timer = 0
            
            # Decrease spawn delay (more frequent enemies)
            if self.enemy_spawn_delay > 30:
                self.enemy_spawn_delay = max(30, self.enemy_spawn_delay - 2)
        
        # Update level based on cars passed
        new_level = (self.cars_passed // 10) + 1
        if new_level > self.level:
            self.level = new_level
            print(f"Level up! Now at level {self.level}")
    
    def update_effects(self):
        """Update visual effects"""
        # Screen shake
        if self.screen_shake > 0:
            self.screen_shake -= 1
        
        # Collision flash
        if self.collision_flash > 0:
            self.collision_flash -= 1
        
        # Add smoke particles from player car occasionally
        if random.randint(1, 60) == 1:
            smoke_x = self.player.x + self.player.width // 2
            smoke_y = self.player.y + self.player.height
            self.particle_system.add_smoke(smoke_x, smoke_y, 2)
    
    def start_game(self):
        """Start a new game"""
        self.state = GameState.PLAYING
        self.score = 0
        self.level = 1
        self.cars_passed = 0
        self.game_speed = 4.0
        self.enemy_spawn_delay = 90
        self.speed_increase_timer = 0
        
        # Reset player
        self.player = Car(SCREEN_WIDTH // 2 - CAR_WIDTH // 2, 
                         SCREEN_HEIGHT - 150, CarType.SPORTS, is_player=True)
        
        # Clear enemies
        self.enemies.clear()
        
        # Reset effects
        self.screen_shake = 0
        self.collision_flash = 0
        self.particle_system.particles.clear()
        
        # Start engine sound
        self.sound_manager.play_sound('engine', -1)  # Loop indefinitely
        
        print("New game started!")
    
    def draw_background(self):
        """Draw the game background using the demo image"""
        self.screen.blit(self.background_image, (0, 0))
    
    def draw_road(self):
        """Draw the road with animated lane markings"""
        road_left = SCREEN_WIDTH // 2 - ROAD_WIDTH // 2
        road_right = SCREEN_WIDTH // 2 + ROAD_WIDTH // 2
        
        # Road surface
        road_rect = pygame.Rect(road_left, 0, ROAD_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, COLORS['ROAD_GRAY'], road_rect)
        
        # Road borders
        pygame.draw.rect(self.screen, COLORS['WHITE'], 
                        (road_left - 8, 0, 8, SCREEN_HEIGHT))
        pygame.draw.rect(self.screen, COLORS['WHITE'], 
                        (road_right, 0, 8, SCREEN_HEIGHT))
        
        # Animated lane dividers
        lane1_x = road_left + LANE_WIDTH - 2
        lane2_x = road_left + 2 * LANE_WIDTH - 2
        
        dash_length = 30
        dash_gap = 30
        
        for y in range(-dash_length, SCREEN_HEIGHT + dash_length, dash_length + dash_gap):
            dash_y = y + self.road_offset
            if -dash_length <= dash_y <= SCREEN_HEIGHT:
                # Lane dividers
                pygame.draw.rect(self.screen, COLORS['WHITE'], 
                               (lane1_x, dash_y, 4, dash_length))
                pygame.draw.rect(self.screen, COLORS['WHITE'], 
                               (lane2_x, dash_y, 4, dash_length))
    
    def draw_ui(self):
        """Draw the user interface"""
        # Semi-transparent background for UI elements
        ui_bg = pygame.Surface((300, 120), pygame.SRCALPHA)
        ui_bg.fill((0, 0, 0, 128))
        self.screen.blit(ui_bg, (10, 10))
        
        # Score and stats
        score_text = self.font_medium.render(f"Score: {self.score:,}", True, COLORS['WHITE'])
        high_score_text = self.font_small.render(f"High Score: {self.high_score:,}", True, COLORS['YELLOW'])
        level_text = self.font_small.render(f"Level: {self.level}", True, COLORS['GREEN'])
        speed_text = self.font_small.render(f"Speed: {self.game_speed:.1f}", True, COLORS['BLUE'])
        cars_text = self.font_small.render(f"Cars Passed: {self.cars_passed}", True, COLORS['WHITE'])
        
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(high_score_text, (20, 50))
        self.screen.blit(level_text, (20, 75))
        self.screen.blit(speed_text, (150, 75))
        self.screen.blit(cars_text, (20, 100))
        
        # Controls hint (only show at beginning)
        if self.score < 50:
            controls_bg = pygame.Surface((250, 60), pygame.SRCALPHA)
            controls_bg.fill((0, 0, 0, 128))
            self.screen.blit(controls_bg, (SCREEN_WIDTH - 260, SCREEN_HEIGHT - 70))
            
            controls_text = [
                "WASD/Arrows: Move",
                "Space: Horn",
                "ESC: Pause"
            ]
            
            for i, text in enumerate(controls_text):
                rendered = self.font_small.render(text, True, COLORS['WHITE'])
                self.screen.blit(rendered, (SCREEN_WIDTH - 250, SCREEN_HEIGHT - 60 + i * 20))
    
    def draw_menu(self):
        """Draw the main menu"""
        # Title
        title_text = self.font_large.render("ADVANCED CAR RACING", True, COLORS['WHITE'])
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        
        # Title shadow
        title_shadow = self.font_large.render("ADVANCED CAR RACING", True, COLORS['BLACK'])
        shadow_rect = title_shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153))
        
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle_text = self.font_medium.render("Professional Edition", True, COLORS['YELLOW'])
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # Instructions
        instructions = [
            "Press SPACE to Start",
            "Use WASD or Arrow Keys to move",
            "Avoid other cars and survive as long as possible!",
            "Press ESC to quit"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, COLORS['WHITE'])
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 30))
            self.screen.blit(text, text_rect)
        
        # High score display
        if self.high_score > 0:
            high_score_text = self.font_medium.render(f"High Score: {self.high_score:,}", True, COLORS['GREEN'])
            high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
            self.screen.blit(high_score_text, high_score_rect)
    
    def draw_game_over(self):
        """Draw the game over screen"""
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        game_over_text = self.font_large.render("GAME OVER", True, COLORS['RED'])
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final stats
        stats = [
            f"Final Score: {self.score:,}",
            f"Level Reached: {self.level}",
            f"Cars Passed: {self.cars_passed}",
            f"High Score: {self.high_score:,}"
        ]
        
        for i, stat in enumerate(stats):
            color = COLORS['YELLOW'] if "High Score" in stat else COLORS['WHITE']
            text = self.font_medium.render(stat, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 280 + i * 40))
            self.screen.blit(text, text_rect)
        
        # New high score message
        if self.score == self.high_score and self.score > 0:
            new_high_text = self.font_medium.render("NEW HIGH SCORE!", True, COLORS['YELLOW'])
            new_high_rect = new_high_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
            
            # Blinking effect
            if (pygame.time.get_ticks() // 500) % 2:
                self.screen.blit(new_high_text, new_high_rect)
        
        # Instructions
        restart_text = self.font_small.render("Press R to Restart or ESC for Menu", True, COLORS['WHITE'])
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(restart_text, restart_rect)
    
    def draw_paused(self):
        """Draw the pause screen"""
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        # Paused text
        paused_text = self.font_large.render("PAUSED", True, COLORS['WHITE'])
        paused_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(paused_text, paused_rect)
        
        # Instructions
        resume_text = self.font_small.render("Press ESC to Resume or R to Restart", True, COLORS['WHITE'])
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(resume_text, resume_rect)
    
    def draw(self):
        """Main drawing function"""
        # Apply screen shake
        shake_x = shake_y = 0
        if self.screen_shake > 0:
            shake_x = random.randint(-self.screen_shake, self.screen_shake)
            shake_y = random.randint(-self.screen_shake, self.screen_shake)
        
        # Clear screen and draw background
        self.draw_background()
        
        if self.state in [GameState.PLAYING, GameState.PAUSED, GameState.GAME_OVER]:
            # Draw road
            self.draw_road()
            
            # Draw cars with shake effect
            temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            
            # Draw player car
            self.player.draw_realistic_car(temp_surface)
            
            # Draw enemy cars
            for enemy in self.enemies:
                enemy.draw_realistic_car(temp_surface)
            
            # Draw particles
            self.particle_system.draw(temp_surface)
            
            # Apply shake and blit to main screen
            self.screen.blit(temp_surface, (shake_x, shake_y))
            
            # Draw UI
            self.draw_ui()
            
            # Collision flash effect
            if self.collision_flash > 0:
                flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                alpha = int(255 * (self.collision_flash / 30))
                flash_surface.fill((255, 255, 255, alpha))
                self.screen.blit(flash_surface, (0, 0))
        
        # Draw state-specific overlays
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PAUSED:
            self.draw_paused()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        print("Starting Advanced Car Racing Game...")
        print("Use WASD or Arrow Keys to move, Space for horn, ESC to pause")
        
        while self.running:
            self.handle_events()
            self.handle_input()
            self.update_game()
            self.draw()
            self.clock.tick(FPS)
        
        # Cleanup
        pygame.mixer.quit()
        pygame.quit()
        print(f"Game ended. Final high score: {self.high_score}")

def main():
    """Main function to run the game"""
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()
