from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time


game_state = "menu"  
difficulty = "easy"
selected_player = "naruto"
camera_mode = "third_person"  
cheat_mode = False
sage_mode = False
sage_mode_timer = 0
sage_mode_duration = 420  
game_paused = False
environment_color = (0.2, 0.3, 0.5)
rain_enabled = False


camera_pos = [0, 500, 500]
camera_angle_h = 0  
camera_angle_v = 0  
camera_distance = 200  
camera_height = 100   
fovY = 120
grid_len = 600


player_pos = [0, 0, 30]
player_angle = 0
player_health = 5
player_lying = False
weapon_type = "kunai"  
power_up_points = 0


game_score = 0
highest_score = 0
weapons_missed = 0  
enemies_killed = 0


bullets = []
enemies = []
power_ups = []
rain_drops = []


enemy_limits = {"easy": 5, "medium": 7, "hard": 10}


enemy_scale_time = 0
message_timer = 0
message_text = ""

def get_hand_position():

    
    hand_offset_x = 15 
    hand_offset_y = 0
    hand_offset_z = 40  
    
    
    arm_length = 30
    
    
    cos_angle = math.cos(math.radians(player_angle))
    sin_angle = math.sin(math.radians(player_angle))
    
    
    shoulder_x = player_pos[0] + hand_offset_x * cos_angle - hand_offset_y * sin_angle
    shoulder_y = player_pos[1] + hand_offset_x * sin_angle + hand_offset_y * cos_angle
    shoulder_z = player_pos[2] + hand_offset_z
    
    
    hand_x = shoulder_x + arm_length * cos_angle
    hand_y = shoulder_y + arm_length * sin_angle
    hand_z = shoulder_z
    
    return [hand_x, hand_y, hand_z]

class Bullet:
    def __init__(self, pos, angle, weapon_type):
        self.pos = list(pos)
        self.angle = angle
        self.weapon_type = weapon_type
        self.active = True
        
        
        if weapon_type == "kunai":
            self.speed = 20
            self.damage = 1
        elif weapon_type == "shuriken":
            self.speed = 12
            self.damage = 2
        elif weapon_type == "rasengan":
            self.speed = 15
            self.damage = 3
        else:
            self.speed = 10
            self.damage = 1
        
    def update(self):
        if self.active:
            self.pos[0] += self.speed * math.cos(math.radians(self.angle))
            self.pos[1] += self.speed * math.sin(math.radians(self.angle))
            
            
            if abs(self.pos[0]) > grid_len or abs(self.pos[1]) > grid_len:
                self.active = False

class Enemy:
    def __init__(self, pos, enemy_type="black"):
        self.pos = list(pos)
        self.enemy_type = enemy_type
        self.health = 3 if enemy_type == "black" else 1
        self.max_health = self.health
        self.speed = 0.5
        self.scale = 1.0
        self.active = True
        
    def update(self):
        if self.active and not game_paused:
          
            dx = player_pos[0] - self.pos[0]
            dy = player_pos[1] - self.pos[1]
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                self.pos[0] += (dx / dist) * self.speed
                self.pos[1] += (dy / dist) * self.speed
            
      
            global enemy_scale_time
            self.scale = 1.0 + 0.3 * math.sin(enemy_scale_time * 0.1 + self.pos[0] * 0.01)

class PowerUp:
    def __init__(self, pos):
        self.pos = list(pos)
        self.active = True
        self.rotation = 0
        
    def update(self):
        self.rotation += 2

class RainDrop:
    def __init__(self):
        self.x = random.uniform(-grid_len, grid_len)
        self.y = random.uniform(-grid_len, grid_len)
        self.z = random.uniform(200, 500)
        self.speed = random.uniform(8, 15)  
        self.length = random.uniform(15, 25) 
        
    def update(self):
        self.z -= self.speed
        if self.z < 0:
            self.z = random.uniform(200, 500)
            self.x = random.uniform(-grid_len, grid_len)
            self.y = random.uniform(-grid_len, grid_len)

def clamp_player_position():
    
    global player_pos
    boundary = grid_len  
    
    if player_pos[0] > boundary:
        player_pos[0] = boundary
    elif player_pos[0] < -boundary:
        player_pos[0] = -boundary
        
    if player_pos[1] > boundary:
        player_pos[1] = boundary
    elif player_pos[1] < -boundary:
        player_pos[1] = -boundary

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):  # type: ignore
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_hud():
    
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    
    glColor3f(1, 0, 0)
    health_width = 500 * (player_health / 5)  
    glBegin(GL_QUADS)
    glVertex2f(10, 740)
    glVertex2f(10 + health_width, 740)
    glVertex2f(10 + health_width, 780)  
    glVertex2f(10, 780)
    glEnd()
    
    
    glColor3f(1, 1, 1)
    glBegin(GL_LINE_LOOP)
    glVertex2f(10, 740)
    glVertex2f(510, 740)  
    glVertex2f(510, 780)  
    glVertex2f(10, 780)
    glEnd()
    
    
    draw_text(10, 720, f"Health: {player_health}")
    draw_text(10, 700, f"Score: {game_score}")
    draw_text(10, 680, f"High Score: {highest_score}")
    draw_text(10, 660, f"Weapon Miss: {weapons_missed}")  
    draw_text(10, 640, f"Power: {power_up_points}")
    draw_text(10, 620, f"Difficulty: {difficulty.upper()}")
    
    
    draw_text(750, 720, "Camera Controls:")
    draw_text(750, 700, "UP/DOWN: Height")
    draw_text(750, 680, "LEFT/RIGHT: Angle")
    draw_text(750, 660, "Right Click: Mode")
    
    
    if message_timer > 0:
        glColor3f(1, 1, 0)
        draw_text(400, 400, message_text, GLUT_BITMAP_TIMES_ROMAN_24)  # type: ignore
    
    
    if sage_mode:
        glColor3f(0, 1, 1)
        time_remaining = sage_mode_timer / 60.0  
        draw_text(800, 750, f"SAGE MODE: {time_remaining:.1f}s", GLUT_BITMAP_HELVETICA_18)  # type: ignore
    
    
    if game_paused:
        glColor3f(1, 1, 0)
        draw_text(450, 50, "PAUSED - Press P to Resume")
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_menu():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    
    draw_text(350, 600, "NINJA NO-NONSENSE", GLUT_BITMAP_TIMES_ROMAN_24)  # type: ignore
    
    
    draw_text(400, 450, "EASY MODE", GLUT_BITMAP_HELVETICA_18)  # type: ignore
    draw_text(400, 400, "MEDIUM MODE", GLUT_BITMAP_HELVETICA_18)  # type: ignore
    draw_text(400, 350, "HARD MODE", GLUT_BITMAP_HELVETICA_18)  # type: ignore
    
    draw_text(300, 200, "Press 1 for Easy, 2 for Medium, 3 for Hard")
    
    glutSwapBuffers()

def draw_player_select():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    draw_text(400, 600, "SELECT NINJA", GLUT_BITMAP_TIMES_ROMAN_24)  # type: ignore
    draw_text(450, 450, "NARUTO", GLUT_BITMAP_HELVETICA_18)  # type: ignore
    draw_text(450, 400, "MINATO", GLUT_BITMAP_HELVETICA_18)  # type: ignore
    
    draw_text(300, 200, "Press N for Naruto, M for Minato")
    
    glutSwapBuffers()

def draw_grid():
    grid_size = 100
    for x in range(-6, 7):
        for y in range(-6, 7):
            glPushMatrix()
            glTranslatef(x * grid_size, y * grid_size, 0)
            
            if (x + y) % 2 == 0:
                glColor3f(0.4, 0.3, 0.2)  
            else:
                glColor3f(0.6, 0.5, 0.3)  
            
            glBegin(GL_QUADS)
            glVertex3f(-grid_size/2, -grid_size/2, 0)
            glVertex3f(grid_size/2, -grid_size/2, 0)
            glVertex3f(grid_size/2, grid_size/2, 0)
            glVertex3f(-grid_size/2, grid_size/2, 0)
            glEnd()
            
           
            glColor3f(0.2, 0.1, 0.1)
            glBegin(GL_LINE_LOOP)
            glVertex3f(-grid_size/2, -grid_size/2, 0)
            glVertex3f(grid_size/2, -grid_size/2, 0)
            glVertex3f(grid_size/2, grid_size/2, 0)
            glVertex3f(-grid_size/2, grid_size/2, 0)
            glEnd()
            
            glPopMatrix()

   
    boundary_height = 80  
    boundary_thickness = 10 
    grid_edge = (6 * grid_size) + (grid_size//2.25) 

    glColor3f(0.3, 0.2, 0.1)  
    glPushMatrix()
    glTranslatef(grid_edge, 0, boundary_height / 2)
    glScalef(boundary_thickness, grid_edge * 2, boundary_height)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.3, 0.2, 0.1)
    glPushMatrix()
    glTranslatef(0, grid_edge, boundary_height / 2)
    glScalef(grid_edge * 2, boundary_thickness, boundary_height)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.3, 0.2, 0.1)  
    glPushMatrix()
    glTranslatef(0, -grid_edge, boundary_height / 2)
    glScalef(grid_edge * 2, boundary_thickness, boundary_height)
    glutSolidCube(1)
    glPopMatrix()

def draw_boundary():
    grid_size = 100
    boundary_height = 80  
    boundary_thickness = 10 
    grid_edge = (6 * grid_size) + (grid_size//2.25) 
  
    glColor3f(0.3, 0.2, 0.1)  
    glPushMatrix()
    glTranslatef(-grid_edge, 0, boundary_height / 2)
    glScalef(boundary_thickness, grid_edge * 2, boundary_height)
    glutSolidCube(1)
    glPopMatrix()
    
def draw_player():
    if player_lying:
        glPushMatrix()
        glTranslatef(player_pos[0], player_pos[1], 10)
        glRotatef(90, 1, 0, 0)  
        glColor3f(1, 0.5, 0) if selected_player == "naruto" else glColor3f(1, 1, 0)
        gluCylinder(gluNewQuadric(), 20, 20, 60, 8, 8)
        glPopMatrix()
    else:
        glPushMatrix()
        glTranslatef(player_pos[0], player_pos[1], player_pos[2])
        glRotatef(player_angle, 0, 0, 1)
        
        
        glColor3f(1, 0.5, 0) if selected_player == "naruto" else glColor3f(1, 1, 0)
        gluCylinder(gluNewQuadric(), 15, 15, 50, 8, 8)
        

        glPushMatrix()
        glTranslatef(0, 0, 60)
        glColor3f(1, 0.8, 0.6)  
        glutSolidSphere(12, 8, 8)
        glPopMatrix()
        

        glColor3f(1, 0.8, 0.6) 
        
       
        glPushMatrix()
        glTranslatef(15, 0, 50)  
        glRotatef(90, 0, 1, 0)   
        gluCylinder(gluNewQuadric(), 5, 5, 30, 6, 6)
        
      
        glTranslatef(0, 0, 30)   
        glColor3f(1, 0.8, 0.6)   
        glutSolidSphere(6, 8, 8)
        glPopMatrix()
        
      
        glColor3f(1, 0.8, 0.6) 
        glPushMatrix()
        glTranslatef(-15, 0, 40)  
        glRotatef(180, 1, 0, 0)   
        gluCylinder(gluNewQuadric(), 5, 5, 30, 6, 6)
        
        
        glTranslatef(0, 0, 30)  
        glColor3f(1, 0.8, 0.6)  
        glutSolidSphere(6, 8, 8)
        glPopMatrix()
        
      
        glColor3f(0.2, 0.2, 0.8)  
     
        glPushMatrix()
        glTranslatef(8, 0, 0)
        glRotatef(180, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 7, 7, 50, 6, 6)
        glPopMatrix()
        
    
        glPushMatrix()
        glTranslatef(-8, 0, 0)
        glRotatef(180, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 7, 7, 50, 6, 6)
        glPopMatrix()
        
        glPopMatrix()

def draw_kunai(pos):
    glPushMatrix()
    glTranslatef(pos[0], pos[1], pos[2])
    glColor3f(0.7, 0.7, 0.8)  
    
  
    glBegin(GL_TRIANGLES)
    glVertex3f(24, 0, 0)      
    glVertex3f(-12, -12, 0)   
    glVertex3f(-12, 12, 0)    
    glEnd()
    
   
    glBegin(GL_QUADS)
    glVertex3f(-12, -3, 0)   
    glVertex3f(-12, 3, 0)     
    glVertex3f(-36, 3, 0)     
    glVertex3f(-36, -3, 0)    
    glEnd()
    
    glPopMatrix()

def draw_shuriken(pos):
    glPushMatrix()
    glTranslatef(pos[0], pos[1], pos[2])
    glColor3f(0.7, 0.7, 0.8)  
    
   
    glBegin(GL_TRIANGLES)
    for i in range(5):
        angle1 = i * 72 * math.pi / 180
        angle2 = (i + 1) * 72 * math.pi / 180
        
        
        x1 = 24 * math.cos(angle1) 
        y1 = 24 * math.sin(angle1)
        x2 = 24 * math.cos(angle2)
        y2 = 24 * math.sin(angle2)
        
     
        inner_angle = (i + 0.5) * 72 * math.pi / 180
        x_inner = 12 * math.cos(inner_angle)  
        y_inner = 12 * math.sin(inner_angle)
        
        glVertex3f(0, 0, 0)
        glVertex3f(x1, y1, 0)
        glVertex3f(x_inner, y_inner, 0)
        
        glVertex3f(0, 0, 0)
        glVertex3f(x_inner, y_inner, 0)
        glVertex3f(x2, y2, 0)
    glEnd()
    
    glPopMatrix()

def draw_enemy(enemy):
    glPushMatrix()
    glTranslatef(enemy.pos[0], enemy.pos[1], 20)
    
   
    if sage_mode:
        glColor3f(1, 1, 1)
        glutWireSphere(25 * enemy.scale + 2, 10, 10)
    
    
    if enemy.enemy_type == "black":
        glColor3f(0.2, 0.2, 0.2)
    else:  
        glColor3f(0.8, 0.2, 0.2)
    
    glutSolidSphere(25 * enemy.scale, 10, 10)
    
   
    glTranslatef(0, 0, 40)
    glColor3f(1, 0, 0)
    glBegin(GL_QUADS)
    health_width = 50 * (enemy.health / enemy.max_health) 
    glVertex3f(-25, -5, 0) 
    glVertex3f(-25 + health_width, -5, 0)
    glVertex3f(-25 + health_width, 5, 0)  
    glVertex3f(-25, 5, 0)
    glEnd()
    
    
    glColor3f(1, 1, 1)
    glBegin(GL_LINE_LOOP)
    glVertex3f(-25, -5, 0) 
    glVertex3f(25, -5, 0)  
    glVertex3f(25, 5, 0)   
    glVertex3f(-25, 5, 0)
    glEnd()
    
    glPopMatrix()

def draw_power_up(power_up):
    glPushMatrix()
    glTranslatef(power_up.pos[0], power_up.pos[1], 15)
    glRotatef(power_up.rotation, 0, 0, 1)
    glColor3f(1, 1, 0)  
    glutSolidSphere(8, 8, 8)
    glPopMatrix()

def draw_rain():
    if rain_enabled:
        glColor3f(0.2, 0.4, 1.0)  
        glBegin(GL_LINES)
        for drop in rain_drops:
            glVertex3f(drop.x, drop.y, drop.z)
            glVertex3f(drop.x, drop.y, drop.z - drop.length) 
        glEnd()

def draw_inventory():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    

    glColor3f(0.3, 0.3, 0.3)
    glBegin(GL_QUADS)
    glVertex2f(300, 50)
    glVertex2f(700, 50)
    glVertex2f(700, 100)
    glVertex2f(300, 100)
    glEnd()
    
    glColor3f(1, 1, 1)
    glBegin(GL_LINES)
    glVertex2f(433, 50)
    glVertex2f(433, 100)
    glVertex2f(566, 50)
    glVertex2f(566, 100)
    glEnd()
    
 
    glColor3f(1, 1, 1)  
    if weapon_type == "kunai":
        draw_text(320, 70, "Shuriken")  
    else:
        draw_text(330, 70, "Kunai")     
    
    
    glColor3f(1, 1, 1) 
    draw_text(440, 70, "Regeneration")
    
   
    glColor3f(1, 1, 1) 
    if selected_player == "naruto":
        draw_text(580, 70, "Rasengan")
    else:
        draw_text(570, 70, "Flying Raijin")
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_pause_menu():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glColor4f(0, 0, 0, 0.7)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()

    
    glColor3f(1, 1, 1)
    draw_text(450, 500, "GAME PAUSED", GLUT_BITMAP_TIMES_ROMAN_24)  # type: ignore
    draw_text(400, 450, "Press P to Resume")
    draw_text(400, 420, "Press R to Restart")
    draw_text(400, 390, "Press ESC to Main Menu")
    
    draw_text(400, 330, f"Current Score: {game_score}")
    draw_text(400, 310, f"Health: {player_health}")
    draw_text(400, 290, f"Power Points: {power_up_points}")
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def spawn_enemy():
    global enemies
    
    current_enemies = len([e for e in enemies if e.active])
    max_enemies = enemy_limits[difficulty]
    
    if current_enemies < max_enemies:
        side = random.randint(0, 3)
        if side == 0:  
            pos = [random.uniform(-grid_len, grid_len), grid_len, 20]
        elif side == 1:  
            pos = [grid_len, random.uniform(-grid_len, grid_len), 20]
        elif side == 2:  
            pos = [random.uniform(-grid_len, grid_len), -grid_len, 20]
        else:
            pos = [-grid_len, random.uniform(-grid_len, grid_len), 20]
        
        enemy_type = "red" if random.random() < 0.3 else "black"
        enemies.append(Enemy(pos, enemy_type))

def fire_bullet():
    global bullets, weapons_missed  
    

    hand_pos = get_hand_position()
    
    if weapon_type == "kunai":
        bullets.append(Bullet(hand_pos, player_angle, "kunai"))
        weapons_missed += 1  
    else:
        bullets.append(Bullet(hand_pos, player_angle, "shuriken"))
        weapons_missed += 1 

def use_special_ability():
    global power_up_points, player_pos
    
    if power_up_points >= 5:
        power_up_points -= 5
        
        if selected_player == "naruto":
           
            hand_pos = get_hand_position()
            bullets.append(Bullet(hand_pos, player_angle, "rasengan"))
        else:
            
            player_pos[0] = random.uniform(-grid_len/2, grid_len/2)
            player_pos[1] = random.uniform(-grid_len/2, grid_len/2)
            clamp_player_position()  

def activate_sage_mode():
    global sage_mode, cheat_mode, sage_mode_timer, power_up_points
    sage_mode = True
    cheat_mode = True
    sage_mode_timer = sage_mode_duration
    power_up_points = 0 

def check_sage_mode_timer():
    global sage_mode, cheat_mode, sage_mode_timer
    if sage_mode and sage_mode_timer > 0:
        sage_mode_timer -= 1
        if sage_mode_timer <= 0:
            sage_mode = False
            cheat_mode = False

def auto_fire_cheat():
    if cheat_mode and sage_mode:
        for enemy in enemies:
            if enemy.active:
              
                dx = enemy.pos[0] - player_pos[0]
                dy = enemy.pos[1] - player_pos[1]
                angle = math.degrees(math.atan2(dy, dx))
                
            
                bullets.append(Bullet([player_pos[0], player_pos[1], player_pos[2]], angle, "kunai"))

def check_collisions():
    global game_score, player_health, power_up_points, enemies_killed, message_timer, message_text, weapons_missed
    
 
    for bullet in bullets[:]:
        if not bullet.active:
            continue
            
        for enemy in enemies[:]:
            if not enemy.active:
                continue
                
            dx = bullet.pos[0] - enemy.pos[0]
            dy = bullet.pos[1] - enemy.pos[1]
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist < 25:  
                bullet.active = False
                enemy.health -= bullet.damage  
                
                if bullet.weapon_type in ["shuriken", "kunai"] and weapons_missed > 0:
                    weapons_missed -= 1
                
                if enemy.health <= 0:
                    enemy.active = False
                    enemies_killed += 1
                    
                  
                    if enemy.enemy_type == "black":
                        game_score += 3
                    else:
                        game_score -= 1
                    
                   
                    message_text = "Dattebayo!"
                    message_timer = 60
                    
                   
                    power_ups.append(PowerUp([enemy.pos[0], enemy.pos[1], 10]))
                
                break
    
    
    for enemy in enemies:
        if enemy.active:
            dx = player_pos[0] - enemy.pos[0]
            dy = player_pos[1] - enemy.pos[1]
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist < 35:  
                player_health -= 1
                enemy.active = False
                if player_health <= 0:
                    game_over()
    

    for power_up in power_ups[:]:
        if power_up.active:
            dx = player_pos[0] - power_up.pos[0]
            dy = player_pos[1] - power_up.pos[1]  
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist < 35:  
                power_up.active = False
                power_up_points += 1
                power_ups.remove(power_up)

def game_over():
    global game_state, player_lying, highest_score
    
    game_state = "game_over"
    player_lying = True
    
    if game_score > highest_score:
        highest_score = game_score

def reset_game():
    global player_health, game_score, weapons_missed, power_up_points  
    global bullets, enemies, power_ups, player_lying, sage_mode, cheat_mode
    global player_pos, player_angle, enemies_killed, message_timer, sage_mode_timer
    global game_paused, camera_angle_h, camera_angle_v, camera_distance, camera_height
    
    player_health = 5
    game_score = 0
    weapons_missed = 0  
    power_up_points = 0
    enemies_killed = 0
    message_timer = 0
    sage_mode_timer = 0
    game_paused = False  
    

    camera_angle_h = 0
    camera_angle_v = 0
    camera_distance = 200
    camera_height = 100
    
    bullets.clear()
    enemies.clear()
    power_ups.clear()
    
    player_lying = False
    sage_mode = False
    cheat_mode = False
    player_pos = [0, 0, 30]
    player_angle = 0

def setupCamera():
    global camera_distance, camera_height
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if camera_mode == "first_person":

        cam_x = player_pos[0] + 30 * math.cos(math.radians(player_angle))
        cam_y = player_pos[1] + 30 * math.sin(math.radians(player_angle))
        look_x = player_pos[0] + 100 * math.cos(math.radians(player_angle))
        look_y = player_pos[1] + 100 * math.sin(math.radians(player_angle))
        gluLookAt(cam_x, cam_y, player_pos[2] + 20,
                  look_x, look_y, player_pos[2] + 20,
                  0, 0, 1)
    else:

        cam_x = player_pos[0] - camera_distance * math.cos(math.radians(player_angle + camera_angle_h))
        cam_y = player_pos[1] - camera_distance * math.sin(math.radians(player_angle + camera_angle_h))
        cam_z = player_pos[2] + camera_height + camera_angle_v * 5 
        
        gluLookAt(cam_x, cam_y, cam_z,
                  player_pos[0], player_pos[1], player_pos[2],
                  0, 0, 1)

def update_game():
    global enemy_scale_time, message_timer
    
    if game_state != "playing" or game_paused:
        return
    
    enemy_scale_time += 1
    
    if message_timer > 0:
        message_timer -= 1
    

    check_sage_mode_timer()
    
   
    for bullet in bullets[:]:
        bullet.update()
        if not bullet.active:
            bullets.remove(bullet)
    
 
    for enemy in enemies:
        enemy.update()
    
 
    for power_up in power_ups:
        power_up.update()
    
 
    for drop in rain_drops:
        drop.update()
    
 
    if power_up_points >= 15 and not sage_mode:
        activate_sage_mode()
    
  
    if cheat_mode and sage_mode:
        if len(bullets) < 20: 
            auto_fire_cheat()
    
   
    if random.random() < 0.02:
        spawn_enemy()
    
 
    check_collisions()
    
  
    if weapons_missed >= 10:  
        game_over()

def keyboardListener(key, x, y):
    global game_state, difficulty, selected_player, player_pos, player_angle
    global weapon_type, power_up_points, player_health, environment_color
    global rain_enabled, rain_drops, game_paused
    
    if game_state == "menu":
        if key == b'1':
            difficulty = "easy"
            game_state = "player_select"
        elif key == b'2':
            difficulty = "medium"
            game_state = "player_select"
        elif key == b'3':
            difficulty = "hard"
            game_state = "player_select"
    
    elif game_state == "player_select":
        if key == b'n':
            selected_player = "naruto"
            game_state = "playing"
            reset_game()
        elif key == b'm':
            selected_player = "minato"
            game_state = "playing"
            reset_game()
    
    elif game_state == "playing":
       
        if key == b'w': 
            new_x = player_pos[0] + 10 * math.cos(math.radians(player_angle))
            new_y = player_pos[1] + 10 * math.sin(math.radians(player_angle))
            player_pos[0] = new_x
            player_pos[1] = new_y
            clamp_player_position()
        elif key == b's':  
            new_x = player_pos[0] - 10 * math.cos(math.radians(player_angle))
            new_y = player_pos[1] - 10 * math.sin(math.radians(player_angle))
            player_pos[0] = new_x
            player_pos[1] = new_y
            clamp_player_position()
        elif key == b'a':  
            new_x = player_pos[0] + 10 * math.cos(math.radians(player_angle + 90))
            new_y = player_pos[1] + 10 * math.sin(math.radians(player_angle + 90))
            player_pos[0] = new_x
            player_pos[1] = new_y
            clamp_player_position()
        elif key == b'd':  
            new_x = player_pos[0] + 10 * math.cos(math.radians(player_angle - 90))
            new_y = player_pos[1] + 10 * math.sin(math.radians(player_angle - 90))
            player_pos[0] = new_x
            player_pos[1] = new_y
            clamp_player_position()
        
      
        elif key == b'1':
            weapon_type = "shuriken" if weapon_type == "kunai" else "kunai"
        
       
        elif key == b'4':
            pass 
        elif key == b'2':
            if power_up_points >= 2:
                power_up_points -= 2
                if player_health < 5:
                    player_health += 1
        
      
        elif key == b'3':
            use_special_ability()
        
    
        elif key == b'c':
            global cheat_mode
            cheat_mode = not cheat_mode
        
       
        elif key == b'm':
            environment_color = (random.random(), random.random(), random.random())
        elif key == b'n':
            rain_enabled = not rain_enabled
            if rain_enabled and len(rain_drops) == 0:
                rain_drops = [RainDrop() for _ in range(100)]
        
    
        elif key == b'p':
            game_paused = not game_paused
        
       
        elif key == b'r':
            game_state = "playing"
            reset_game()
        
      
        elif key == b'\x1b': 
            if game_paused:
                game_state = "menu"
                reset_game()
    
    elif game_state == "game_over":
        if key == b'r':
            game_state = "menu"
            reset_game()

def specialKeyListener(key, x, y):
    global camera_pos, camera_angle_h, camera_angle_v, player_angle, camera_distance, camera_height
    
    if game_state == "playing":
      
        if key == GLUT_KEY_LEFT:
            if camera_mode == "third_person":
                camera_angle_h += 10  
            else:
                player_angle += 5  
        elif key == GLUT_KEY_RIGHT:
            if camera_mode == "third_person":
                camera_angle_h -= 10 
            else:
                player_angle -= 5  
        
     
        elif key == GLUT_KEY_UP:
            if camera_mode == "third_person":
                camera_height += 20 
                if camera_height > 400:
                    camera_height = 400
            else:
                camera_angle_v += 5
                if camera_angle_v > 45:
                    camera_angle_v = 45
        elif key == GLUT_KEY_DOWN:
            if camera_mode == "third_person":
                camera_height -= 20 
                if camera_height < 20:
                    camera_height = 20
            else:
                camera_angle_v -= 5
                if camera_angle_v < -45:
                    camera_angle_v = -45

def mouseListener(button, state, x, y):
    global camera_mode
    
    if game_state == "playing":
       
        if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
            fire_bullet()
        
     
        elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
            camera_mode = "first_person" if camera_mode == "third_person" else "third_person"

def idle():
    update_game()
    glutPostRedisplay()

def showScreen():
    global environment_color
    
    if game_state == "menu":
        draw_menu()
        return
    elif game_state == "player_select":
        draw_player_select()
        return
    elif game_state == "game_over":
        draw_game_over()
        return
    
   
    glClearColor(environment_color[0], environment_color[1], environment_color[2], 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()
        
    draw_grid()
    draw_rain()
      
    for enemy in enemies:
        if enemy.active:
            draw_enemy(enemy)
    
    draw_player()

    for bullet in bullets:
        if bullet.active:
            glPushMatrix()
            glTranslatef(bullet.pos[0], bullet.pos[1], bullet.pos[2])
            glRotatef(bullet.angle, 0, 0, 1)
            
            if bullet.weapon_type == "kunai":
                draw_kunai([0, 0, 0])
            elif bullet.weapon_type == "shuriken":
                draw_shuriken([0, 0, 0])
            elif bullet.weapon_type == "rasengan":
                glColor3f(0, 0.5, 1) 
                glutSolidSphere(25, 25, 25)  
            
            glPopMatrix()
    
   
    for power_up in power_ups:
        if power_up.active:
            draw_power_up(power_up)
    
    draw_boundary()

    draw_hud()
    draw_inventory()
    
  
    if game_paused:
        draw_pause_menu()
    
    
    glutSwapBuffers()

def draw_game_over():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    draw_text(400, 500, "GAME OVER", GLUT_BITMAP_TIMES_ROMAN_24) # type: ignore
    draw_text(350, 450, f"Final Score: {game_score}")
    draw_text(350, 420, f"High Score: {highest_score}")
    draw_text(350, 390, f"Enemies Defeated: {enemies_killed}")
    
    if player_health <= 0:
        draw_text(350, 360, "Reason: Health reached zero")
    elif weapons_missed >= 10: 
        draw_text(350, 360, "Reason: Too many weapons missed")
    
    draw_text(350, 300, "Press R to return to menu")
    
    glutSwapBuffers()

def main():
    global rain_drops
    rain_drops = [RainDrop() for _ in range(100)]
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Ninja No-Nonsense")
    glClearColor(0.2, 0.3, 0.5, 1.0)
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()