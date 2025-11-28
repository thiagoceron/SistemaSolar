import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

JANELA_WIDTH = 1200
JANELA_HEIGHT = 800
FPS = 60

camera_pos = [0.0, 10.0, 30.0]
camera_yaw = -90.0
camera_pitch = -20.0
velocidade_movimento = 0.5
sensibilidade_mouse = 0.1

texturas = {}

def carregar_textura(nome_arquivo):
    path = f"texturas/{nome_arquivo}"
    try:
        image = pygame.image.load(path)
    except Exception as e:
        print(f"ALERTA: Falha ao carregar {path}. Usando cor sólida.")
        return None
        
    image_surface = pygame.transform.flip(image, False, True)
    image_data = pygame.image.tostring(image_surface, "RGB", 1)
    width = image_surface.get_width()
    height = image_surface.get_height()

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT) 
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, GL_RGB, GL_UNSIGNED_BYTE, image_data)
    return tex_id

def init():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    
    glLightfv(GL_LIGHT0, GL_POSITION, [0, 0, 0, 1])
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.1, 0.1, 0.1, 1])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.2, 1.2, 1.2, 1])

    global texturas
    arquivos = {
        'sol': 'sol.jpg', 'mercurio': 'mercurio.jpg', 'venus': 'venus.jpg',
        'terra': 'terra.jpg', 'lua': 'lua.jpg', 'marte': 'marte.jpg',
        'jupiter': 'jupiter.jpg', 'saturno': 'saturno.jpg', 'urano': 'urano.jpg',
        'netuno': 'netuno.jpg', 'aneis': 'aneis_saturno.png', 
        'estrelas': 'estrelas.jpg'
    }
    
    for chave, arquivo in arquivos.items():
        texturas[chave] = carregar_textura(arquivo)

def desenhar_esfera(raio, textura_id):
    if textura_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, textura_id)
        glColor3f(1, 1, 1)
    else:
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.8, 0.8, 0.8)

    quadric = gluNewQuadric()
    if textura_id:
        gluQuadricTexture(quadric, GL_TRUE)
    gluSphere(quadric, raio, 32, 32)
    gluDeleteQuadric(quadric)

def desenhar_fundo():
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    
    if texturas['estrelas']:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texturas['estrelas'])
    
    glPushMatrix()
    glTranslatef(camera_pos[0], camera_pos[1], camera_pos[2])
    
    quadric = gluNewQuadric()
    gluQuadricTexture(quadric, GL_TRUE)
    gluQuadricOrientation(quadric, GLU_INSIDE)  
    gluSphere(quadric, 80, 32, 32)
    gluDeleteQuadric(quadric)
    
    glPopMatrix()
    
    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)

def desenhar_aneis(raio_int, raio_ext, textura_id):
    if textura_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, textura_id)
    else:
        glDisable(GL_TEXTURE_2D)
    
    glDisable(GL_LIGHTING)
    quadric = gluNewQuadric()
    if textura_id: gluQuadricTexture(quadric, GL_TRUE)
    
    glPushMatrix()
    glRotatef(90, 1, 0, 0)
    gluDisk(quadric, raio_int, raio_ext, 32, 1)
    glPopMatrix()
    glEnable(GL_LIGHTING)
    gluDeleteQuadric(quadric)

class CorpoCeleste:
    def __init__(self, nome, raio, distancia, vel, tex_key):
        self.nome = nome
        self.raio = raio
        self.distancia = distancia
        self.vel = vel
        self.tex_key = tex_key
        self.angulo = 0

    def atualizar(self):
        self.angulo += self.vel
        if self.angulo >= 360: self.angulo -= 360

    def desenhar(self):
        glPushMatrix()
        glRotatef(self.angulo, 0, 1, 0)
        glTranslatef(self.distancia, 0, 0)
        
        glPushMatrix()
        glRotatef(self.angulo * 2, 0, 1, 0)
        glRotatef(-90, 1, 0, 0)
        desenhar_esfera(self.raio, texturas.get(self.tex_key))
        glPopMatrix()

        if self.nome == 'Terra':
            glPushMatrix()
            glRotatef(self.angulo * 12, 0, 1, 0)
            glTranslatef(self.raio + 0.5, 0, 0)
            desenhar_esfera(0.15, texturas.get('lua'))
            glPopMatrix()

        if self.nome == 'Saturno':
            desenhar_aneis(self.raio + 0.1, self.raio + 1.0, texturas.get('aneis'))

        glPopMatrix()

def processar_input(dt):
    global camera_pos, camera_yaw, camera_pitch
    keys = pygame.key.get_pressed()
    
    vel = velocidade_movimento 

    yaw_rad = math.radians(camera_yaw)
    
    if keys[pygame.K_w]:
        camera_pos[0] += math.cos(yaw_rad) * vel
        camera_pos[2] += math.sin(yaw_rad) * vel
    if keys[pygame.K_s]:
        camera_pos[0] -= math.cos(yaw_rad) * vel
        camera_pos[2] -= math.sin(yaw_rad) * vel
        
    if keys[pygame.K_a]:
        camera_pos[0] += math.sin(yaw_rad) * vel
        camera_pos[2] -= math.cos(yaw_rad) * vel
    if keys[pygame.K_d]:
        camera_pos[0] -= math.sin(yaw_rad) * vel
        camera_pos[2] += math.cos(yaw_rad) * vel
        
    if keys[pygame.K_SPACE]:
        camera_pos[1] += vel
    if keys[pygame.K_LSHIFT]:
        camera_pos[1] -= vel

    mouse_dx, mouse_dy = pygame.mouse.get_rel()
    
    camera_yaw += mouse_dx * sensibilidade_mouse
    camera_pitch -= mouse_dy * sensibilidade_mouse

    if camera_pitch > 89: camera_pitch = 89
    if camera_pitch < -89: camera_pitch = -89

def main():
    pygame.init()
    display = (JANELA_WIDTH, JANELA_HEIGHT)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Sistema Solar")
    
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)
    
    init()
    
    glMatrixMode(GL_PROJECTION)
    gluPerspective(45, (display[0]/display[1]), 0.1, 150.0)
    glMatrixMode(GL_MODELVIEW)
    
    planetas = [
        CorpoCeleste('Mercurio', 0.2, 3.0, 1.5, 'mercurio'),
        CorpoCeleste('Venus', 0.4, 5.0, 1.2, 'venus'),
        CorpoCeleste('Terra', 0.45, 7.0, 1.0, 'terra'),
        CorpoCeleste('Marte', 0.35, 9.0, 0.8, 'marte'),
        CorpoCeleste('Jupiter', 1.2, 13.0, 0.4, 'jupiter'),
        CorpoCeleste('Saturno', 1.0, 17.0, 0.3, 'saturno'),
        CorpoCeleste('Urano', 0.8, 21.0, 0.2, 'urano'),
        CorpoCeleste('Netuno', 0.8, 24.0, 0.1, 'netuno')
    ]

    clock = pygame.time.Clock()
    
    while True:
        dt = clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return

        processar_input(dt)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        rad_yaw = math.radians(camera_yaw)
        rad_pitch = math.radians(camera_pitch)
        
        look_x = camera_pos[0] + (math.cos(rad_yaw) * math.cos(rad_pitch))
        look_y = camera_pos[1] + math.sin(rad_pitch)
        look_z = camera_pos[2] + (math.sin(rad_yaw) * math.cos(rad_pitch))
        
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
                  look_x, look_y, look_z,
                  0, 1, 0)
        
        desenhar_fundo()

        glPushMatrix()
        glMaterialfv(GL_FRONT, GL_EMISSION, [1.0, 1.0, 0.0, 1.0])
        glLightfv(GL_LIGHT0, GL_POSITION, [0, 0, 0, 1])
        glRotatef(-90, 1, 0, 0)
        desenhar_esfera(1.5, texturas.get('sol'))
        glMaterialfv(GL_FRONT, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
        glPopMatrix()

        for p in planetas:
            p.atualizar()
            p.desenhar()

        pygame.display.flip()

if __name__ == "__main__":
    main()