"""Quiet District: a calm, rainy, PS1-style walk through an abandoned city.  Run:  python calm_city.py"""
import math, random, sys
from array import array
from pathlib import Path
import pygame, moderngl

pygame.mixer.pre_init(44100, -16, 2, 1024)
pygame.init()
W, H = 960, 720       # window
STALK_VOLUME = 0.5     # unseen footsteps: 0 = off, 1 = loud
STEP_VOLUME = 0.35     # footsteps: 0 = silent, 1 = full
RAIN_VOLUME = 0.15     # 0 = silent, 1 = full
LW, LH = 240, 180     # internal PS1-style resolution
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
pygame.display.set_mode((W, H), pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE)
pygame.display.set_caption("Quiet District")
ctx = moderngl.create_context()

# materials
ASPHALT, PAVING, CONCRETE, BRICK, RUST, WOOD, WATER, LAMP, LEAVES, GLASS, GLOW, SHADE, EYE, DOOR, TRIM, BRASS, BULB_R, BULB_G, BULB_B, STAR, WRAP_R, WRAP_G, WRAP_B, RIBBON, FIRE, SHADOW, PALE, GRASS, BONE = range(29)
verts, solids, shapes = array("f"), [], []

def box(x, y, z, w, h, d, mat, solid=True):
    """Box centred on x,z with its base at y."""
    x0, x1, y0, y1, z0, z1 = x - w/2, x + w/2, y, y + h, z - d/2, z + d/2
    faces = [((0,0,1), [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]),
             ((0,0,-1), [(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)]),
             ((1,0,0), [(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)]),
             ((-1,0,0), [(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)]),
             ((0,-1,0), [(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]),
             ((0,1,0), [(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)])]
    shapes.append(((x0, y0, z0), (x1, y1, z1)))
    for n, (a, b, c, d) in faces:
        nu = max(1, math.ceil(math.dist(a, b) / 2)); nv = max(1, math.ceil(math.dist(a, d) / 2))
        def at(i, j):
            return [a[k] + (b[k]-a[k])*i/nu + (d[k]-a[k])*j/nv for k in range(3)]
        for i in range(nu):
            for j in range(nv):
                q = (at(i, j), at(i+1, j), at(i+1, j+1), at(i, j+1))
                for v in (0, 1, 2, 0, 2, 3):
                    verts.extend((*q[v], *n, mat))
    if solid and y < 1.5:
        solids.append((x0 - .35, x1 + .35, z0 - .35, z1 + .35))

random.seed(4)
def windows(x, z, w, d, h):
    """Evenly spaced windows, centred on each of a building's four walls."""
    first_shape = len(shapes)
    floors = int((h - 2.6) // 2.8)
    for across, nx, nz in ((w, 0, 1), (w, 0, -1), (d, 1, 0), (d, -1, 0)):
        columns = max(1, int((across - 1) // 2.4))
        gap = across / columns
        for i in range(columns):
            along = -across/2 + gap*(i + .5)
            for floor in range(floors):
                y = 2.6 + floor * 2.8
                def part(width, height, lift, out, mat):
                    off = (d if nz else w) / 2 + out / 2
                    if nz: box(x + along, y + lift, z + nz*off, width, height, out, mat, False)
                    else:  box(x + nx*off, y + lift, z + along, out, height, width, mat, False)
                part(1.3, 1.6, 0, .05, CONCRETE)                                   # frame
                part(1.06, 1.36, .12, .09, GLOW if random.random() < .25 else GLASS)
                part(.08, 1.36, .12, .12, RUST)                                    # centre bar
                part(1.45, .12, -.06, .2, CONCRETE)                                # sill
    del shapes[first_shape:]                 # bullets only need to hit the wall itself

upper_solids = [(-99, 3.15, 0, 99), (10.85, 99, 0, 99), (0, 99, -99, 25.15), (0, 99, 32.85, 99),    # walls
                (0, 4.8, 26.15, 31.5),                                   # stairwell railing
                (8.75, 99, 29.85, 99), (10.1, 99, 25.9, 28.1)]           # bed, wardrobe

def open_house(x, z):
    """Two floors: a living room downstairs, stairs up the left wall, a bedroom above."""
    h = 11
    box(x, 6.2, z, 9, h - 6.2, 9, BRICK, False); box(x, h, z, 9.5, .4, 9.5, CONCRETE, False)
    windows(x, z, 9, 9, h)
    for sx in (-4.35, 4.35): box(x + sx, 0, z, .3, 6.2, 9, BRICK)
    box(x, 0, z + 4.35, 8.4, 6.2, .3, BRICK)
    for sx in (-2.65, 2.65): box(x + sx, 0, z - 4.35, 3.7, 6.2, .3, BRICK)
    box(x, 2.4, z - 4.35, 1.6, .6, .3, CONCRETE, False); box(x, 3, z - 4.35, 1.6, 3.2, .3, BRICK, False)
    box(x, .1, z, 8.4, .08, 8.4, WOOD, False)                             # floorboards
    # upper floor, leaving a hole above the stairs
    box(7.85, 3, z, 6.7, .2, 8.4, WOOD, False)
    box(3.65, 3, 25.65, 1.7, .2, 1.7, WOOD, False); box(3.65, 3, 32.35, 1.7, .2, 1.7, WOOD, False)
    for i in range(14):                                                   # the staircase
        box(3.6, .18, 27 + (i + .5) * 4.5/14, 1.6, (i + 1) * 3.02/14, 4.5/14, WOOD, False)
    for k in range(6):                                                    # banisters
        zz = 27 + k * .9
        box(4.45, .18 + k * .6, zz, .1, 1, .1, RUST, False)
        box(4.45, 3.2, 26.55 + k * .98, .1, 1, .1, RUST, False)
    for k in range(18):
        box(4.45, 1.13 + k * 3.02/18, 27.12 + k * .25, .12, .1, .27, WOOD, False)
    box(4.45, 4.2, 29, .12, .1, 5, WOOD, False); box(3.65, 4.2, 26.5, 1.7, .1, .12, WOOD, False)
    solids.extend([(4.1, 4.8, 27, 31.5), (2.5, 4.8, 31.5, 31.85)])          # banister, back of stairs
    # living room
    box(x + .6, .84, z + .6, 1.8, .08, 1.1, WOOD, False)
    for sx in (-.2, 1.4):
        for sz in (.15, 1.05): box(x + sx, .18, z + sz, .1, .66, .1, WOOD, False)
    solids.append((x - .65, x + 1.85, z - .3, z + 1.5))
    for cx_, side in ((x - .8, -1), (x + 2.0, 1)):                        # two chairs
        box(cx_, .18, z + .6, .55, .5, .55, WOOD); box(cx_ + side*.24, .68, z + .6, .08, .7, .55, WOOD, False)
    box(x + .5, .18, z + 3.75, 2.6, .5, .8, LEAVES); box(x + .5, .68, z + 4.05, 2.6, .6, .2, LEAVES, False)   # sofa
    box(x + 3.8, .18, z + 2, .7, 2, 2.2, WOOD)                            # bookshelf
    for y in (.8, 1.45):
        for k in range(5): box(x + 3.42, y, z + 1.2 + k*.4, .06, .4, .24, random.choice((RUST, LEAVES, CONCRETE)), False)
    box(x + 1.2, .92, z + .8, .12, .35, .12, RUST, False); box(x + 1.2, 1.27, z + .8, .4, .28, .4, LAMP, False)
    # bedroom
    box(x + 3, 3.2, z + 2.7, 1.8, .5, 2.8, WOOD, False); box(x + 3, 3.7, z + 2.7, 1.7, .18, 2.7, CONCRETE, False)
    box(x + 3, 3.88, z + 3.7, 1.3, .18, .5, PAVING, False)
    box(x + 1.6, 3.2, z + 3.8, .6, .6, .6, WOOD, False)
    box(x + 1.6, 3.8, z + 3.8, .1, .3, .1, RUST, False); box(x + 1.6, 4.1, z + 3.8, .35, .25, .35, LAMP, False)
    box(x + 3.75, 3.2, z - 2, .8, 2.2, 1.5, WOOD, False)                  # wardrobe

def building(x, z, w, d):
    h = random.uniform(8, 17); mat = random.choice((CONCRETE, BRICK, CONCRETE))
    box(x, 0, z, w, h, d, mat)
    windows(x, z, w, d, h)
    box(x, h, z, w + .5, .4, d + .5, CONCRETE, False)
    box(x + random.uniform(-2, 2), h + .4, z, 2, 1.2, 2, RUST, False)

def lamp(x, z):
    box(x, 0, z, .18, 4.6, .18, RUST); box(x, 4.6, z, .5, .3, .5, LAMP, False)

def tree(x, z):
    box(x, 0, z, .45, 2.6, .45, WOOD)
    for y, s in ((2.2, 3.2), (3.3, 2.4), (4.3, 1.4)):
        box(x + random.uniform(-.2, .2), y, z, s, 1.1, s, LEAVES, False)

box(0, -1, 0, 180, 1, 180, ASPHALT, False)
SPECIAL = {(0, 0): "square", (-2, -2): "park", (2, -2): "yard", (-2, 2): "pond",
           (2, 2): "depot", (0, -2): "ruins", (-1, 1): "market", (1, -1): "park"}
for i in range(-2, 3):
    for j in range(-2, 3):
        cx, cz, kind = i*36, j*36, SPECIAL.get((i, j), "homes")
        box(cx, -1, cz, 26, 1.12, 26, PAVING, False)
        for sx in (-12, 12): lamp(cx + sx, cz + 12)
        if kind == "homes":              # four buildings, with alleys crossing between them
            for sx in (-7, 7):
                for sz in (-7, 7):
                    if (cx + sx, cz + sz) == (7, 29): open_house(7, 29)
                    else: building(cx + sx, cz + sz, 9, 9)
        elif kind == "park":
            for sx in (-9, -3.5, 3.5, 9):
                for sz in (-9, -3.5, 3.5, 9):
                    if random.random() < .75: tree(cx + sx, cz + sz)
        elif kind == "yard":             # shipping containers in neat rows
            for sx in (-7, 0, 7):
                for sz in (-6, 6):
                    box(cx + sx, 0, cz + sz, 2.6, 2.6, 7, RUST)
                    if random.random() < .5: box(cx + sx, 2.6, cz + sz, 2.6, 2.6, 7, RUST, False)
        elif kind == "pond":             # water garden with a walkway over it
            box(cx, .12, cz, 20, .08, 20, WATER, False)
            for s in (-10, 10):
                box(cx + s, 0, cz, .6, .9, 20.6, CONCRETE)
                for px_ in (-6, 6): box(cx + px_, 0, cz + s, 8.6, .9, .6, CONCRETE)
            box(cx, .12, cz, 3.4, .14, 20.6, WOOD, False)
            for s in (-1, 1):
                solids.append((cx + s*5.9 - 4.2, cx + s*5.9 + 4.2, cz - 10, cz + 10))
                for k in range(-9, 10, 3): box(cx + s*1.75, .12, cz + k, .15, 1, .15, RUST, False)
                box(cx + s*1.75, 1.1, cz, .12, .12, 20, RUST, False)
        elif kind == "depot":            # parked trams
            for sx in (-6, 6):
                for rail in (-1.38, 1.38):               # rails, wheels and underframe
                    box(cx + sx + rail, .12, cz, .14, .08, 22, RUST, False)
                    for k in (-6, -4.4, 4.4, 6):
                        box(cx + sx + rail, .2, cz + k, .24, .55, .9, ASPHALT, False)
                        box(cx + sx + rail, .34, cz + k, .28, .27, 1.15, ASPHALT, False)
                        box(cx + sx + rail*1.1, .37, cz + k, .1, .22, .22, CONCRETE, False)    # hub
                box(cx + sx, .3, cz, 2.2, .25, 15, ASPHALT, False)
                box(cx + sx, .5, cz, 3, 2.4, 16, RUST); box(cx + sx, 2.9, cz, 3.2, .3, 16.3, CONCRETE, False)
                for k in range(-6, 7, 3):
                    for side in (-1.52, 1.52): box(cx + sx + side, 1.6, cz + k, .08, .9, 2, ASPHALT, False)
        elif kind == "ruins":            # broken overpass and rubble
            for sx in (-9, 0, 9): box(cx + sx, 0, cz, 1.6, 6, 2.4, CONCRETE)
            box(cx - 4.5, 6, cz, 11, 1, 4, CONCRETE, False); box(cx + 9, 6, cz, 4, 1, 4, CONCRETE, False)
            for _ in range(20):
                r = random.uniform(.4, 1.4)
                box(cx + random.uniform(2, 8), 0, cz + random.choice((-1, 1))*random.uniform(3, 10), r, r*.6, r, CONCRETE)
        elif kind == "market":           # stalls with canopies
            for sx in (-7, 0, 7):
                for sz in (-6, 6):
                    box(cx + sx, 0, cz + sz, 3.4, 1, 1.4, WOOD)
                    for p in (-1.6, 1.6): box(cx + sx + p, 0, cz + sz - .6, .12, 2.6, .12, RUST, False)
                    box(cx + sx, 2.6, cz + sz, 3.8, .15, 2.2, random.choice((RUST, LEAVES)), False)
        else:                            # the clock square
            box(0, 0, 0, 6, 18, 6, BRICK); box(0, 18, 0, 7.2, .8, 7.2, CONCRETE, False)
            box(0, 18.8, 0, 3, 3.5, 3, RUST, False)
            box(0, 13.4, 3.05, 3.4, 3.4, .2, LAMP, False)
            for n in range(12):
                a = n*math.tau/12
                box(1.45*math.sin(a), 15.02 + 1.45*math.cos(a), 3.19, .12, .12, .05, RUST, False)
            for sx in (-8, 8):
                for sz in (-6, 6):
                    box(sx, .4, sz, 2.6, .15, .8, WOOD); box(sx, 0, sz, 2.2, .4, .2, RUST, False)

for s in (-90, 90):                      # boundary walls and the skyline beyond
    box(s, 0, 0, 1.5, 5, 181, BRICK); box(0, 0, s, 181, 5, 1.5, BRICK)
    for k in range(-80, 90, 20):
        building(s*1.13, k, 10, 14); building(k, s*1.13, 14, 10)
for x in (-30, -12, 20): box(x, 0, -118, 4, 45, 4, BRICK, False)

VS = """#version 330
in vec3 pos; in vec3 nrm; in float mat;
uniform mat4 mvp;
out vec3 vp; out float vw; out vec3 n; flat out int m;
void main(){ n=nrm; m=int(mat+.5); vec4 c=mvp*vec4(pos,1);
  if(c.w>.2){ vec2 g=vec2(120.,90.); c.xy=floor(c.xy/c.w*g+.5)/g*c.w; }   // vertex wobble
  vw=max(c.w,.3); vp=pos*vw; gl_Position=c; }        // affine texture warp"""
FS = """#version 330
in vec3 vp; in float vw; in vec3 n; flat in int m;
uniform vec3 eye; uniform float time, power, lighter, ritual, candles, gloom, day;
out vec4 color;
float hash(vec2 q){ return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 q){ vec2 i=floor(q), f=fract(q); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+1.),f.x), f.y); }
float fbm(vec2 q){ return .5*noise(q)+.3*noise(q*3.1)+.2*noise(q*9.7); }
void main(){
  vec3 p = vp/vw;
  vec2 uv = abs(n.y)>.5 ? p.xz : (abs(n.x)>.5 ? p.zy : p.xy);
  uv = floor(uv*8.)/8.;                  // chunky texels
  float g = fbm(uv*1.3);
  vec3 c;
  if(m==0) c=vec3(.17,.17,.17)+.12*g;
  else if(m==1){ c=vec3(.34,.33,.30)+.16*g; if(fract(p.x)<.03||fract(p.z)<.03) c*=.6; }
  else if(m==2) c=vec3(.42,.42,.38)+.2*(g-.5);
  else if(m==3){ vec2 b=uv*vec2(2.2,5.); b.x+=mod(floor(b.y),2.)*.5;
    c=vec3(.38,.22,.16)*(.7+.5*hash(floor(b))); if(fract(b.x)<.05||fract(b.y)<.1) c=vec3(.38,.36,.32); c+=.1*(g-.5); }
  else if(m==4) c=mix(vec3(.22,.27,.27),vec3(.40,.20,.09),smoothstep(.38,.65,fbm(uv*2.)));
  else if(m==5){ c=vec3(.40,.29,.17)*(.7+.5*noise(uv*vec2(2,25))); if(fract(uv.x*3.)<.06) c*=.5; }
  else if(m==6) c=vec3(.22,.26,.29)+.08*noise(p.xz*4.+time*.6);
  else if(m==8) c=vec3(.14,.23,.15)*(.7+.7*noise(uv*3.));
  else if(m==9) c=vec3(.08,.10,.12)+.03*noise(uv*2.);
  else if(m==10) c=mix(vec3(.24,.19,.13), vec3(.95,.70,.35), power);
  else if(m==11) c=vec3(.012,.012,.016);
  else if(m==12) c=vec3(1.);
  else c=vec3(1.,.72,.35);
  if(m!=7 && m<11){
    c *= mix(.62,1.,smoothstep(0.,2.5,p.y)+abs(n.y));             // grime near ground
    if(abs(n.y)<.5) c *= .85+.3*noise(vec2(uv.x*2.5,uv.y*.25));   // water streaks
    c *= .75+.35*max(dot(n,normalize(vec3(.4,.8,.3))),0.);
  }
  if(m!=6 && n.y>.5 && p.y<.3) c *= .7;                           // wet ground
  if(m==6 || (m<2 && n.y>.5 && noise(floor(p.xz*4.)/4.*.45)>.62)){             // puddles and ripples
    if(m!=6) c=mix(c,vec3(.25,.29,.32),.55);
    vec2 cell=floor(p.xz*1.5), f=fract(p.xz*1.5)-.5; float a=fract(time*.8+hash(cell));
    if(length(p-eye)<9. && abs(length(f)-a*.45)<.06) c+=.09*(1.-a); }   // near only, no shimmer
  float fog = 1.-exp(-pow(length(p-eye)*(p.x>200. ? .0085 : .017),1.6));
  c = mix(c, mix(vec3(.30,.33,.36),vec3(.52,.40,.38),power), m==7 ? fog*.4 : m==11 ? fog*.25 : m==12 ? 0. : fog);
  if(p.x>2.7 && p.x<11.3 && p.z>24.7 && p.z<33.3 && p.y<6.25 && m<11){      // inside the house: warm lamp light, no fog
    vec2 uv2 = abs(n.y)>.5 ? p.xz : (abs(n.x)>.5 ? p.zy : p.xy);
    vec3 base = m==5 ? vec3(.40,.29,.17) : m==3 ? vec3(.50,.43,.32) : m==4 ? vec3(.36,.16,.12) : m==8 ? vec3(.14,.28,.17) : vec3(.45,.43,.38);
    base *= .8+.35*noise(floor(uv2*8.)/8.*3.);
    vec3 bulb = p.y>3.1 ? vec3(8.6,4.5,32.6) : vec3(8.2,1.6,29.8);
    c = m==7 ? vec3(1.,.8,.45) : base * vec3(1.25,1.0,.72) * (.45 + 1.1/(1.+.12*dot(p-bulb,p-bulb))); }
  if(m==5 && n.y>.5 && p.x>2.7 && p.x<11.3 && p.z>24.7 && p.z<33.3){           // rugs
    vec2 r = p.y<.3 ? abs(p.xz-vec2(7.4,29.2))/vec2(1.7,1.3) : (p.y>3.1 && p.y<3.3) ? abs(p.xz-vec2(8.,29.6))/vec2(1.3,1.1) : vec2(9);
    if(max(r.x,r.y)<1.) c = max(r.x,r.y)>.82 ? vec3(.46,.33,.19) : vec3(.38,.12,.09); }
  if(m==13) c=vec3(.30,.20,.12);                                   // the door looks the same open or shut
  if(m==14) c=vec3(.21,.14,.085);
  if(m==15) c=vec3(.80,.62,.28);
  if(m>=20 && m<24){ vec3 paper = m==20 ? vec3(.74,.10,.10) : m==21 ? vec3(.10,.48,.22) : m==22 ? vec3(.14,.27,.66) : vec3(1.,.82,.32);
    if(m<23 && p.x<200. && fract((p.x+p.y+p.z)*5.)<.18) paper += .16;                        // striped wrapping paper
    c = mix(paper*(.62+.38*abs(n.y)+.14*abs(n.z)), vec3(.30,.33,.36), fog); }
  if(m>=16 && m<20){ vec3 bulb_col = m==16 ? vec3(1.,.22,.18) : m==17 ? vec3(.3,1.,.4) : m==18 ? vec3(.35,.6,1.) : vec3(1.,.86,.35);
    c = bulb_col * (m==19 ? 1. : .7+.3*sin(time*1.6+p.x*5.+p.y*7.)); }          // slow twinkle
  if(ritual>.5 && n.y>.5 && p.y<.05){                  // pentagram painted on the road
    vec2 q = p.xz - vec2(0.,18.);
    float line = abs(length(q)-2.2);
    for(int k=0;k<5;k++){
      float a1=float(k)*1.2566, a2=float(k+2)*1.2566;
      vec2 a=2.2*vec2(sin(a1),-cos(a1)), ab=2.2*vec2(sin(a2),-cos(a2))-a;
      line=min(line, length(q-a-ab*clamp(dot(q-a,ab)/dot(ab,ab),0.,1.))); }
    if(line<.07) c = vec3(.62,.03,.02) * (.85+.15*sin(time*2.)); }
  c *= 1. + vec3(1.3,.6,.2) * candles / (1. + .12*dot(p-vec3(0.,.6,18.),p-vec3(0.,.6,18.)));
  c *= 1. + vec3(1.5,.85,.3) * lighter / (1. + .12*dot(p-eye,p-eye));     // glow from the flame
  c = mix(vec3(dot(c,vec3(.3,.59,.11))), c, .8);                  // washed-out colour
  int bayer[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);
  ivec2 q=ivec2(gl_FragCoord.xy)&3;
  c = floor(c*20.+(float(bayer[q.y*4+q.x])+.5)/16.)/20.;          // coarse dithered colour
  if(m==24) c = mix(vec3(1.,.45,.08), vec3(1.,.9,.5), clamp((.62-p.y)*6.,0.,1.));   // candle flames
  if(m==25){ float rim = pow(1.-abs(dot(n, normalize(eye-p))), 2.);                 // the creature: black, with a faint grey edge
    float skin = .6+.8*noise(floor(vec2(p.x+p.z, p.y)*14.)/3.);
    c = mix(vec3(.011)*skin + vec3(.10)*rim, vec3(.30,.33,.36), fog*.35); }
  if(m==28) c = vec3(.55,.50,.42)*(.55+.45*abs(dot(n, normalize(eye-p))));
  if(m==27){ vec3 g_ = mix(vec3(.10,.24,.08), vec3(.22,.40,.13), fbm(floor(p.xz*5.)/5.*.7)) * (.8+.25*max(n.y,0.)+.1*n.x);
    c = mix(g_, vec3(.30,.33,.36), fog*.8); }
  if(p.x>200. && m==1 && n.y>.5 && p.y<.1){                                     // rubber tiles, hopscotch
    vec2 tile = floor(p.xz/2.);
    vec3 pad = mod(tile.x+tile.y,2.)<.5 ? vec3(.37,.21,.17) : vec3(.29,.24,.21);
    pad *= .85+.3*noise(floor(p.xz*8.)/3.);
    vec2 hop = vec2(p.x-400., p.z-2.);
    if(abs(hop.x)<.9 && hop.y>0. && hop.y<8. && (abs(fract(hop.y))<.11 || abs(abs(hop.x)-.85)<.06)) pad = vec3(.8,.75,.5);
    c = mix(pad, vec3(.30,.33,.36), fog); }
  if(m==26) c = vec3(1.,.06,.03);
  if(m<25 || m==27) c *= 1. - (p.x>200. ? .2 : .45)*gloom;                                     // the world dims while it is here
  if(!(p.x>2.7 && p.x<11.3 && p.z>24.7 && p.z<33.3 && p.y<6.05))          // daylight outdoors
    c = mix(c*(1.+.6*day), vec3(.66,.78,.90), fog*day);
  if(p.x<-200. && m!=7 && m!=26){                                              // the sewer
    vec2 uv3 = abs(n.y)>.5 ? p.xz : (abs(n.x)>.5 ? p.zy : p.xy);
    float grime = fbm(floor(uv3*8.)/8.*1.4);
    vec3 base = m==3 ? vec3(.30,.22,.17) : m==4 ? vec3(.34,.19,.10) : m==23 ? vec3(.55,.45,.2) : vec3(.27,.29,.25);
    if(m==3){ vec2 b=uv3*vec2(2.2,5.); b.x+=mod(floor(b.y),2.)*.5; if(fract(b.x)<.05||fract(b.y)<.1) base*=mix(1.45, 1.08, smoothstep(3., 11., length(p-eye))); }      // calmer mortar far away
    base = mix(base, vec3(.10,.19,.08), smoothstep(.45,.75,grime)*.8) * (.7+.6*grime);
    if(m==20) base = p.x>-394. ? vec3(.24,.012,.01) + .14*pow(abs(dot(n, normalize(eye-p))), 8.) : vec3(.62,.09,.07); if(m==0) base = vec3(.022) + .10*pow(abs(dot(n, normalize(eye-p))), 4.) + .03*max(n.y, 0.) + .025*noise(floor(p.xy*14.+p.zz*9.));
    if(m==6) base = vec3(.07,.15,.09) + .10*smoothstep(.55,.8,noise(p.xz*2.+vec2(0.,time*.9)));
    float along = p.x>-406.5 ? mod(p.z+36.,8.)-4. : mod(p.x+404.,8.)-4.;
    float light = .28 + 1.5/(1.+.16*(along*along + (4.-p.y)*(4.-p.y)*.4)) + .5/(1.+.05*dot(p-eye,p-eye));
    if(m==5) base = vec3(.36,.23,.12)*(.7+.5*noise(uv3*vec2(3.,22.)));
    if(m==1) base = mix(vec3(.45,.40,.30), vec3(.24,.11,.06), smoothstep(.45,.72,fbm(floor(p.xz*9.)/9.*1.7)));   // stained mattress
    if(m==2 && n.y>.5 && p.x>-393.5 && p.x<-382.5){                                   // something was dragged in
      float path = abs(p.z - (-12.6 + .45*sin((p.x+383.2)*.8)));
      vec2 q2 = (p.xz - vec2(-383.15, -12.45)) / vec2(.62, .48);
      if(path < .55*fbm(floor(p.xz*7.)/7.*2.2) - .02 || length(q2) < .6 + .7*fbm(floor(p.xz*8.)/8.*2.6))
        base = vec3(.22,.014,.012) + .10*pow(max(dot(normalize(vec3(-383.4,3.3,-13.)-p), normalize(eye-p)), 0.), 6.); }
    if(m==0 && p.x>-394.) base += .075*pow(max(dot(n, normalize(vec3(-383.4,3.3,-13.)-p)), 0.), 2.);
    if(m>=20 && m<=21 && p.x>-394.){ vec3 lit_ = normalize(vec3(-383.4,3.3,-13.)-p);            // paste and the bits in it
      float face = abs(dot(n, lit_));
      float clot = .75 + .5*noise(floor(p.xz*18.)/2.5);                        // uneven, curdled surface
      base = m==21 ? vec3(.27,.075,.058)*(.35 + 1.1*face) : vec3(.12,.005,.004)*clot*(.75 + .5*face) + .05*pow(face, 18.); }
    if(p.x>-394. && p.z>-16.3 && p.z<-9.7) light *= mix(1., .6, smoothstep(-394., -386., p.x));   // gloomy dead end
    c = base*light*(1.+vec3(1.5,.85,.3)*lighter/(1.+.12*dot(p-eye,p-eye)));
    if(m>=20 && m<=21 && p.x>-394.) c *= min(1., .52/max(c.r, .001));      // dim as a whole, so the shades stay distinct
    c = mix(c, vec3(.015,.03,.025), 1.-exp(-pow(length(p-eye)*.035,2.))); }
  color=vec4(c,1);
}"""
prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
vao = ctx.vertex_array(prog, [(ctx.buffer(verts.tobytes()), "3f 3f 1f", "pos", "nrm", "mat")])

sky_prog = ctx.program(vertex_shader="""#version 330
in vec2 xy; out vec2 s; void main(){ s=xy; gl_Position=vec4(xy,0,1); }""", fragment_shader="""#version 330
in vec2 s; out vec4 color; uniform float yaw, pitch, time, power, gloom, day;
float hash(vec2 q){ return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 q){ vec2 i=floor(q), f=fract(q); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+1.),f.x), f.y); }
float fbm(vec2 q){ return .55*noise(q)+.3*noise(q*2.3)+.15*noise(q*5.1); }
void main(){
  float k=tan(radians(37.5));
  vec3 f=vec3(sin(yaw)*cos(pitch), sin(pitch), -cos(yaw)*cos(pitch)), r=vec3(cos(yaw),0,sin(yaw)), u=cross(r,f);
  vec3 d=normalize(f + r*s.x*k*4./3. + u*s.y*k);
  float h=max(d.y,0.);
  vec2 q=d.xz/(h+.18);
  float low=fbm(q*1.6+time*.025), high=fbm(q*3.5-time*.012);
  vec3 c=mix(vec3(.10,.13,.17), vec3(.36,.39,.42), smoothstep(.25,.8,low*.7+high*.3));
  float glow=pow(max(dot(d,normalize(vec3(-.6,.35,-.5))),0.),6.);
  c+=vec3(.20,.19,.15)*glow*(1.2-low);                                   // hidden sun
  c=mix(c, mix(vec3(.25,.27,.45),vec3(.95,.55,.35),(1.-h)*(1.-h))+low*.12, power*.8);
  c=mix(mix(vec3(.30,.33,.36),vec3(.52,.40,.38),power), c, smoothstep(0.,.28,h));
  c *= mix(vec3(1.), vec3(.55,.3,.3), gloom);
  if(day>0.){                                                            // morning: blue sky, white clouds, sun
    float sun=max(dot(d,normalize(vec3(-.6,.45,-.5))),0.);
    vec3 blue=mix(vec3(.66,.78,.90), vec3(.24,.48,.82), smoothstep(0.,.6,h));
    blue=mix(blue, vec3(.96,.96,.94), smoothstep(.52,.85,low*.7+high*.3)*smoothstep(0.,.2,h));
    blue+=vec3(1.,.85,.55)*(pow(sun,900.)+.25*pow(sun,12.));
    c=mix(c, blue, day); }
  color=vec4(floor(c*24.+hash(floor(gl_FragCoord.xy)))/24.,1);
}""")
sky = ctx.vertex_array(sky_prog, [(ctx.buffer(array("f", (-1,-1, 1,-1, -1,1, 1,1)).tobytes()), "2f", "xy")])

# the goal: five glowing fuses
SPOTS = [(-72, -72), (72, -72), (-72, 72), (72, 72), (-4.5, -72)]   # park, yard, pond, depot, ruins
def model(px, pz):
    global verts
    keep, verts = verts, array("f")
    box(px, .65, pz, .28, .55, .28, LAMP, False)
    box(px, .55, pz, .4, .1, .4, RUST, False); box(px, 1.2, pz, .4, .1, .4, RUST, False)
    box(px, 3, pz, .1, 16, .1, LAMP, False)      # beacon, visible from far away
    data, verts = verts.tobytes(), keep
    return ctx.vertex_array(prog, [(ctx.buffer(data), "3f 3f 1f", "pos", "nrm", "mat")])
fuses = {spot: model(*spot) for spot in SPOTS}
found, cut, power = 0, None, 0.0      # cut = seconds into the ending

def tones(seconds, notes, decay):
    """Synthesize struck tones; notes are (start_time, frequency, volume)."""
    buf = [0.0] * int(44100 * seconds)
    for start, freq, vol in notes:
        first = int(start * 44100)
        for i in range(first, min(len(buf), first + int(44100 * 5 / decay))):
            a = (i - first) / 44100
            buf[i] += vol * min(1, a * 200) * math.exp(-a * decay) * math.sin(math.tau * freq * a)
    out = array("h")
    for v in buf:
        n = int(max(-1, min(1, v)) * 30000); out.extend((n, n))
    return pygame.mixer.Sound(buffer=out.tobytes())

chime = tones(1.0, [(0, 660, .25), (.09, 990, .22), (.18, 1320, .18)], 6)
bells = tones(11, [(s, 196 * r, v) for s in (.3, 2.3, 4.3, 6.3)
                   for r, v in ((.5, .12), (1, .22), (1.19, .12), (1.5, .08), (2, .1), (2.74, .05))], 1.1)

hand_buffer = ctx.buffer(reserve=3 * 6 * 7 * 4)
hand_vao = ctx.vertex_array(prog, [(hand_buffer, "3f 3f 1f", "pos", "nrm", "mat")])

def set_hands(hour, minute, second):
    """Flat clock hands, rebuilt each frame so they can move smoothly."""
    data = array("f")
    for angle, length, width, z in ((hour, .85, .22, 3.19), (minute, 1.35, .15, 3.22), (second, 1.4, .06, 3.25)):
        ax, ay = math.sin(angle), math.cos(angle)
        def at(r, w): return (ax * r + ay * w, 15.02 + ay * r - ax * w, z)
        q = (at(-.25, width/2), at(length, width/4), at(length, -width/4), at(-.25, -width/2))
        for i in (0, 2, 1, 0, 3, 2):
            data.extend((*q[i], 0, 0, 1, RUST if width < .1 else ASPHALT))
    hand_buffer.write(data.tobytes())

tick = tones(.15, [(0, 1900, .12), (0, 850, .15)], 60)
ticks, rung = 0, False

def footstep():
    """A quiet, muffled heel-then-toe on wet pavement (filtered noise, no drum-like tone)."""
    out, soft, deep, wet, last = array("h"), 0.0, 0.0, 0.0, 0.0
    body, splash = random.uniform(.022, .03), random.uniform(.25, .4)
    def bump(a, start, rise, fall):
        a -= start
        return 0.0 if a < 0 else min(1.0, a / rise) * math.exp(-a * fall)
    for i in range(int(44100 * .28)):
        a = i / 44100
        noise = random.uniform(-1, 1)
        soft += body * (noise - soft); deep += body * (soft - deep)     # very muffled
        wet += splash * (noise - wet)
        hiss_, last = wet - last * .9, wet                              # thin, watery part
        v = deep * 4.2 * (bump(a, 0, .016, 27) + .5 * bump(a, .08, .024, 24))
        v += hiss_ * .06 * bump(a, .07, .035, 22)
        v *= min(1.0, (.28 - a) / .03)                                  # no click at the end
        n = int(max(-1, min(1, v)) * 22000); out.extend((n, n))
    sound = pygame.mixer.Sound(buffer=out.tobytes())
    sound.set_volume(STEP_VOLUME)
    return sound

steps = [footstep() for _ in range(5)]   # slight variations so it isn't repetitive
stride = 0

def far_step():
    """Someone else's footstep: a footstep with a faint echo off the walls."""
    one = array("h", footstep().get_raw())
    peak = max(map(abs, one)) or 1
    delay = int(44100 * .19) * 2                      # stereo samples
    mix = [0.0] * (len(one) + delay)
    for i, v in enumerate(one):
        mix[i] += v; mix[i + delay] += v * .3
    return pygame.mixer.Sound(buffer=array("h", (int(v * 9000 / peak) for v in mix)).tobytes())

pygame.mixer.set_num_channels(16)
far_steps = [far_step() for _ in range(4)]
# the unseen walker: time to next visit, steps left, time to next step, where it is
watch_wait, watch_left, watch_timer, watch_at, walked = random.uniform(8, 16), 0, 0.0, (0, 0), 0.0

def lurk(x, z, yaw, count, distance):
    """Place the walker somewhere behind or beside the player."""
    angle = yaw + math.pi + random.uniform(-1.7, 1.7)
    return count, (x + math.sin(angle) * distance, z - math.cos(angle) * distance)

hud_tex = ctx.texture((LW, LH), 4)
hud_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
INK, DIM, AMBER = (196, 196, 180), (130, 136, 132), (222, 162, 84)
# tiny 3x5 pixel font: five rows per letter, each row a digit from 0-7
GLYPHS = dict(zip("0123456789ACEGHIKLMNOPQRSTUD. ", (
    "75557 26227 71747 71717 55711 74717 74757 71111 75757 75717 "
    "25755 34443 74647 34553 55755 72227 45655 44447 57755 65555 25552 65644 25563 65655 34216 72222 55557 65556 "
    "00002 00000").split()))

def text(img, words, x, y, colour):
    for off, col in ((1, (10, 12, 14)), (0, colour)):     # drop shadow, then the letters
        for n, letter in enumerate(words):
            for row, bits in enumerate(GLYPHS.get(letter, "00000")):
                for c in range(3):
                    if int(bits) & (4 >> c):
                        img.set_at((x + n*4 + c + off, y + row + off), col)

def send_hud(img):
    hud_tex.write(pygame.image.tobytes(img, "RGBA", True))

def write_hud(lines):
    """Small centred messages, low on the screen (used by the ending)."""
    img = pygame.Surface((LW, LH), pygame.SRCALPHA)
    for i, line in enumerate(lines):
        line = line.upper()
        text(img, line, (LW - len(line)*4) // 2, (LH//2 - 8 if "THE END" in lines else LH - 30) + i*10, INK)
    send_hud(img)

def write_status(found, distance, turn, ammo, reloading, prompt=""):
    img = pygame.Surface((LW, LH), pygame.SRCALPHA)
    for i in range(5):                                      # fuse slots, top left
        x, col = 8 + i*7, AMBER if i < found else DIM
        img.fill((10, 12, 14), (x + 1, 8, 4, 9))
        img.fill(col, (x + 1, 7, 2, 1)); img.fill(col, (x, 8, 4, 6)); img.fill(col, (x + 1, 14, 2, 1))
        if i >= found: img.fill((0, 0, 0, 0), (x + 1, 9, 2, 4))
    def spin(px, py):                                       # arrow pointing to the nearest fuse
        return (13 + px*math.cos(turn) - py*math.sin(turn), 24 + px*math.sin(turn) + py*math.cos(turn))
    pygame.draw.polygon(img, AMBER, [spin(0, -5), spin(4, 4), spin(0, 2), spin(-4, 4)])
    text(img, f"{distance:.0f}M", 21, 22, INK)
    for i in range(MAG if holding == "pistol" else 0):     # one tick per round, bottom right
        x = LW - 9 - i*3
        img.fill((10, 12, 14), (x + 1, LH - 13, 2, 6))
        img.fill(AMBER if i < ammo else DIM, (x, LH - 14, 2, 6))
    if holding == "pistol" and (reloading or ammo == 0):
        word = "RELOADING" if reloading else "PRESS R"
        text(img, word, LW - 7 - len(word)*4, LH - 23, INK)
    if prompt:
        text(img, prompt, (LW - len(prompt)*4) // 2, LH - 36, INK)
    send_hud(img)

rain_prog = ctx.program(vertex_shader='''#version 330
in vec4 drop; uniform mat4 mvp; uniform vec3 eye; uniform float time;
void main(){
  vec3 q = vec3(eye.x + mod(drop.x-eye.x,30.)-15., mod(drop.y-time*14.,12.), eye.z + mod(drop.z-eye.z,30.)-15.);
  q.y += drop.w*.5; q.x += drop.w*.06;
  gl_Position = mvp*vec4(q,1);
  if(eye.x<-200.){ gl_Position=vec4(0,0,-2,1); return; }              // no rain underground
  float bx=q.x-drop.w*.06, by=q.y-drop.w*.5;      // same answer for both ends of a drop
  if(bx>2.4 && bx<11.6 && q.z>24.4 && q.z<33.6 && by<11.5) gl_Position=vec4(0,0,-2,1); }     // no rain indoors''', fragment_shader='''#version 330
out vec4 color; uniform float power; void main(){ color=vec4(.65,.72,.8,.35*(1.-power)); }''')
drops = array("f")
for _ in range(2200):
    d = (random.uniform(0, 30), random.uniform(0, 12), random.uniform(0, 30))
    drops.extend((*d, 0, *d, 1))
rain = ctx.vertex_array(rain_prog, [(ctx.buffer(drops.tobytes()), "4f", "drop")])
low = ctx.framebuffer(ctx.texture((LW, LH), 4), ctx.depth_renderbuffer((LW, LH)))

screen = ctx.detect_framebuffer()
up = ctx.program(vertex_shader='''#version 330
in vec2 xy; out vec2 uv; uniform int hudmode; void main(){ uv=xy*.5+.5; if(hudmode==1) uv.y=(xy.y-.6)/.4; if(hudmode==2) uv.y=(xy.y+.2)/.4; gl_Position=vec4(xy,0,1); }''', fragment_shader='''#version 330
uniform sampler2D tex; uniform float dread; in vec2 uv; out vec4 color;
void main(){ color=texture(tex,uv);
  float g=dot(color.rgb, vec3(.3,.59,.11));
  vec3 dark=vec3(g*mix(.36, 1., smoothstep(.85,.98,g))) * (1.-.9*dot(uv-.5,uv-.5));
  color.rgb=mix(color.rgb, dark, dread); }''')
quad = ctx.vertex_array(up, [(ctx.buffer(array("f", (-1,-1, 1,-1, -1,1, 1,1)).tobytes()), "2f", "xy")])

low.color_attachments[0].filter = (moderngl.NEAREST, moderngl.NEAREST)  # hard pixels

fade_prog = ctx.program(vertex_shader="""#version 330
in vec2 xy; void main(){ gl_Position=vec4(xy,0,1); }""", fragment_shader="""#version 330
uniform float alpha; out vec4 color; void main(){ color=vec4(0,0,0,alpha); }""")
black = ctx.vertex_array(fade_prog, [(ctx.buffer(array("f", (-1,-1, 1,-1, -1,1, 1,1)).tobytes()), "2f", "xy")])

def matrix(eye, yaw, pitch):
    """Perspective * view, column-major."""
    sy, cy, sp, cp = math.sin(yaw), math.cos(yaw), math.sin(pitch), math.cos(pitch)
    r, f = (cy, 0, sy), (sy*cp, sp, -cy*cp)
    u = (-sy*sp, cp, cy*sp)
    dot = lambda a: sum(i*j for i, j in zip(a, eye))
    f_ = 1 / math.tan(math.radians(75) / 2); near, far = .1, 300
    a, b = -(far + near)/(far - near), -2*far*near/(far - near)
    rows = [[v*f_*LH/LW for v in r] + [-dot(r)*f_*LH/LW],
            [v*f_ for v in u] + [-dot(u)*f_],
            [-v*a for v in f] + [dot(f)*a + b],
            [*f, -dot(f)]]
    return array("f", [rows[i][j] for j in range(4) for i in range(4)]).tobytes()

def lock(on):
    pygame.event.set_grab(on)
    pygame.mouse.set_visible(not on)
    pygame.mouse.get_rel()  # discard the jump

try:
    music = pygame.mixer.Sound(str(Path(__file__).with_name("loop.wav")))
    music.play(loops=-1)
except (pygame.error, FileNotFoundError):
    sys.exit("Could not play loop.wav. Keep it in the same folder as this script.")

# soft rain sound, generated here
hiss, level, deeper = array("h"), 0.0, 0.0
for _ in range(44100 * 6):
    level += .09 * (random.uniform(-1, 1) - level)      # filtered twice: muffled, like rain heard through a hood
    deeper += .09 * (level - deeper)
    v = int(deeper * 4800)
    hiss.extend((v, v))
rain_sound = pygame.mixer.Sound(buffer=hiss.tobytes())
rain_sound.set_volume(RAIN_VOLUME)
rain_sound.play(loops=-1)

# ---------------- pistol ----------------
world_shapes = list(shapes)               # what bullets can hit
MAG = 12
ammo, reload_left, kick, flash = MAG, 0.0, 0.0, 0.0
enemies = []      # add dicts like {"pos": (x, 1.0, z), "radius": .5, "hp": 3} (you also need to draw them)
marks = []

def build(parts):
    global verts
    keep, verts = verts, array("f")
    for part in parts:
        box(*part, False)
    data, verts = verts.tobytes(), keep
    return data

gun_prog = ctx.program(vertex_shader="""#version 330
in vec3 pos; in vec3 nrm; in float mat; uniform vec3 offset; uniform float tilt, turn; flat out vec3 col;
void main(){
  vec3 q=pos, n=nrm;
  mat2 a=mat2(cos(turn),-sin(turn),sin(turn),cos(turn)); q.xz=a*q.xz; n.xz=a*n.xz;
  mat2 b=mat2(cos(tilt),sin(tilt),-sin(tilt),cos(tilt)); q.zy=b*q.zy;
  q+=offset;
  vec3 base[13]=vec3[13](vec3(.27,.29,.31),vec3(.13,.13,.14),vec3(.66,.47,.35),vec3(.20,.24,.18),vec3(1.,.82,.35),vec3(.85,.9,.85),vec3(.50,.53,.56),vec3(.27,.17,.11),vec3(.72,.56,.24),vec3(1.,.48,.08),vec3(1.,.93,.6),vec3(.25,.45,1.),vec3(.50,.08,.06));
  int m=int(mat+.5);
  col = (m==4||m==5||(m>=9&&m<12)) ? base[m] : base[m]*(.6+.6*max(dot(n,normalize(vec3(-.4,.8,.4))),0.));
  float f=1.303, d=-q.z;
  gl_Position=vec4(q.x*f*.75, q.y*f, (-1.+.05*d)*d, d);   // always drawn over the world
}""", fragment_shader="""#version 330
flat in vec3 col; out vec4 color; void main(){ color=vec4(col,1); }""")

def gun_mesh(parts):
    return ctx.vertex_array(gun_prog, [(ctx.buffer(build(parts)), "3f 3f 1f", "pos", "nrm", "mat")])

# parts are (x, y, z, width, height, depth, colour); y is the bottom
def limb(points, radii, colour, sides=8):
    """A rounded, tapered tube through the points, with closed ends."""
    data, rings = array("f"), []
    for i, (p, r) in enumerate(zip(points, radii)):
        a, b = points[max(0, i-1)], points[min(len(points)-1, i+1)]
        d = [q - o for o, q in zip(a, b)]; n = math.hypot(*d); d = [v / n for v in d]
        ref = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)
        def cross(u, v): return [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        u = cross(d, ref); m = math.hypot(*u); u = [v / m for v in u]; w = cross(d, u)
        normals = [[math.cos(t)*u[k] + math.sin(t)*w[k] for k in range(3)]
                   for t in (math.tau*j/sides for j in range(sides))]
        rings.append([([p[k] + normals[j][k]*r for k in range(3)], normals[j]) for j in range(sides)])
    def add(verts_, normal=None):
        for pos, n in verts_:
            data.extend((*pos, *(normal or n), colour))
    for one, two in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j+1) % sides
            add([one[j], one[k], two[k], one[j], two[k], two[j]])
    for ring, p, q in ((rings[0], points[0], points[1]), (rings[-1], points[-1], points[-2])):
        out = [(x - y) / math.dist(p, q) for x, y in zip(p, q)]
        for j in range(sides):
            add([(p, out), ring[j], ring[(j+1) % sides]], out)
    return data.tobytes()

SKIN, DARK, SLEEVE = 2, 1, 3
arm = limb([(.012, -.075, .115), (.022, -.135, .135), (.035, -.2, .16)], [.032, .048, .044], SKIN)    # palm
for y in (-.105, -.145, -.185):                                                                      # fingers
    z = .012 + (-.105 - y) * .3
    arm += limb([(.04, y, z + .11), (.05, y, z + .025), (.012, y - .004, z - .012), (-.04, y - .006, z + .012)],
                [.022, .021, .019, .016], SKIN, 6)
arm += limb([(.035, -.085, .12), (.045, -.07, .045), (.034, -.068, -.015)], [.022, .018, .014], SKIN, 6)   # trigger finger
arm += limb([(.0, -.11, .14), (-.043, -.075, .095), (-.046, -.065, .02)], [.031, .022, .016], SKIN, 6)     # thumb
arm += limb([(.033, -.19, .155), (.07, -.265, .25)], [.044, .048], SKIN)                              # wrist
arm += limb([(.064, -.252, .235), (.082, -.29, .28)], [.066, .07], DARK)                              # cuff
arm += limb([(.078, -.282, .27), (.14, -.4, .43), (.24, -.57, .66)], [.064, .085, .11], SLEEVE)       # sleeve

def profile(outline, width, colour, x=0.0):
    """Extrude a convex side outline of (z, y) points into a solid of the given width."""
    data = array("f")
    left, right, count = x - width/2, x + width/2, len(outline)
    def tri(points, n):
        for p in points: data.extend((*p, *n, colour))
    for i in range(1, count - 1):
        for side, nx in ((left, -1), (right, 1)):
            tri([(side, outline[k][1], outline[k][0]) for k in (0, i, i+1)], (nx, 0, 0))
    mid_z, mid_y = [sum(v) / count for v in zip(*outline)]
    for i in range(count):
        (z0, y0), (z1, y1) = outline[i], outline[(i+1) % count]
        ny, nz = z1 - z0, y0 - y1
        if ny * ((y0+y1)/2 - mid_y) + nz * ((z0+z1)/2 - mid_z) < 0: ny, nz = -ny, -nz
        m = math.hypot(ny, nz)
        a, b, c, d = (left, y0, z0), (right, y0, z0), (right, y1, z1), (left, y1, z1)
        tri([a, b, c, a, c, d], (0, ny/m, nz/m))
    return data.tobytes()

def rect(z0, z1, y0, y1): return [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]

STEEL, BLACK, EDGE, PANEL = 0, 1, 6, 7
gun = profile([(-.23, .0), (.11, .0), (.11, .05), (.095, .068), (-.215, .068), (-.23, .052)], .064, STEEL)   # slide
gun += profile(rect(-.215, .095, .068, .074), .036, EDGE)                       # top rib
gun += profile(rect(-.228, .108, -.004, .004), .068, BLACK)                     # slide groove
for k in range(5):                                                              # rear serrations
    z = .045 + k * .012
    gun += profile([(z, .01), (z+.005, .01), (z+.012, .058), (z+.007, .058)], .07, BLACK)
gun += profile(rect(-.07, .005, .034, .06), .006, BLACK, -.031)                 # ejection port
gun += profile(rect(-.255, -.23, .016, .048), .03, BLACK)                       # barrel
gun += profile(rect(-.212, -.195, .074, .096), .012, BLACK)                     # front sight
for sx in (-.02, .02):
    gun += profile(rect(.078, .098, .074, .098), .014, BLACK, sx)               # rear sight
gun += profile([(-.215, -.004), (.115, -.004), (.09, -.04), (-.195, -.04)], .056, BLACK)      # frame
gun += profile([(.105, .012), (.135, .045), (.14, .026), (.115, .0)], .018, EDGE)             # hammer
gun += profile([(.02, -.035), (.09, -.035), (.135, -.225), (.058, -.225)], .056, BLACK)       # grip
gun += profile([(.036, -.058), (.082, -.058), (.116, -.205), (.066, -.205)], .066, PANEL)     # grip panel
gun += profile([(.052, -.222), (.14, -.222), (.146, -.248), (.056, -.248)], .064, EDGE)       # magazine base
for outline in (rect(-.075, -.063, -.095, -.04), [(-.075, -.095), (-.063, -.108), (.036, -.108), (.03, -.095)]):
    gun += profile(outline, .016, STEEL)                                        # trigger guard
gun += profile([(-.022, -.04), (-.01, -.04), (-.016, -.085), (-.03, -.08)], .012, EDGE)       # trigger
pistol_data = gun + arm
pistol = ctx.vertex_array(gun_prog, [(ctx.buffer(pistol_data), "3f 3f 1f", "pos", "nrm", "mat")])
muzzle = gun_mesh([(0, -.02, -.27, .11, .11, .02, 4), (0, -.05, -.27, .03, .17, .02, 4), (0, .02, -.27, .18, .03, .02, 4)])

def noise_sound(seconds, decay, thump, volume):
    out, low = array("h"), 0.0
    for i in range(int(44100 * seconds)):
        a = i / 44100
        low += .5 * (random.uniform(-1, 1) - low)
        v = low * math.exp(-a * decay) + thump * math.sin(math.tau * 80 * a) * math.exp(-a * 20)
        n = int(max(-1, min(1, v)) * 28000 * volume); out.extend((n, n))
    return pygame.mixer.Sound(buffer=out.tobytes())

def gunshot():
    """A muffled city gunshot: short snap, low boom and two soft echoes."""
    size = int(44100 * 1.1)
    dry, soft, deep = [0.0] * int(44100 * .45), 0.0, 0.0
    phase = 0.0
    for i in range(len(dry)):
        a = i / 44100
        noise = random.uniform(-1, 1)
        soft += .22 * (noise - soft); deep += .05 * (soft - deep)
        phase += math.tau * (45 + 90 * math.exp(-a * 30)) / 44100
        v = soft * 1.3 * math.exp(-a * 45) + deep * 3.0 * math.exp(-a * 11) + .55 * math.sin(phase) * math.exp(-a * 16)
        dry[i] = math.tanh(v * 1.4) * min(1, a * 1500) * min(1, (.45 - a) / .05)
    mix = dry + [0.0] * (size - len(dry))
    for delay, level in ((.13, .22), (.31, .12), (.52, .06)):
        start, echo = int(delay * 44100), 0.0
        for i, v in enumerate(dry):
            echo += .12 * (v - echo)           # echoes are duller than the shot
            mix[start + i] += echo * level * 1.8
    out = array("h")
    for v in mix:
        n = int(max(-1, min(1, v)) * 15000); out.extend((n, n))
    return pygame.mixer.Sound(buffer=out.tobytes())

shot_sound = gunshot()
click_sound = noise_sound(.06, 90, 0, .35)

def make_sigh():
    """A short breath in, then a soft voiced "haaah" that falls in pitch."""
    rate, seconds = 44100, 1.9
    samples, states = [], [[0.0, 0.0] for _ in range(4)]
    phase, last, wander, dull = 0.0, 0.0, 0.0, 0.0
    def ramp(a, b, t):
        k = max(0.0, min(1.0, (t - a) / (b - a))); return k * k * (3 - 2 * k)
    for i in range(int(rate * seconds)):
        t = i / rate
        noise = random.uniform(-1, 1)
        dull += .35 * (noise - dull)
        breath_in = ramp(0, .3, t) * (1 - ramp(.34, .46, t))
        out_air = ramp(.55, .68, t) * (1 - ramp(1.0, 1.85, t))
        voicing = ramp(.64, .8, t) * (1 - ramp(.9, 1.6, t))
        # vocal cords: rounded pulses with a slightly unsteady falling pitch
        wander += .001 * (random.uniform(-1, 1) - wander)
        pitch = (175 - 80 * ramp(.6, 1.6, t)) * (1 + wander * .8)
        phase = (phase + pitch / rate) % 1.0
        pulse = .5 - .5 * math.cos(math.pi * phase / .45) if phase < .45 else (
            math.cos(math.pi * (phase - .45) / .4) if phase < .65 else 0.0)
        buzz, last = (pulse - last) * 45, pulse
        source = buzz * voicing * .8 + dull * (out_air * (.55 - .25 * voicing) + breath_in * .2)
        # throat and mouth: resonances drifting from "ah" towards "uh"
        close = ramp(.7, 1.6, t)
        formants = ((730 - 200*close, 110, 1.0), (1150 - 120*close, 140, .6), (2550, 260, .25))
        if t < .5:
            formants = ((900, 500, .5), (1800, 600, .5), (3000, 800, .3))   # inhale is airier
        v = 0.0
        for state, (freq, width, level) in zip(states, formants):
            r = math.exp(-math.pi * width / rate)
            y = source * (1 - r*r) + 2*r*math.cos(math.tau*freq/rate)*state[0] - r*r*state[1]
            state[1], state[0] = state[0], y
            v += y * level
        samples.append(v + dull * (out_air * .012 + breath_in * .006))
    gain = 8500 / max(map(abs, samples))
    out = array("h")
    for v in samples:
        out.extend((int(v * gain),) * 2)
    return pygame.mixer.Sound(buffer=out.tobytes())

SIGH_CHANCE = 0.2          # about 1 reload in 5
sigh_file = Path(__file__).with_name("sigh.wav")    # drop your own recording here to use it instead
sigh_sound = pygame.mixer.Sound(str(sigh_file)) if sigh_file.exists() else make_sigh()

def reload_sounds():
    click_sound.play()
    if random.random() < SIGH_CHANCE and not sigh_sound.get_num_channels():
        sigh_sound.play()

def shoot(origin, yaw, pitch):
    """Instant-hit bullet: damages the nearest enemy, otherwise leaves a bullet hole."""
    d = (math.sin(yaw)*math.cos(pitch), math.sin(pitch), -math.cos(yaw)*math.cos(pitch))
    nearest = 120.0
    for lo, hi in world_shapes:
        enter, leave = 0.0, nearest
        for o, v, a, b in zip(origin, d, lo, hi):
            v = v or 1e-9
            t0, t1 = sorted(((a - o) / v, (b - o) / v))
            enter, leave = max(enter, t0), min(leave, t1)
            if enter > leave: break
        else:
            nearest = enter
    broken = None
    for spot in bottles:
        along = sum((p - o) * v for p, o, v in zip((spot[0], spot[1] + .25, spot[2]), origin, d))
        point = [o + v * along for o, v in zip(origin, d)]
        if 0 < along < nearest and math.hypot(point[0] - spot[0], point[2] - spot[2]) < .17 and -.03 < point[1] - spot[1] < .58:
            nearest, broken = along, spot
    target = None
    for foe in enemies:
        along = sum((p - o) * v for p, o, v in zip(foe["pos"], origin, d))
        miss = math.dist(foe["pos"], [o + v * along for o, v in zip(origin, d)])
        if 0 < along < nearest and miss < foe["radius"]:
            nearest, target = along, foe
    if target: broken = None
    if broken:
        shatter(broken)
    elif target:
        target["hp"] -= 1
        if target["hp"] <= 0: enemies.remove(target)
    elif nearest < 120:
        hx, hy, hz = [o + v * (nearest - .03) for o, v in zip(origin, d)]
        marks.append((hx, hy - .05, hz, .1, .1, .1, ASPHALT))
        del marks[:-40]

# ---------------- the open house: swinging door ----------------
def build_door():
    keep = len(shapes)
    parts = [(.8, .12, 0, 1.6, 2.28, .12, DOOR)]
    for side in (-.07, .07):
        parts += [(.8, .4, side, 1.1, .65, .03, TRIM), (.8, 1.45, side, 1.1, .75, .03, TRIM),
                  (1.38, 1.15, side * 1.4, .1, .1, .06, BRASS)]
    data = build(parts)
    del shapes[keep:]
    return array("f", data)

door_base = build_door()
door_buffer = ctx.buffer(reserve=len(door_base) * 4)
door_vao = ctx.vertex_array(prog, [(door_buffer, "3f 3f 1f", "pos", "nrm", "mat")])
door_open, door_angle = False, 0.0
DOOR_SOLID = (5.85, 8.15, 24.2, 25.0)
DOOR_SHAPE = ((6.2, 0, 24.56), (7.8, 2.4, 24.68))
solids.append(DOOR_SOLID); world_shapes.append(DOOR_SHAPE)

def pose_door(angle):
    """Swing the door inward around its left edge."""
    data, c, s = array("f", door_base), math.cos(angle), math.sin(angle)
    for i in range(0, len(data), 7):
        px_, pz_, nx, nz = data[i], data[i+2], data[i+3], data[i+5]
        data[i], data[i+2] = 6.2 + px_*c - pz_*s, 24.62 + px_*s + pz_*c
        data[i+3], data[i+5] = nx*c - nz*s, nx*s + nz*c
    door_buffer.write(data.tobytes())

def near_door(x, z):
    return math.hypot(x - 7, z - 24.6) < 2.4

def use_door(x, z):
    global door_open
    if upstairs or not near_door(x, z): return
    if door_open:
        a, b, c, d = DOOR_SOLID
        if a < x < b and c < z < d: return          # don't shut it on yourself
        solids.append(DOOR_SOLID); world_shapes.append(DOOR_SHAPE)
    else:
        solids.remove(DOOR_SOLID); world_shapes.remove(DOOR_SHAPE)
    door_open = not door_open
    door_sound.play()

door_sound = noise_sound(.35, 14, .5, .35)
pose_door(0)

# ---------------- glass bottles ----------------
BOTTLES = [(7.6, .92, 29.6), (-8, .55, -6), (-43, 1.0, 30), (-66, .9, 62), (72, .12, 66), (8, .55, 6)]

def bottle_mesh(bx, by, bz):
    data = limb([(bx, by, bz), (bx, by+.3, bz), (bx, by+.39, bz), (bx, by+.52, bz)], [.1, .1, .038, .032], LEAVES)
    data += limb([(bx, by+.09, bz), (bx, by+.22, bz)], [.105, .105], CONCRETE)        # label
    return ctx.vertex_array(prog, [(ctx.buffer(data), "3f 3f 1f", "pos", "nrm", "mat")])

bottles = {spot: bottle_mesh(*spot) for spot in BOTTLES}
shards = []     # [x, y, z, vx, vy, vz, floor, size, age]

def glass_sound():
    out, last = array("h"), 0.0
    pings = [(random.uniform(0, .18), random.uniform(2300, 6500), random.uniform(.1, .3)) for _ in range(16)]
    for i in range(int(44100 * .6)):
        a = i / 44100
        noise = random.uniform(-1, 1)
        v = (noise - last) * .35 * math.exp(-a * 28); last = noise
        for start, freq, vol in pings:
            if a > start:
                v += vol * .5 * math.exp(-(a - start) * 22) * math.sin(math.tau * freq * (a - start))
        n = int(max(-1, min(1, v)) * 14000); out.extend((n, n))
    return pygame.mixer.Sound(buffer=out.tobytes())

smash_sound = glass_sound()

def shatter(spot):
    bx, by, bz = spot
    del bottles[spot]
    smash_sound.play()
    floor = by + .01                      # lands on whatever the bottle stood on
    for _ in range(28):
        shards.append([bx, by + random.uniform(0, .45), bz, random.uniform(-.8, .8), random.uniform(0, 2.2),
                       random.uniform(-.8, .8), floor, random.uniform(.03, .08), 0.0])

def draw_shards(dt):
    if not shards: return
    for p in shards:
        p[8] += dt
        if p[1] > p[6]:
            p[4] -= 9.8 * dt
            p[0] += p[3] * dt; p[1] = max(p[6], p[1] + p[4] * dt); p[2] += p[5] * dt
    shards[:] = [p for p in shards if p[8] < 30]
    if not shards: return
    keep = len(shapes)
    data = ctx.buffer(build([(p[0], p[1], p[2], p[7], p[7] * .4, p[7], LEAVES if i % 3 else CONCRETE)
                             for i, p in enumerate(shards)]))
    del shapes[keep:]
    vao_ = ctx.vertex_array(prog, [(data, "3f 3f 1f", "pos", "nrm", "mat")])
    vao_.render(); vao_.release(); data.release()

upstairs, height = False, 0.0

def on_stairs(a, b):
    return 2.8 < a < 4.45 and 27 < b < 31.5

def blocked(a, b):
    if on_stairs(a, b):
        if not 3.1 <= a <= 4.15: return True
        return not on_stairs(x, z) and not (z >= 31.5 if upstairs else z <= 27)   # only from the right end
    if on_stairs(x, z) and not 3.1 <= a <= 4.15: return True
    level = upper_solids if upstairs or (on_stairs(x, z) and b >= 31.5) else solids
    if on_stairs(x, z) and b <= 27: level = solids        # stepping off the bottom stair
    return any(q[0] < a < q[1] and q[2] < b < q[3] for q in level)

# ---------------- lighter ----------------
BRASS_C, FLAME, CORE, BLUE = 8, 9, 10, 11
holding, raise_ = "pistol", 0.0
lighter_body = profile(rect(.025, .095, -.14, .02), .05, BRASS_C)                  # case
lighter_body += profile(rect(.022, .098, -.045, -.038), .054, BLACK)               # lid seam
lighter_body += profile(rect(.035, .085, .02, .055), .036, STEEL)                  # wind guard
for k in range(3):
    lighter_body += profile(rect(.043 + k*.013, .049 + k*.013, .028, .047), .038, BLACK)   # vent holes
lighter_body += profile(rect(.088, .102, .02, .045), .016, EDGE)                   # striker wheel
lighter_mesh = ctx.vertex_array(gun_prog, [(ctx.buffer(lighter_body + arm), "3f 3f 1f", "pos", "nrm", "mat")])
flick_sound = noise_sound(.09, 60, 0, .4)

def draw_flame(t):
    """A new flame shape every frame: it sways, stretches and flickers."""
    sway = .007 * math.sin(t*9.1) + .004 * math.sin(t*23.0) + random.uniform(-.0015, .0015)
    tall = 1 + .14 * math.sin(t*13.7) + .08 * math.sin(t*31.0) + random.uniform(-.06, .06)
    def tongue(colour, size, z, base):
        return limb([(0, base, z), (sway*.2, base + .025*tall*size, z), (sway*.6, base + .065*tall*size, z),
                     (sway*1.8, base + .13*tall*size, z)], [.009*size, .024*size, .015*size, .001], colour)
    data = ctx.buffer(tongue(FLAME, 1.0, .055, .058) + tongue(CORE, .55, .082, .062)
                      + limb([(0, .055, .075), (0, .073, .075)], [.016, .008], BLUE))
    shape = ctx.vertex_array(gun_prog, [(data, "3f 3f 1f", "pos", "nrm", "mat")])
    shape.render(); shape.release(); data.release()
    return tall

def switch_to(item):
    global holding, raise_, reload_left
    if item == holding or cut is not None: return
    holding, raise_, reload_left = item, 1.0, 0.0        # dips down and comes back up
    (flick_sound if item == "lighter" else click_sound).play()

# ---------------- the ritual: appears once every bottle is broken ----------------
RITUAL = (0.0, 18.0)                       # where the player starts
CANDLES = [(RITUAL[0] + 2.2 * math.sin(k * math.tau / 5), RITUAL[1] - 2.2 * math.cos(k * math.tau / 5)) for k in range(5)]
lit = set()
ritual_on = False
rumble = tones(4.0, [(0, 55, .5), (0, 58, .4), (.1, 82, .25), (.6, 41, .4)], .9)
whoosh = noise_sound(.35, 9, 0, .25)

wax = build([(cx_, 0, cz_, .2, .42, .2, PAVING) for cx_, cz_ in CANDLES]
            + [(cx_, .42, cz_, .03, .06, .03, ASPHALT) for cx_, cz_ in CANDLES])
wax_vao = ctx.vertex_array(prog, [(ctx.buffer(wax), "3f 3f 1f", "pos", "nrm", "mat")])

def candle_near(x, z):
    """The unlit candle within reach, if there is one."""
    if ritual_on and not boss_done:
        for k, spot in enumerate(CANDLES):
            if k not in lit and math.dist((x, z), spot) < 1.6:
                return k
    return None

def light_candle(x, z):
    k = candle_near(x, z)
    if k is not None and holding == "lighter":
        lit.add(k); whoosh.play()

def draw_ritual(t):
    tops = [.42 - .34 * melt[k] for k in range(5)]
    holder = ctx.buffer(build([(cx_, 0, cz_, .2 + .1 * melt[k], tops[k], .2 + .1 * melt[k], PAVING) for k, (cx_, cz_) in enumerate(CANDLES)]
                              + [(cx_, tops[k], cz_, .03, .06, .03, ASPHALT) for k, (cx_, cz_) in enumerate(CANDLES)]))
    shape = ctx.vertex_array(prog, [(holder, "3f 3f 1f", "pos", "nrm", "mat")])
    shape.render(); shape.release(); holder.release()
    if not lit: return
    data = b""
    for k in lit:
        cx_, cz_ = CANDLES[k]
        sway = .015 * math.sin(t * 8 + k * 2) + random.uniform(-.004, .004)
        tall = 1 + .2 * math.sin(t * 13 + k) + random.uniform(-.08, .08)
        base = tops[k] + .05
        tall *= 1 - .75 * melt[k]
        data += limb([(cx_, base, cz_), (cx_ + sway*.4, base + .06*tall, cz_), (cx_ + sway*2, base + .24*tall, cz_)],
                     [.03, .065, .002], FIRE, 7)
    holder = ctx.buffer(data)
    shape = ctx.vertex_array(prog, [(holder, "3f 3f 1f", "pos", "nrm", "mat")])
    shape.render(); shape.release(); holder.release()

# ---------------- the shadow ----------------
day = 0.0
# ---------------- lying down on the bed ----------------
sleep, sleep_dir = None, 1.0          # seconds into the animation; -1 direction = getting up
SLEEP_END = 8.5
lid_prog = ctx.program(vertex_shader="""#version 330
in vec2 xy; out vec2 s; void main(){ s=xy; gl_Position=vec4(xy,0,1); }""", fragment_shader="""#version 330
in vec2 s; out vec4 color; uniform float shut;
void main(){ float gap = (1.-shut) * (1.35 - .35*s.x*s.x);              // curved eyelids
  color = vec4(0,0,0, shut>.995 ? 1. : smoothstep(gap-.12, gap+.04, abs(s.y))); }""")
lids = ctx.vertex_array(lid_prog, [(ctx.buffer(array("f", (-1,-1, 1,-1, -1,1, 1,1)).tobytes()), "2f", "xy")])

def near_bed(x, z):
    return upstairs and math.hypot(max(0, 9.1 - x, x - 10.9), max(0, 30.3 - z, z - 33.1)) < 1.0

def bed_view(s_, stand, yaw, pitch):
    """Camera and eyelids, s_ seconds after pressing E: sit on the bed, lie back, close your eyes."""
    ease = lambda a, b: max(0.0, min(1.0, (s_ - a) / (b - a))) ** 2 * (3 - 2 * max(0.0, min(1.0, (s_ - a) / (b - a))))
    sit, lie = ease(0, 1.6), ease(1.6, 3.6)
    seat, pillow = (10.0, 4.75, 31.7), (10.0, 4.22, 32.55)
    pos = [a + (b - a) * sit for a, b in zip(stand, seat)]
    pos = tuple(a + (b - a) * lie for a, b in zip(pos, pillow))
    turn = (-yaw + math.pi) % math.tau - math.pi                 # face the foot of the bed
    look = pitch + (-.15 - pitch) * sit
    look += (.85 - look) * lie                                    # up towards the ceiling
    # two slow, heavy blinks and then closed
    shut = max(.55 * ease(4.2, 4.8) * (1 - ease(4.9, 5.5)), .75 * ease(5.9, 6.6) * (1 - ease(6.7, 7.2)), ease(7.4, SLEEP_END))
    return pos, yaw + turn * sit, look, shut

def move_player(nx, nz, nyaw, npitch, up_, h_):
    global x, z, yaw, pitch, upstairs, height
    x, z, yaw, pitch, upstairs, height = nx, nz, nyaw, npitch, up_, h_

def use_bed(x, z):
    global sleep, sleep_dir, waking
    if cut is not None or rit is not None: return
    if x < -200:                              # in the sewer: climb the ladder back to bed
        if math.dist((x, z), LADDER) < 2:
            move_player(8.4, 31.2, -math.pi / 2, -.2, True, 3.2)
            sleep, sleep_dir = SLEEP_END, -1.0
        return
    if sleep is not None and sleep >= SLEEP_END and sleep_dir > 0:      # wake up... somewhere else
        move_player(SX - 4, 3.0, 0.0, 0.0, False, 0.0)
        sleep, waking = None, 3.0
        return
    if sleep is None:
        if near_bed(x, z): sleep, sleep_dir = 0.0, 1.0
    else:
        if sleep_dir > 0 and sleep >= 1.6:    # press E again to get up, turning left
            move_player(x, z, -math.pi / 2, -.2, upstairs, height)
            sleep_dir = -1.0

boss, boss_done, rit = None, False, None        # rit = seconds into the burning-out scene
boss_hp, blink, melt = 0, 0.0, [0.0] * 5
gloom, beat_wait = 0.0, 0.0
SCARE_VOLUME = 0.7        # jump scare screech: 0 = silent, 1 = full
scare, scare_wait = 0.0, 8.0     # time left in the scare, time until it may strike again

def make_screech():
    out, phases = array("h"), [0.0, 0.0, 0.0]
    for i in range(int(44100 * 1.0)):
        a = i / 44100
        v = random.uniform(-.5, .5)
        for k, f in enumerate((620, 657, 931)):                        # clashing notes, bending upwards
            phases[k] = (phases[k] + f * (1 + .5 * a + .04 * math.sin(a * 90)) / 44100) % 1.0
            v += (2 * phases[k] - 1) * .5
        n = int(math.tanh(v * 1.6) * min(1, a * 200) * min(1, (1.0 - a) / .35) * 17000); out.extend((n, n))
    return pygame.mixer.Sound(buffer=out.tobytes())

screech = make_screech()
screech.set_volume(SCARE_VOLUME)

heartbeat = tones(.6, [(0, 52, .8), (0, 78, .3), (.19, 48, .6), (.19, 72, .2)], 16)

def make_kids():
    """Synthesized children laughing, squealing and sing-songing, then warped like a damaged tape (seamless loop)."""
    rate, seconds = 22050, 9
    size = rate * seconds
    mix = [0.0] * size
    rng = random.Random(13)

    def voice(start, length, f0, f1, volume, backwards=False):
        states, phase, out = [[0.0, 0.0], [0.0, 0.0]], 0.0, []
        count = int(rate * length)
        for i in range(count):
            k = i / count
            pitch = (f0 + (f1 - f0) * k) * (1 + .025 * math.sin(k * length * 40))
            phase = (phase + pitch / rate) % 1.0
            source = (1 - 2 * phase) + rng.uniform(-.25, .25)                  # voice plus breath
            v = 0.0
            for state, (freq, width, level) in zip(states, ((950, 180, 1.0), (2700, 350, .6))):
                r = math.exp(-math.pi * width / rate)
                y = source * (1 - r) + 2*r*math.cos(math.tau*freq/rate)*state[0] - r*r*state[1]
                state[1], state[0] = state[0], y
                v += y * level
            out.append(v * volume * math.sin(math.pi * k) ** .7)
        if backwards: out.reverse()
        first = int(start * rate)
        for i, v in enumerate(out):
            mix[(first + i) % size] += v

    for start, high in ((.2, 520), (3.1, 640), (6.4, 470)):                    # giggles: ha-ha-ha
        for n in range(6):
            voice(start + n * .14, .11, high - n * 22, high - n * 30 - 40, 1.0)
    for n, note in enumerate((392, 330, 440, 392, 330, 262)):                  # a sing-song taunt
        voice(1.4 + n * .34, .32, note, note * .99, .8)
        voice(5.0 + n * .42, .40, note * .75, note * .72, .5, backwards=True)
    voice(2.5, .7, 600, 900, .6)                                               # squeals
    voice(7.6, .9, 850, 420, .7, backwards=True)

    peak = max(map(abs, mix))
    warped = []
    for i in range(size):                                                      # tape warble, grit, crushing
        j = i + 260 * math.sin(math.tau * 3 * i / size) + 45 * math.sin(math.tau * 47 * i / size)
        v = mix[int(j - j % 3) % size] / peak
        warped.append(math.tanh(v * 3.5))
    echo = int(rate * .29)
    out = array("h")
    for i in range(size):
        v = warped[i] + .5 * warped[i - echo] + .34 * warped[i - echo * 2] + .24 * warped[i - echo * 3]
        v += .17 * warped[i - echo * 4] + .12 * warped[i - echo * 5] + .08 * warped[i - echo * 7]
        n = int(max(-1, min(1, v / 2.1)) * 16000)
        out.extend((n, n, n, n))                                               # back up to 44.1 kHz stereo
    return pygame.mixer.Sound(buffer=out.tobytes())

KIDS_VOLUME = 0.8          # the creature's children sounds: 0 = off, 1 = full
kids_sound = make_kids()
kids_channel = None

def shadow_body():
    """The balloon keeper: a floating ragged shroud, a cracked porcelain mask and a red balloon."""
    d = limb([(0, .75, 0), (0, 1.5, 0), (0, 2.15, 0), (0, 2.4, -.02)], [.46, .27, .3, .1], SHADOW, 12)      # shroud
    d += limb([(0, 2.25, -.06), (0, 2.55, -.08), (0, 2.95, -.02), (0, 3.08, .1)], [.2, .33, .25, .03], SHADOW, 12)  # hood
    for k in range(11):                                                                  # torn strips at the hem
        a = k * math.tau / 11
        x_, z_, low = math.cos(a) * .4, math.sin(a) * .4, .08 + (k * 5 % 7) * .07
        d += limb([(x_, .9, z_), (x_*1.2, low + .3, z_*1.2), (x_*1.05, low, z_*1.35)], [.11, .05, .004], SHADOW, 5)
    # the mask
    d += limb([(0, 2.33, .2), (0, 2.45, .2), (0, 2.64, .2), (0, 2.82, .19), (0, 2.91, .17)],
              [.02, .13, .2, .17, .03], BONE, 12)
    for s in (-1, 1):
        d += limb([(s*.085, 2.62, .385), (s*.095, 2.69, .395), (s*.088, 2.75, .37)], [.012, .055, .012], SHADOW, 8)  # hollow eyes
        d += limb([(0, 2.49, .39), (s*.07, 2.5, .385), (s*.13, 2.55, .34)], [.016, .014, .004], SHADOW, 5)          # smile
    d += limb([(.02, 2.9, .34), (.07, 2.8, .39), (.04, 2.74, .4), (.1, 2.62, .39)], [.005, .009, .007, .003], SHADOW, 4)   # crack
    # arms: one reaches for you, one holds the balloon
    for s, elbow, hand in ((-1, (-.55, 1.65, .1), (-.5, 1.55, .72)), (1, (.6, 1.7, .05), (.72, 2.05, .3))):
        d += limb([(s*.22, 2.15, 0), elbow, hand], [.08, .045, .028], SHADOW)
        for k in range(4):
            spread = (k - 1.5) * .06
            d += limb([hand, (hand[0] + spread, hand[1] - .06, hand[2] + .16), (hand[0] + spread*1.5, hand[1] - .26, hand[2] + .2)],
                      [.022, .016, .003], BONE, 4)
    d += limb([(.72, 2.05, .3), (.85, 2.6, .28), (.8, 3.12, .26)], [.009, .009, .009], BONE, 4)          # string
    d += limb([(.8, 3.1, .26), (.8, 3.18, .26), (.8, 3.38, .26), (.8, 3.58, .26), (.8, 3.67, .26)],
              [.03, .14, .26, .19, .02], PALE, 12)                                                       # balloon
    return array("f", d)

body_base = shadow_body()
body_buffer = ctx.buffer(reserve=len(body_base) * 4)
body_vao = ctx.vertex_array(prog, [(body_buffer, "3f 3f 1f", "pos", "nrm", "mat")])
scream = tones(2.5, [(0, 196, .3), (0, 207, .3), (.05, 98, .4), (.2, 311, .15)], 1.6)

def open_line(ax, az, bx, bz):
    for i in range(41):
        a, b = ax + (bx - ax) * i / 40, az + (bz - az) * i / 40
        if any(q[0] < a < q[1] and q[2] < b < q[3] for q in solids): return False
    return True

def teleport(x, z, yaw, ahead=False):
    """Jump somewhere the player can see it."""
    for _ in range(60):
        angle = yaw + random.uniform(-.5, .5) if ahead else random.uniform(0, math.tau)
        r = random.uniform(4, 9)
        a, b = x + math.sin(angle) * r, z - math.cos(angle) * r
        if (abs(a - PX) < 19 and abs(b) < 19 if x > 200 else abs(a) < 86 and abs(b) < 86) and not (2 < a < 12 and 24 < b < 34) and open_line(x, z, a, b):
            boss["pos"] = (a, 1.6, b); return
    boss["pos"] = (PX + random.uniform(-6, 6), 1.6, random.uniform(-2, 2)) if x > 200 else (random.uniform(-10, 10), 1.6, random.uniform(15, 21))

def draw_shadow(x, z, t):
    bx, _, bz = boss["pos"]
    face = math.atan2(x - bx, z - bz)
    c, s = math.cos(face), math.sin(face)
    data = array("f", body_base)
    for i in range(0, len(data), 7):
        px_, py_, pz_ = data[i], data[i+1], data[i+2]
        px_ += (.025 * math.sin(t * 23 + py_ * 9) + (.16 if math.sin(t * 7.3) > .93 else 0) * (py_ > 2.1)) * (data[i+6] == SHADOW or py_ > 2.1)     # it never holds still
        data[i], data[i+2] = bx + px_*c + pz_*s, bz - px_*s + pz_*c
        data[i+1] = py_ + .1 + .09 * math.sin(t * 2.1) - (.95 if scare > 0 else 0)            # it floats
        nx_, nz_ = data[i+3], data[i+5]
        data[i+3], data[i+5] = nx_*c + nz_*s, -nx_*s + nz_*c
    body_buffer.write(data.tobytes())
    body_vao.render()

# ---------------- second level: the playground ----------------
PX = 400.0                                   # built far off, hidden from the town by the fog
home, arrive = (0.0, 18.0, 0.0), 99.0

def playground():
    parts = [(PX, -1, 0, 44, 1, 44, PAVING), (PX - 11, 0, 8, 8, .06, 8, CONCRETE)]          # ground, sandpit
    for k in range(-21, 22):                                                              # iron fence
        for a, b in ((PX + k, -21), (PX + k, 21), (PX - 21, k), (PX + 21, k)):
            parts.append((a, 0, b, .09, 1.15, .09, RUST))
    for y in (.35, .95):
        for s_ in (-21, 21): parts += [(PX, y, s_, 42, .1, .1, RUST), (PX + s_, y, 0, .1, .1, 42, RUST)]
    for dx_ in (-4.0, 4.0):                                                               # swing frame
        parts.append((PX + dx_, 0, -12, .2, 3.4, .2, WRAP_R))
    parts.append((PX, 3.3, -12, 8.4, .2, .2, WRAP_R))
    for k in range(8):                                                                    # slide: ladder and chute
        parts.append((PX + 12, .3 * k, -2 - k * .12, 1.0, .08, .25, WRAP_B))
    for side in (-.55, .55): parts.append((PX + 12 + side, 0, -2.9, .12, 3.4, .12, WRAP_B))
    parts.append((PX + 12, 2.4, -3.5, 1.2, .12, 1.2, WRAP_B))
    for k in range(20):
        parts.append((PX + 12, 2.4 - k * .115, -4.2 - k * .22, .9, .08, .25, RIBBON))
    parts += [(PX, 0, -2, .4, .6, .6, RUST), (PX, .6, -2, 4.6, .14, .5, WRAP_G),             # seesaw
              (PX - 2, .74, -2, .08, .5, .5, RUST), (PX + 2, .74, -2, .08, .5, .5, RUST)]
    for dx_, dz_ in ((-17, -17), (17, -17), (-17, 17), (17, 17)):                          # lamps
        parts += [(PX + dx_, 0, dz_, .2, 4.6, .2, RUST), (PX + dx_, 4.6, dz_, .5, .3, .5, LAMP)]
    data = build(parts)
    data += limb([(PX + 11, .1, 8), (PX + 11, .45, 8)], [2.0, 2.0], WRAP_B, 12)              # merry-go-round
    data += limb([(PX + 11, .45, 8), (PX + 11, 1.5, 8)], [.12, .12], RIBBON)
    for k in range(6):
        a = k * math.tau / 6
        data += limb([(PX + 11 + 1.8*math.cos(a), .45, 8 + 1.8*math.sin(a)), (PX + 11 + 1.4*math.cos(a), 1.2, 8 + 1.4*math.sin(a)),
                      (PX + 11, 1.35, 8)], [.05, .05, .05], RIBBON, 6)
    solids.extend([(PX - 22, PX - 20.7, -22, 22), (PX + 20.7, PX + 22, -22, 22), (PX - 22, PX + 22, -22, -20.7),
                   (PX - 22, PX + 22, 20.7, 22), (PX + 8.7, PX + 13.3, 5.7, 10.3), (PX + 11, PX + 13, -9.2, -1.4),
                   (PX - 2.6, PX + 2.6, -2.6, -1.4), (PX - 4.4, PX - 3.6, -12.4, -11.6), (PX + 3.6, PX + 4.4, -12.4, -11.6),
                   (PX - 14.4, PX - 13.6, -6.4, -3.6), (PX - 10.4, PX - 9.6, -6.4, -3.6)])
    return ctx.vertex_array(prog, [(ctx.buffer(data), "3f 3f 1f", "pos", "nrm", "mat")])

playground_vao = playground()

def park_extras():
    """Lawn, trees, flowers and playground details."""
    rng = random.Random(9)
    parts = [(PX + sx, -1, sz, w, .98, d, GRASS) for sx, sz, w, d in ((-42, 0, 40, 124), (42, 0, 40, 124), (0, -42, 44, 40), (0, 42, 44, 40))]
    for x_ in (PX - 15.2, PX - 6.8):                                                          # sandpit edging
        parts.append((x_, 0, 8, .4, .25, 8.8, WOOD))
    for z_ in (3.8, 12.2): parts.append((PX - 11, 0, z_, 8, .25, .4, WOOD))
    for bx_, bz_ in ((-9, -19), (9, -19), (-9, 19), (9, 19)):                              # benches
        back = -.32 if bz_ < 0 else .32
        parts += [(PX + bx_, .4, bz_, 2.4, .14, .7, WOOD), (PX + bx_, .54, bz_ + back, 2.4, .6, .1, WOOD),
                  (PX + bx_ - 1, 0, bz_, .14, .4, .6, RUST), (PX + bx_ + 1, 0, bz_, .14, .4, .6, RUST)]
        solids.append((PX + bx_ - 1.5, PX + bx_ + 1.5, bz_ - .7, bz_ + .7))
    for side in (-1.0, 1.0):                                                                   # climbing bars
        for k in (0, 4.0): parts.append((PX - 14 + k, 0, -5 + side, .16, 2.4, .16, WRAP_G))
        parts.append((PX - 12, 2.4, -5 + side, 4.2, .12, .12, WRAP_G))
    parts += [(PX - 14 + k * .5, 2.4, -5, .1, .1, 2, RIBBON) for k in range(9)]
    for k in range(40):                                                                        # bunting between lamps
        sag = 4.5 - .9 * math.sin((k + .5) / 40 * math.pi)
        for z_ in (-17, 17):
            parts.append((PX - 17 + (k + .5) * .85, sag - .25, z_, .35, .3, .04, (WRAP_R, RIBBON, WRAP_B, WRAP_G)[k % 4]))
            parts.append((PX - 17 + (k + .5) * .85, sag + .03, z_, .87, .05, .05, RUST))        # the string
    for _ in range(420):                                                                       # tufts and flowers
        a, r = rng.uniform(0, math.tau), rng.uniform(23, 38)
        fx, fz = PX + r * math.cos(a), r * math.sin(a)
        if max(abs(fx - PX), abs(fz)) < 22.3: continue
        parts.append((fx, -.02, fz, .1, rng.uniform(.2, .45), .1, GRASS))
        if rng.random() < .25: parts.append((fx, .4, fz, .18, .12, .18, rng.choice((RIBBON, WRAP_R, PALE if False else CONCRETE))))
    data = build(parts)
    spots = []
    for ring, count in ((26, 34), (33, 40), (41, 36)):
        for k in range(count):
            spots.append((ring, (k + rng.uniform(-.3, .3)) / count * math.tau))
    for ring, a in spots:                                                                      # trees, square rings
        c_, s_ = math.cos(a), math.sin(a)
        stretch = ring / max(abs(c_), abs(s_))
        tx, tz = PX + c_ * stretch, s_ * stretch
        h = rng.uniform(.8, 1.35)
        data += limb([(tx, 0, tz), (tx, 2.2*h, tz)], [.3*h, .2*h], WOOD, 6)
        if rng.random() < .55:                                                                 # pine
            for base, rad in ((1.4, 2.1), (2.9, 1.6), (4.3, 1.1)):
                data += limb([(tx, base*h, tz), (tx, (base + 2.3)*h, tz)], [rad*h, .03], LEAVES, 7)
        else:                                                                                  # round crown
            data += limb([(tx, y*h, tz) for y in (1.8, 2.7, 4.2, 5.3)], [.3, 2.1*h, 1.9*h, .2], GRASS, 7)
    return ctx.vertex_array(prog, [(ctx.buffer(data), "3f 3f 1f", "pos", "nrm", "mat")])

park_vao = park_extras()

def draw_smoke(t):
    """Black wisps curling up off the creature."""
    bx, _, bz = boss["pos"]
    data = b""
    for k in range(14):
        rise = (t * .55 + k * .137) % 1.0
        a = k * 2.4 + t * 1.3
        px_, py_, pz_ = bx + math.cos(a) * (.3 + .5*rise), .05 + rise * 1.3, bz + math.sin(a) * (.3 + .5*rise)
        r = .09 * (1 - rise) + .015
        data += limb([(px_, py_, pz_), (px_ + .06*math.sin(a), py_ + .2, pz_), (px_, py_ + .42, pz_ + .05)], [.01, r, .005], SHADOW, 4)
    holder = ctx.buffer(data)
    shape = ctx.vertex_array(prog, [(holder, "3f 3f 1f", "pos", "nrm", "mat")])
    shape.render(); shape.release(); holder.release()

def draw_swings(t):
    """The empty swings rock on their own."""
    data = b""
    for k, dx_ in enumerate((-2.4, 0.0, 2.4)):
        angle = .42 * math.sin(t * 1.7 + k * 2.1)
        y, z_ = 3.3 - 2.6 * math.cos(angle), -12 + 2.6 * math.sin(angle)
        for side in (-.35, .35):
            data += limb([(PX + dx_ + side, 3.3, -12), (PX + dx_ + side, y, z_)], [.07, .07], RUST, 4)
        data += limb([(PX + dx_ - .45, y, z_), (PX + dx_ + .45, y, z_)], [.16, .16], RIBBON, 6)
    holder = ctx.buffer(data)
    shape = ctx.vertex_array(prog, [(holder, "3f 3f 1f", "pos", "nrm", "mat")])
    shape.render(); shape.release(); holder.release()

# ---------------- sewer level ----------------
SX = -400.0                                   # built far off, like the playground
LADDER = (SX - 25.0, -32.0)
waking = 0.0                                  # eyes opening after a jump between places

def sewer():
    cells = set()
    for x0, x1, z0, z1 in ((-6, 6, -36, 6), (-26, -6, -36, -28), (6, 20, -16, -10)):   # main tunnel and two branches
        cells |= {(i, j) for i in range(x0, x1, 2) for j in range(z0, z1, 2)}
    channel = {(i, j) for i, j in cells if -2 <= i < 2 and -34 <= j < 4 and j not in (-16, -14)}
    parts, walls = [], []
    for i, j in cells:
        cx_, cz_ = SX + i + 1, j + 1
        if (i, j) in channel:
            parts.append((cx_, -1.4, cz_, 2, 1, 2, WATER))
            for di, dj in ((2, 0), (-2, 0), (0, 2), (0, -2)):                           # channel sides
                if (i + di, j + dj) not in channel:
                    parts.append((cx_ + di*.5, -1.4, cz_ + dj*.5, .1 if di else 2, 1.4, .1 if dj else 2, CONCRETE))
        else:
            parts.append((cx_, -1, cz_, 2, 1, 2, CONCRETE))
        parts.append((cx_, 4, cz_, 2, .4, 2, BRICK))                                    # ceiling
        for di, dj in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            if (i + di, j + dj) not in cells:
                walls.append((cx_ + di*.6, cz_ + dj*.6, .4 if di else 2, .4 if dj else 2))
    for wx, wz, w, d in walls:
        parts.append((wx, -1, wz, w, 5.2, d, BRICK))
        solids.append((wx - w/2 - .35, wx + w/2 + .35, wz - d/2 - .35, wz + d/2 + .35))
        world_shapes.append(((wx - w/2, -1, wz - d/2), (wx + w/2, 4.2, wz + d/2)))
    for k in range(-32, 6, 8):                                                          # lamps and arches
        parts.append((SX, 3.82, k, .7, .18, .35, LAMP))
        for side in (-5.75, 5.75): parts.append((SX + side, 0, k + 4, .5, 4, .6, CONCRETE))
    for k in (-24, -16, -8): parts.append((SX + k, 3.82, -32, .35, .18, .7, LAMP))
    for k in range(9):                                                                  # ladder and hatch
        parts.append((SX - 25.75, .35 + k * .45, -32, .1, .07, .8, RIBBON))
    for side in (-.45, .45): parts.append((SX - 25.75, 0, -32 + side, .12, 4, .1, RUST))
    parts.append((SX - 25.2, 3.95, -32, 1.3, .05, 1.3, LAMP))
    for k in range(-32, 6, 8):                                                          # pillars are solid
        for side in (-5.75, 5.75): solids.append((SX + side - .55, SX + side + .55, k + 3.4, k + 4.6))
    for k in (-30, -20, -6):                                                            # so are the outflow pipes
        solids.append((SX + 4.55, SX + 6.2, k - .85, k + .85))
        world_shapes.append(((SX + 4.9, .35, k - .55), (SX + 6, 1.45, k + .55)))
    for side in (-5.45, 5.45):
        world_shapes.append(((SX + side - .2, 2.68, -27.5), (SX + side + .2, 3.47, 5.5)))
    data = build(parts)
    for side in (-5.45, 5.45):                                                          # pipes
        for y, r in ((2.9, .22), (3.35, .12)):
            data += limb([(SX + side, y, -27.5), (SX + side, y, 5.5)], [r, r], RUST, 8)
    for k in (-30, -20, -6):                                                            # outflow pipes
        data += limb([(SX + 5.9, .9, k), (SX + 4.9, .9, k)], [.55, .55], RUST, 10)
    return ctx.vertex_array(prog, [(ctx.buffer(data), "3f 3f 1f", "pos", "nrm", "mat")])

sewer_vao = sewer()

def trash_bags():
    """The dumping ground at the end of the right-hand tunnel."""
    rng, data = random.Random(8), b""

    def skin(rings, colour):
        """Join rings of points with flat facets, which reads as creased plastic."""
        out = array("f")
        for low, high in zip(rings, rings[1:]):
            for j in range(len(low)):
                k = (j + 1) % len(low)
                for tri in ((low[j], low[k], high[k]), (low[j], high[k], high[j])):
                    u = [tri[1][i] - tri[0][i] for i in range(3)]; v = [tri[2][i] - tri[0][i] for i in range(3)]
                    n = [u[2]*v[1]-u[1]*v[2], u[0]*v[2]-u[2]*v[0], u[1]*v[0]-u[0]*v[1]]
                    size_ = math.hypot(*n) or 1
                    for point in tri: out.extend((*point, *(c_ / size_ for c_ in n), colour))
        return out.tobytes()

    SIDES = 11
    def ring(px_, py_, pz_, r, wobble):
        return [(px_ + math.cos(j*math.tau/SIDES) * r * rng.uniform(1-wobble, 1+wobble), py_ + rng.uniform(-wobble, wobble) * r * .25,
                 pz_ + math.sin(j*math.tau/SIDES) * r * rng.uniform(1-wobble, 1+wobble)) for j in range(SIDES)]

    def bag(px_, pz_, size, lift=0.0):
        lx_, lz_ = rng.uniform(-.14, .14), rng.uniform(-.14, .14)          # each one slumps its own way
        shape_ = ((0, .40, .05), (.07, .55, .14), (.24, .57, .18), (.44, .49, .2), (.6, .32, .22), (.7, .13, .2), (.76, .05, .1),
                  (.82, .09, .5), (.88, .13, .7), (.9, .01, 0))              # pinched neck, ragged tie
        return skin([ring(px_ + lx_*y*size, lift + max(0, y*size), pz_ + lz_*y*size, r*size, w) if y else
                     ring(px_, lift + .005, pz_, r*size, w) for y, r, w in shape_], ASPHALT)

    for bx_, bz_, size, lift in ((19.35, -15.35, 1.1, 0), (19.3, -14.35, 1.2, 0), (19.35, -13.35, 1.05, 0), (19.4, -12.5, .85, 0),
                                 (19.45, -14.85, .85, .55), (19.45, -13.85, .8, .6),                  # second layer
                                 (18.5, -15.4, .95, 0), (18.6, -14.55, .7, 0),                        # slid off the front
                                 (19.25, -10.6, 1.0, 0), (18.3, -10.5, .75, 0)):                      # a few more in the far corner
        data += bag(SX + bx_, bz_, size, lift)

    # the torn one: a slumped sack whose front lip has given way (the player approaches from -x)
    ox, oz = SX + 17.8, -12.5
    def mouth(r, height, sag, wobble):
        points = ring(ox, height, oz, r, wobble)
        return [(a, b - sag * max(0.0, -math.cos(j*math.tau/SIDES)) ** 2, c_) for j, (a, b, c_) in enumerate(points)]
    data += skin([ring(ox, .005, oz, .45, .06), ring(ox, .16, oz, .66, .12), mouth(.7, .52, .12, .15),
                  mouth(.56, .82, .44, .16), mouth(.66, 1.02, .6, .22), mouth(.54, .94, .52, .12), mouth(.44, .62, .26, .08)], ASPHALT)
    # thick paste sitting down inside the sack, only gently heaped
    data += skin([ring(ox, .36, oz, .50, .04), ring(ox + .01, .49, oz, .41, .10), ring(ox + .03, .55, oz, .27, .14),
                  ring(ox + .02, .59, oz + .01, .13, .2), ring(ox + .02, .60, oz, .01, 0)], WRAP_R)
    # a thin flat tongue of it over the broken lip, clinging to the plastic down to the floor
    path = ((-.38, .46, .17, .035), (-.57, .42, .14, .03), (-.69, .27, .11, .03), (-.75, .11, .14, .03), (-.86, .015, .25, .022))
    data += skin([[(ox + dx_ + tall*math.sin(a), y + tall*math.cos(a), oz + w*math.sin(a) + rng.uniform(-.02, .02))
                   for a in (j*math.tau/8 for j in range(8))] for dx_, y, w, tall in path], WRAP_R)

    def chunk(cx_, cy_, cz_, r):                                # a small angular piece, mostly sunk
        def band(height, width):
            return [(cx_ + math.cos(j*math.tau/5)*r*width*rng.uniform(.5, 1.5), cy_ + r*height*rng.uniform(.6, 1.3),
                     cz_ + math.sin(j*math.tau/5)*r*width*rng.uniform(.5, 1.5)) for j in range(5)]
        return skin([band(-.5, .8), band(.15, 1.0), [(cx_, cy_ + r*.6, cz_)] * 5], WRAP_G)

    for _ in range(24):                                         # bits in the sack, following the surface
        a, r = rng.uniform(0, math.tau), .40 * math.sqrt(rng.random())
        data += chunk(ox + .02 + r*math.cos(a), .60 - .3*r*r/.4 + .022, oz + r*math.sin(a), rng.uniform(.048, .085))
    for _ in range(16):                                         # and strewn through the pool on the floor
        data += chunk(ox - rng.uniform(.8, 1.6), .032, oz + rng.uniform(-.3, .3), rng.uniform(.035, .07))

    keep = len(shapes)
    parts = [(SX + 15.2, 0, -10.75, 2.0, .16, .95, PAVING)]                    # stained mattress
    for cx_, cz_ in ((15.6, -15.45), (16.6, -15.45)):                           # crates
        parts.append((SX + cx_, 0, cz_, .9, .9, .9, WOOD))
    parts.append((SX + 16.0, .9, -15.45, .8, .8, .8, WOOD))
    data += build(parts)
    del shapes[keep:]
    for bx_, bz_, tall in ((12.6, -10.55, 1.2), (13.45, -10.5, 1.2), (11.4, -15.45, 1.2)):                     # rusty drums
        data += limb([(SX + bx_, 0, bz_), (SX + bx_, tall, bz_)], [.4, .4], RUST, 10)
        for y in (.08, .6, tall - .06):
            data += limb([(SX + bx_, y - .04, bz_), (SX + bx_, y + .04, bz_)], [.44, .44], ASPHALT, 10)
    solids.extend([(SX + 18.0, SX + 20, -16, -11.9), (SX + 17.8, SX + 20, -11.2, -10), (SX + 16.9, SX + 18.5, -13.2, -11.8),
                   (SX + 14.9, SX + 17.3, -16, -14.8),
                   (SX + 11.9, SX + 14.2, -11.2, -10), (SX + 10.7, SX + 12.1, -16, -14.8)])
    return ctx.vertex_array(prog, [(ctx.buffer(data), "3f 3f 1f", "pos", "nrm", "mat")])

trash_vao = trash_bags()

drips = [tones(.35, [(0, f, .16), (.02, f * 1.5, .07)], 22) for f in (900, 1150, 1400)]
drip_wait = 1.0

# ---------------- the shoe in the water ----------------
def shoe_shape():
    """One worn leather shoe, toe towards -z, sole at y = 0."""
    d = profile([(-.31, .02), (-.27, 0), (.25, 0), (.28, .02), (.27, .065), (-.29, .065)], .23, BONE)          # sole
    d += profile([(-.30, .065), (-.27, .13), (-.18, .165), (-.04, .18), (-.04, .065)], .20, WOOD)              # toe
    d += profile([(-.05, .065), (-.05, .20), (.02, .27), (.23, .28), (.265, .065)], .205, WOOD)                # ankle
    d += profile(rect(.045, .20, .274, .284), .14, ASPHALT)                                                    # the opening
    d += profile([(.0, .24), (.03, .34), (.075, .345), (.06, .26)], .11, WOOD)                                 # loose tongue
    for k in range(3):                                                                                         # laces
        z_ = -.15 + k * .055
        d += profile(rect(z_, z_ + .022, .162 + k*.008, .19 + k*.008), .15, RIBBON)
    d += limb([(.07, .2, -.04), (.17, .09, -.1), (.21, .02, -.2)], [.012, .012, .012], RIBBON, 4)              # one trailing lace
    return array("f", d)

shoe_base = shoe_shape()
shoe_buffer = ctx.buffer(reserve=len(shoe_base) * 4)
shoe_vao = ctx.vertex_array(prog, [(shoe_buffer, "3f 3f 1f", "pos", "nrm", "mat")])

def draw_shoe(t):
    """It bobs, rolls a little and turns slowly in the current."""
    turn = 1.9 + .5 * math.sin(t * .21)
    roll = .14 * math.sin(t * 1.1)
    c, s_, cr, sr = math.cos(turn), math.sin(turn), math.cos(roll), math.sin(roll)
    at = (SX - 1.15, -.44 + .025 * math.sin(t * 1.7), -2.4 + .18 * math.sin(t * .33))
    data = array("f", shoe_base)
    for i in range(0, len(data), 7):
        for first, origin in ((i, at), (i + 3, (0, 0, 0))):          # position, then normal
            px_, py_, pz_ = data[first:first + 3]
            px_, py_ = px_*cr - py_*sr, px_*sr + py_*cr
            data[first:first + 3] = array("f", (origin[0] + (px_*c - pz_*s_)*1.15, origin[1] + py_*1.15, origin[2] + (px_*s_ + pz_*c)*1.15))
    shoe_buffer.write(data.tobytes())
    shoe_vao.render()

# ---------------- jumping and wading ----------------
jump, jump_speed, sunk = 0.0, 0.0, 0.0

def bloop():
    """A round "bloop" that slides down in pitch."""
    out, phase = array("h"), 0.0
    for i in range(int(44100 * .4)):
        a = i / 44100
        phase += math.tau * (110 + 520 * math.exp(-a * 11)) / 44100      # pitch falls from 630 Hz to 110 Hz
        v = (math.sin(phase) + .2 * math.sin(2 * phase)) * min(1, a * 150) * math.exp(-a * 7) * min(1, (.4 - a) / .05)
        n = int(v * 13000); out.extend((n, n))
    return pygame.mixer.Sound(buffer=out.tobytes())

splash_sound = bloop()

def in_water(x, z):
    return x < -200 and -2 <= x - SX < 2 and -34 <= z < 4 and not -16 <= z < -12

x, z, yaw, pitch, bob, t = 0.0, 18.0, 0.0, 0.35, 0.0, 0.0
locked, muted, clock = True, False, pygame.time.Clock()
lock(True)
while True:
    dt = min(clock.tick(120) / 1000, .05); t += dt
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_q):
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            locked = False; lock(False)
        if e.type == pygame.MOUSEBUTTONDOWN and not locked:
            locked = True; lock(True)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and sleep is None and holding == "lighter" and cut is None and rit is None:
            light_candle(x, z)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and sleep is None and holding == "pistol" and scare <= 0 and raise_ < .3 and cut is None and rit is None and reload_left <= 0 and kick < .35:
            if ammo:
                ammo -= 1; kick, flash = 1.0, .06
                shot_sound.play()
                shoot((x, 1.75 + height, z), yaw, pitch)
            else:
                reload_left = 1.1; reload_sounds()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE and jump == 0 and sleep is None and cut is None and rit is None and scare <= 0:
            jump_speed = 4.6
        if e.type == pygame.KEYDOWN and e.key == pygame.K_e:
            use_bed(x, z)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_e and cut is None and rit is None:
            use_door(x, z)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_e and cut is None and rit is None:
            light_candle(x, z)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_2) and sleep is None:
            switch_to("pistol" if e.key == pygame.K_1 else "lighter")
        if e.type == pygame.MOUSEWHEEL and e.y and sleep is None:
            owned = ["pistol", "lighter"]
            switch_to(owned[(owned.index(holding) + (1 if e.y < 0 else -1)) % len(owned)])
        if e.type == pygame.KEYDOWN and e.key == pygame.K_r and sleep is None and holding == "pistol" and ammo < MAG and reload_left <= 0 and cut is None and rit is None:
            reload_left = 1.1; reload_sounds()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_m:
            muted = not muted
            pygame.mixer.pause() if muted else pygame.mixer.unpause()
    kick, flash = max(0.0, kick - dt * 5), flash - dt
    raise_ = max(0.0, raise_ - dt * 4)
    if reload_left > 0:
        reload_left -= dt
        if reload_left <= 0: ammo = MAG; click_sound.play()
    mx, my = pygame.mouse.get_rel()
    if locked and sleep is None and cut is None and rit is None and scare <= 0:
        yaw += mx * .0022
        pitch = max(-1.4, min(1.4, pitch - my * .0022))
    k = pygame.key.get_pressed()
    fwd, side = k[pygame.K_w] - k[pygame.K_s], k[pygame.K_d] - k[pygame.K_a]
    if sleep is not None or cut is not None or rit is not None or scare > 0: fwd = side = 0
    speed = (6 if k[pygame.K_LSHIFT] else 3.6) * dt / (math.hypot(fwd, side) or 1)
    dx = (math.sin(yaw)*fwd + math.cos(yaw)*side) * speed
    dz = (-math.cos(yaw)*fwd + math.sin(yaw)*side) * speed
    before = (x, z)
    if not blocked(x + dx, z): x += dx      # separate axes, so you slide along walls
    if not blocked(x, z + dz): z += dz
    if 2.8 < x < 4.45 and z >= 31.5 and before[1] < 31.5 and on_stairs(*before): upstairs = True
    if on_stairs(*before) and z <= 27: upstairs = False
    height = min(3.2, .18 + (z - 27) / 4.5 * 3.02 + .12) if on_stairs(x, z) else 3.2 if upstairs else 0.0
    if (x, z) != before:                     # no footsteps when stuck against a wall
        bob += dt * (11 if k[pygame.K_LSHIFT] else 8)
        if int(bob / math.pi) != stride:
            stride = int(bob / math.pi)
            random.choice(steps).play()
    if cut is None and rit is None and boss is None and not boss_done:      # the feeling of being watched
        if (x, z) != before:
            walked += dt
        else:
            if walked > 2.5 and not watch_left and random.random() < .2:   # a step or two after you stop
                watch_left, watch_at = lurk(x, z, yaw, random.randint(1, 2), 7)
                watch_timer = .45
            walked = 0.0
        if not watch_left:
            watch_wait -= dt
            if watch_wait <= 0:
                watch_left, watch_at = lurk(x, z, yaw, random.randint(3, 7), random.uniform(9, 18))
                watch_timer, watch_wait = 0.0, random.uniform(14, 35)
        else:
            watch_timer -= dt
            if watch_timer <= 0:
                dx_, dz_ = watch_at[0] - x, watch_at[1] - z
                distance = math.hypot(dx_, dz_)
                right = (dx_ * math.cos(yaw) + dz_ * math.sin(yaw)) / (distance or 1)
                loud = STALK_VOLUME * min(1.0, 7 / (distance or 1))
                channel = random.choice(far_steps).play()
                if channel:
                    channel.set_volume(loud * (1 - .8 * max(0, right)), loud * (1 - .8 * max(0, -right)))
                watch_at = (watch_at[0] - dx_ * .06, watch_at[1] - dz_ * .06)   # creeping closer
                watch_left -= 1
                watch_timer = random.uniform(.5, .65)
    if jump_speed or jump > 0:               # hop
        jump_speed -= 14 * dt
        jump += jump_speed * dt
        if jump <= 0:
            jump, jump_speed = 0.0, 0.0
            (splash_sound if in_water(x, z) else random.choice(steps)).play()
    target = .75 if in_water(x, z) else 0.0  # step down into the channel, and back out
    if target and sunk < .05 and jump == 0: splash_sound.play()
    sunk += (target - sunk) * min(1.0, dt * 9)
    eye = (x, 1.75 + height + jump - sunk + math.sin(bob) * .035, z)
    low.use()
    ctx.enable(moderngl.DEPTH_TEST)
    ctx.clear(0, 0, 0)
    for spot in list(fuses):
        if math.dist((x, z), spot) < 1.4:
            del fuses[spot]; found += 1
            chime.play()
    if found == len(SPOTS) and cut is None and boss is None and rit is None and not (len(lit) == 5 and not boss_done):
        cut = 0.0
    fade, view_yaw, view_pitch = 0.0, yaw, pitch
    shut = 0.0
    if sleep is not None:
        sleep = min(SLEEP_END, sleep + dt * sleep_dir)
        if sleep <= 0:
            sleep = None
        else:
            eye, view_yaw, view_pitch, shut = bed_view(sleep, eye, yaw, pitch)
    if len(lit) == 5 and boss is None and not boss_done and cut is None:      # the last candle
        boss = {"pos": (0, 1.3, 14), "radius": .8, "hp": 8}
        boss_hp, blink = boss["hp"], 2.5
        enemies.append(boss); teleport(x, z, yaw, True)
        music.stop(); watch_left = 0
        pygame.mixer.stop(); rain_sound.play(loops=-1); rumble.play()
        kids_channel = kids_sound.play(loops=-1)
        home, arrive = (x, z, yaw), 0.0
        x, z, yaw, pitch = PX, 14.0, 0.0, 0.0
        teleport(x, z, yaw, True)
    if boss is not None:
        if boss not in enemies:                                              # killed
            boss, boss_done, rit, scare = None, True, 0.0, 0.0
            kids_sound.stop()
            scream.play()
        else:
            scare_wait -= dt
            if scare > 0:
                scare -= dt; blink = 9.0                                   # it holds still, right in your face
                jolt = .035 * max(0.0, scare)
                view_yaw = yaw + random.uniform(-jolt, jolt)
                view_pitch = .06 + random.uniform(-jolt, jolt)
                lunge = 1.05 + max(0.0, scare - .85) * 4
                boss["pos"] = (x + math.sin(yaw) * lunge, boss["pos"][1], z - math.cos(yaw) * lunge)
                if scare <= 0:
                    blink, scare_wait = 0.0, random.uniform(9, 16)          # then it vanishes
            elif scare_wait <= 0 and open_line(x, z, x + math.sin(yaw) * 1.6, z - math.cos(yaw) * 1.6):
                gap_now = math.dist((x, z), (boss["pos"][0], boss["pos"][2]))
                if gap_now < 3 or scare_wait < -4:
                    scare = 1.1; screech.play()
            blink -= dt
            if kids_channel:                        # the sound comes from the creature
                dx_, dz_ = boss["pos"][0] - x, boss["pos"][2] - z
                gap_ = math.hypot(dx_, dz_) or 1
                orbit = t * math.tau / 5.5                       # one lap of your head every 5.5 seconds
                side_ = math.sin(orbit)
                loud = KIDS_VOLUME * max(.3, min(1.0, 5 / gap_)) * (.78 + .22 * math.cos(orbit))   # fainter behind
                kids_channel.set_volume(loud * math.cos((side_ + 1) * math.pi / 4), loud * math.sin((side_ + 1) * math.pi / 4))
            bx, by, bz = boss["pos"]
            gap = math.hypot(x - bx, z - bz)
            if gap > 2.2 and scare <= 0:                                                    # it creeps towards you
                nx_, nz_ = bx + (x - bx) / gap * 1.3 * dt, bz + (z - bz) / gap * 1.3 * dt
                if open_line(bx, bz, nx_, nz_): boss["pos"] = (nx_, by, nz_)
            beat_wait -= dt
            if beat_wait <= 0:
                heartbeat.play(); beat_wait = max(.42, min(1.3, gap / 8))
            if blink <= 0 or boss["hp"] < boss_hp:
                boss_hp, blink = boss["hp"], random.uniform(1.4, 2.6)
                teleport(x, z, yaw)
    if cut is not None:                      # ending: camera rises toward the clock
        cut += dt
        smooth = lambda v: max(0.0, min(1.0, v))**2 * (3 - 2 * max(0.0, min(1.0, v)))
        power = smooth((cut - 11.5) / 7)
        rain_sound.set_volume(RAIN_VOLUME * (1 - power) * (1 - day))
        if cut < 1.2:                        # dim out from where you stand
            fade = smooth(cut / 1.2)
        else:                                # slow push in on the clock face
            m = smooth((cut - 1.2) / 10)
            eye = (4 * (1 - m), 4 + 9 * m, 21 - 11 * m)
            dx, dy, dz = -eye[0], 13 + 2 * m - eye[1], 3 - eye[2]
            view_yaw, view_pitch = math.atan2(dx, -dz), math.atan2(dy, math.hypot(dx, dz))
            fade = max(1 - smooth((cut - 1.2) / 1.8), smooth((cut - 19) / 3))
        if cut > 11.5 and not rung:          # hands meet at twelve
            rung = True; bells.play()
        clunk = int((cut - 3) * 2) if cut < 4.5 else 3 + int((cut - 4.5) * 3) if cut < 11.5 else 12 + int(cut)
        if 3 < cut < 20 and clunk != ticks:
            ticks = clunk; tick.play()
        write_hud(["THE END", "Press Q to quit"] if cut > 22 else
                  ["The clock is ticking again."] if 12 < cut < 17 else [])
    elif rit is not None:                    # the candles burn out
        rit += dt
        if rit >= 1 and x > 200:             # screen is black: bring the player home
            x, z, yaw = home
        smooth = lambda v: max(0.0, min(1.0, v))**2 * (3 - 2 * max(0.0, min(1.0, v)))
        for k in range(5):
            melt[k] = smooth((rit - 2.0 - k * .9) / 2.2)
            if melt[k] >= 1 and k in lit:
                lit.discard(k); whoosh.play()
        if rit < 1:
            fade = smooth(rit)
        else:
            m = smooth((rit - 1) / 8)
            eye = (0, 4.8 - 1.4 * m, 23.6 - 1.2 * m)
            view_yaw, view_pitch = 0.0, math.atan2(.2 - eye[1], eye[2] - 18)
            fade = max(1 - smooth(rit - 1), smooth((rit - 9.5) / 1))
        write_hud([])
        if rit > 10.5:
            rit = None
            music.play(loops=-1)
    else:
        near = LADDER if x < -200 else (boss["pos"][0], boss["pos"][2]) if boss else min(fuses, key=lambda p: math.dist((x, z), p)) if fuses else RITUAL
        turn = (math.atan2(near[0] - x, z - near[1]) - yaw + math.pi) % math.tau - math.pi
        write_status(found, math.dist((x, z), near), turn, ammo, reload_left > 0,
                     "PRESS 1" if boss and holding != "pistol" else
                     "PRESS E" if near_bed(x, z) or (x < -200 and math.dist((x, z), LADDER) < 2) else
                     ("E  LIGHT" if holding == "lighter" else "PRESS 2") if candle_near(x, z) is not None else
                     ("E  CLOSE" if door_open else "E  OPEN") if near_door(x, z) and not upstairs else "")
    ctx.disable(moderngl.DEPTH_TEST)
    sky_prog["yaw"].value, sky_prog["pitch"].value = view_yaw, view_pitch
    gloom += ((1.0 if boss is not None else 0.0) - gloom) * min(1.0, dt * 2)
    sky_prog["gloom"].value = prog["gloom"].value = gloom
    if boss_done and rit is None:            # dawn, once the candles are out
        day = min(1.0, day + dt / 16)
    sky_prog["day"].value = prog["day"].value = day * day * (3 - 2 * day)
    sky_prog["time"].value, sky_prog["power"].value = t, power
    sky.render(moderngl.TRIANGLE_STRIP)
    ctx.enable(moderngl.DEPTH_TEST)
    prog["power"].value = power
    rain_prog["power"].value = max(power, day)          # the rain stops as day breaks
    prog["mvp"].write(matrix(eye, view_yaw, view_pitch))
    prog["eye"].value = eye
    prog["time"].value = t
    vao.render()
    for item in fuses.values():
        item.render()
    c_ = cut or 0.0
    ease = max(0.0, min(1.0, (c_ - 4.5) / 7)); ease = ease * ease * (3 - 2 * ease)
    shudder = .07 * math.sin(c_ * 38) * math.sin((c_ - 3) / 1.5 * math.pi) if 3 < c_ < 4.5 else 0
    if c_ > 11.5:                                # a little recoil as it lands on twelve
        shudder = .06 * math.sin((c_ - 11.5) * 22) * math.exp(-(c_ - 11.5) * 5)
    beat = max(0.0, c_ - 11.5)                   # second hand: tick, settle, wait
    step = int(beat) + min(1.0, (beat % 1) * 7)
    set_hands(-math.tau / 12 * (1 - ease) + shudder / 3, math.tau * ease + shudder, step * math.tau / 60)
    hand_vao.render()
    goal = 1.75 if door_open else 0.0
    if door_angle != goal:
        door_angle += max(-dt * 2.6, min(dt * 2.6, goal - door_angle)); pose_door(door_angle)
    door_vao.render()
    if x < -200:
        sewer_vao.render()
        trash_vao.render()
        draw_shoe(t)
        drip_wait -= dt
        if drip_wait <= 0:
            channel_ = random.choice(drips).play()
            if channel_: channel_.set_volume(random.uniform(.1, .7), random.uniform(.1, .7))
            drip_wait = random.uniform(.4, 2.2)
    if not bottles and not ritual_on:
        ritual_on = True; rumble.play()
    prog["ritual"].value = float(ritual_on)
    prog["candles"].value = len(lit) * (.16 + .008 * math.sin(t * 11))
    if ritual_on:
        draw_ritual(t)
    if x > 200:
        playground_vao.render(); park_vao.render(); draw_swings(t)
    arrive += dt
    fade = max(fade, 1 - arrive / 1.8)
    if boss is not None:
        draw_shadow(x, z, t)
        draw_smoke(t)
    for item in bottles.values():
        item.render()
    draw_shards(dt)
    if cut is None:
        inside = 2.5 < x < 11.5 and 24.5 < z < 33.5
        rain_sound.set_volume(RAIN_VOLUME * (.35 if inside else 1) * (1 - day) * (x > -200))
    if marks:
        holes = ctx.buffer(build(marks))
        vao_marks = ctx.vertex_array(prog, [(holes, "3f 3f 1f", "pos", "nrm", "mat")])
        vao_marks.render(); vao_marks.release(); holes.release()
    if sleep is None and cut is None and rit is None and scare <= 0:   # whatever is in your hand
        dip = math.sin(min(1.0, reload_left / 1.1) * math.pi)
        gun_prog["offset"].value = (.11 + math.cos(bob / 2) * .008,
                                    -.23 - dip * .3 - raise_ * .35 + abs(math.sin(bob / 2)) * .008, -.78 + kick * .07)
        gun_prog["tilt"].value = kick * .35 - dip * .6
        gun_prog["turn"].value = .04
        if holding == "pistol":
            pistol.render()
            if flash > 0: muzzle.render()
        else:
            lighter_mesh.render()
            prog["lighter"].value = draw_flame(t) * (1 - raise_) * .38  # lights the world next frame
    if holding != "lighter" or sleep is not None or cut is not None or rit is not None:
        prog["lighter"].value = 0.0
    rain_prog["mvp"].write(matrix(eye, view_yaw, view_pitch))
    rain_prog["eye"].value = eye
    rain_prog["time"].value = t
    ctx.enable(moderngl.BLEND)
    rain.render(moderngl.LINES)
    ctx.disable(moderngl.BLEND)
    screen.use()
    ww, wh = pygame.display.get_window_size()
    vw = min(ww, wh * 4 // 3); vh = vw * 3 // 4     # keep the 4:3 PS1 shape
    screen.viewport = (0, 0, ww, wh)
    screen.clear(0, 0, 0, viewport=(0, 0, ww, wh))
    screen.viewport = ((ww - vw) // 2, (wh - vh) // 2, vw, vh)
    ctx.disable(moderngl.DEPTH_TEST)
    low.color_attachments[0].use()
    up["hudmode"].value = 0
    quad.render(moderngl.TRIANGLE_STRIP)
    ctx.enable(moderngl.BLEND)
    fade_prog["alpha"].value = fade
    black.render(moderngl.TRIANGLE_STRIP)
    if waking > 0:
        waking -= dt
        k_ = max(0.0, min(1.0, waking / 3.0))
        lid_prog["shut"].value = min(1.0, k_ * 1.3 + (.35 * math.sin(k_ * 14) if .2 < k_ < .65 else 0))
        lids.render(moderngl.TRIANGLE_STRIP)
    if sleep is not None:
        lid_prog["shut"].value = shut
        lids.render(moderngl.TRIANGLE_STRIP)
        write_hud(["PRESS E"] if sleep >= SLEEP_END else [])
    hud_tex.use()
    up["hudmode"].value = 0
    quad.render(moderngl.TRIANGLE_STRIP)
    ctx.disable(moderngl.BLEND)
    pygame.display.flip()
