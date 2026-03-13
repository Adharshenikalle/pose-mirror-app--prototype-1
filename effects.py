import cv2
import numpy as np
import math
import random

def chromatic_aberration(region, shift=3):
    """Apply chromatic aberration effect to a region"""
    if region is None or region.size == 0:
        return region
        
    b, g, r = cv2.split(region)
    rows, cols = region.shape[:2]
    M_r = np.float32([[1, 0, shift],  [0, 1, 0]])
    M_b = np.float32([[1, 0, -shift], [0, 1, 0]])
    r_shifted = cv2.warpAffine(r, M_r, (cols, rows))
    b_shifted = cv2.warpAffine(b, M_b, (cols, rows))
    return cv2.merge([b_shifted, g, r_shifted])

def apply_glow(image, kernel_size=21, intensity=0.6):
    """Apply bloom/glow effect to an image"""
    if image is None or image.size == 0:
        return image
        
    blurred = cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)
    glowed = cv2.addWeighted(image, 1.0, blurred, intensity, 0)
    return glowed

class Particle:
    """Single particle for effects"""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, -2)
        self.color = color
        self.lifetime = 60
        self.max_lifetime = 60
        self.size = random.randint(4, 8)
    
    def update(self):
        """Update particle position and lifetime"""
        self.x += self.vx
        self.y += self.vy
        self.vy -= 0.5  # Upward drift
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, frame):
        """Draw particle as a 4-pointed star"""
        if self.lifetime <= 0:
            return
            
        alpha = self.lifetime / self.max_lifetime
        color = tuple(int(c * alpha) for c in self.color)
        
        # Draw crossed lines to make a star
        cv2.line(frame, 
                (int(self.x - self.size), int(self.y)),
                (int(self.x + self.size), int(self.y)), 
                color, 2)
        cv2.line(frame,
                (int(self.x), int(self.y - self.size)),
                (int(self.x), int(self.y + self.size)),
                color, 2)

class ParticleSystem:
    """Manage multiple particles"""
    def __init__(self, max_particles=40):
        self.particles = []
        self.max_particles = max_particles
    
    def add_particle(self, x, y, color):
        """Add a new particle if under the limit"""
        if len(self.particles) < self.max_particles:
            self.particles.append(Particle(x, y, color))
    
    def add_explosion(self, x, y, count=20, colors=None):
        """Add multiple particles for explosion effect"""
        if colors is None:
            colors = [(255, 50, 150), (255, 200, 50), (50, 220, 255), (200, 50, 255)]
        
        for _ in range(min(count, self.max_particles - len(self.particles))):
            color = random.choice(colors)
            self.add_particle(x, y, color)
    
    def update_and_draw(self, frame):
        """Update all particles and draw them"""
        self.particles = [p for p in self.particles if p.update()]
        for particle in self.particles:
            particle.draw(frame)

class InkSplatter:
    """Ink splatter effect for Spiderman filter"""
    def __init__(self):
        self.splatters = []
    
    def add_splatter(self, x, y):
        """Add a new ink splatter"""
        splatter = {
            'x': x,
            'y': y,
            'lifetime': 8,
            'points': self._generate_blob_points(x, y)
        }
        self.splatters.append(splatter)
    
    def _generate_blob_points(self, cx, cy, num_points=8):
        """Generate random blob points for ink splatter"""
        points = []
        for i in range(num_points):
            angle = (2 * math.pi * i) / num_points
            radius = random.randint(10, 25)
            x = cx + int(radius * math.cos(angle))
            y = cy + int(radius * math.sin(angle))
            points.append([x, y])
        return np.array(points, dtype=np.int32)
    
    def update_and_draw(self, frame):
        """Update and draw all ink splatters"""
        self.splatters = [s for s in self.splatters if s['lifetime'] > 0]
        
        for splatter in self.splatters:
            alpha = splatter['lifetime'] / 8.0
            color = (int(220 * alpha), int(60 * alpha), int(140 * alpha))
            cv2.fillPoly(frame, [splatter['points']], color)
            splatter['lifetime'] -= 1
