# pip install pygame PyOpenGL arabic-reshaper python-bidi
import math
import pygame
import arabic_reshaper
from bidi.algorithm import get_display
from OpenGL.GL import *
from OpenGL.GLU import *

# Simplified geographic outline, north up
raw = [(81.5,415.3),(80.1,414.7),(90.2,402.6),(89.1,369.8),(107.5,326),(148.4,295.9),(136.1,264.5),(102.4,260.4),(95.4,199.2),(113.7,166.3),(133.8,148.8),(153.9,131.2),(158,86.6),(182.5,102.2),(265.1,79.9),(305,95),(366.7,94.7),(453,64.7),(493.4,66.1),(578.7,53.6),(540.3,103.5),(499.2,123.3),(506.3,181.7),(478,278.5),(311.9,361.7),(165.1,447)]
P=[((x-329)/100,(250-y)/100) for x,y in raw]
D=.24

def clip(poly, y, above):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ia=(a[1]>=y) if above else (a[1]<=y)
        ib=(b[1]>=y) if above else (b[1]<=y)
        if ia: out.append(a)
        if ia!=ib:
            t=(y-a[1])/(b[1]-a[1]); out.append((a[0]+t*(b[0]-a[0]),y))
    return out

def face(poly,z,color):
    # GLU tessellator handles concave outlines.
    t=gluNewTess(); gluTessCallback(t,GLU_TESS_BEGIN,glBegin); gluTessCallback(t,GLU_TESS_END,glEnd); gluTessCallback(t,GLU_TESS_VERTEX,glVertex3dv)
    gluTessCallback(t,GLU_TESS_COMBINE,lambda coords,data,weights: coords)
    glColor3f(*color); gluTessBeginPolygon(t,None); gluTessBeginContour(t)
    verts=[(x,y,z) for x,y in poly]
    for v in verts: gluTessVertex(t,v,v)
    gluTessEndContour(t); gluTessEndPolygon(t); gluDeleteTess(t)

def star(x,y,z):
    glColor3f(.8,.025,.07); glBegin(GL_TRIANGLE_FAN); glVertex3f(x,y,z)
    for i in range(11):
        a=math.pi/2+i*math.pi/5; r=.23 if i%2==0 else .095
        glVertex3f(x+r*math.cos(a),y+r*math.sin(a),z)
    glEnd()

def model():
    lo=-.66; hi=.66
    for z in (-D,D):
        face(clip(P,hi,True),z,(.0,.46,.25))
        face(clip(clip(P,hi,False),lo,True),z,(.97,.97,.94))
        face(clip(P,lo,False),z,(.035,.035,.045))
        for x in (-1.43,-.48,.47): star(x,.03,z+(.006 if z>0 else -.006))
    glBegin(GL_QUADS)
    for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
        v=.65+.35*math.sin(i*1.7)**2; glColor3f(v,.76*v,.32*v)
        for x,y,z in [(a[0],a[1],-D),(b[0],b[1],-D),(b[0],b[1],D),(a[0],a[1],D)]: glVertex3f(x,y,z)
    glEnd()
    glColor3f(1,.83,.43); glLineWidth(3)
    for z in (-D-.002,D+.002):
        glBegin(GL_LINE_LOOP)
        for x,y in P: glVertex3f(x,y,z)
        glEnd()

def text_texture(text,size):
    font=pygame.font.SysFont('arial',size,bold=True)
    surf=font.render(get_display(arabic_reshaper.reshape(text)) if any('\u0600' <= c <= '\u06ff' for c in text) else text,True,(255,213,125)); w,h=surf.get_size(); tex=glGenTextures(1); glBindTexture(GL_TEXTURE_2D,tex)
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR); glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,w,h,0,GL_RGBA,GL_UNSIGNED_BYTE,pygame.image.tostring(surf,'RGBA',True)); return tex,w,h

def label(item,y):
    tex,w,h=item; x=(900-w)/2; glBindTexture(GL_TEXTURE_2D,tex); glBegin(GL_QUADS)
    for u,v,a,b in [(0,0,x,y),(1,0,x+w,y),(1,1,x+w,y+h),(0,1,x,y+h)]: glTexCoord2f(u,v); glVertex2f(a,b)
    glEnd()

pygame.init(); pygame.display.set_mode((900,760),pygame.DOUBLEBUF|pygame.OPENGL); pygame.display.set_caption('سوريا | 8/12 | الذكرى الثانية للتحرير')
glClearColor(.006,.008,.012,1); glEnable(GL_DEPTH_TEST)
top=text_texture('الذكرى الثانية للتحرير',32); bottom=text_texture('8/12',64); year=text_texture('2024 - 2026',24)
clock=pygame.time.Clock(); angle=0; running=True
while running:
    dt=clock.tick(60)/1000
    for e in pygame.event.get():
        if e.type==pygame.QUIT or (e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE): running=False
    angle=(angle+28*dt)%360
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT); glMatrixMode(GL_PROJECTION); glLoadIdentity(); gluPerspective(38,900/760,.1,100)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity(); glTranslatef(0,.15,-10); glRotatef(8,1,0,0); glRotatef(angle,0,1,0); model()
    glMatrixMode(GL_PROJECTION); glLoadIdentity(); glOrtho(0,900,0,760,-1,1); glMatrixMode(GL_MODELVIEW); glLoadIdentity()
    glDisable(GL_DEPTH_TEST); glEnable(GL_TEXTURE_2D); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA); glColor3f(1,1,1)
    label(top,675); label(bottom,65); label(year,30)
    glDisable(GL_TEXTURE_2D); glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST); pygame.display.flip()
pygame.quit()
