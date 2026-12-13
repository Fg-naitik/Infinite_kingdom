"""Infinite Kingdom V3: complete fly-through upgrade, with standalone scene fallback."""
EMBEDDED_V2 = '"""THE INFINITE KINGDOM V2 | standalone procedural scene builder.\nRun in Blender\'s Scripting workspace, in a new project. No external assets.\nCreates a new scene without deleting objects from your existing scene.\n"""\nimport bpy, math, random, os\nfrom mathutils import Vector\nfrom mathutils.noise import noise_vector, noise\nfrom math import sin, cos, pi, sqrt, exp\n\nSEED = 5271\nrandom.seed(SEED)\n# Preview settings are chosen for a modest laptop. Change to True for a larger render.\nHIGH_QUALITY = False\nVOLUMETRIC_MIST = False  # set False if preview is slow on integrated graphics\nSAVE_PROJECT = False\n\n# ---- Scene and collections -------------------------------------------------\nsource_text = getattr(getattr(bpy.context, "space_data", None), "text", None)\nsource_filepath = getattr(source_text, "filepath", "")\nscene = bpy.data.scenes.new(\'INFINITE KINGDOM\')\nif bpy.context.window:\n    bpy.context.window.scene = scene\n\ndef collection(name):\n    c = bpy.data.collections.new(name); scene.collection.children.link(c); return c\nterrain_c = collection(\'01 | Valley and mountains\')\nrings_c = collection(\'02 | Ancient ring megastructures\')\ncity_c = collection(\'03 | Lost civilization\')\nwater_c = collection(\'04 | Rivers and waterfalls\')\nfore_c = collection(\'05 | Explorer and foreground\')\natmo_c = collection(\'06 | Mist and atmosphere\')\nlight_c = collection(\'07 | Camera and lighting\')\n\ndef mesh(name, verts, faces, col, mats=(), inds=None, smooth=False):\n    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); m.update()\n    o = bpy.data.objects.new(name, m); col.objects.link(o)\n    for mat in mats: m.materials.append(mat)\n    for i,p in enumerate(m.polygons):\n        p.use_smooth = smooth\n        if inds is not None: p.material_index = inds[i]\n    return o\n\ndef move(o, col):\n    for c in list(o.users_collection): c.objects.unlink(o)\n    col.objects.link(o); return o\n\ndef simple(name, rgb, rough=.6, metallic=0):\n    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb,1); m.use_nodes=True\n    p=m.node_tree.nodes.get(\'Principled BSDF\'); p.inputs[\'Base Color\'].default_value=(*rgb,1)\n    p.inputs[\'Roughness\'].default_value=rough; p.inputs[\'Metallic\'].default_value=metallic\n    return m\n\ndef proc(name, colors, scale, rough=.75, bump=.25, stretch=(1,1,1), detail=4):\n    m=simple(name,colors[1][1],rough); nt=m.node_tree; n=nt.nodes; l=nt.links\n    p=n.get(\'Principled BSDF\'); tc=n.new(\'ShaderNodeTexCoord\'); mul=n.new(\'ShaderNodeVectorMath\'); mul.operation=\'MULTIPLY\'; mul.inputs[1].default_value=stretch\n    l.new(tc.outputs[\'Object\'],mul.inputs[0]); tex=n.new(\'ShaderNodeTexNoise\'); tex.inputs[\'Scale\'].default_value=scale; tex.inputs[\'Detail\'].default_value=detail; l.new(mul.outputs[0],tex.inputs[\'Vector\'])\n    ramp=n.new(\'ShaderNodeValToRGB\'); cr=ramp.color_ramp\n    cr.elements.remove(cr.elements[1]); cr.elements[0].position=colors[0][0]; cr.elements[0].color=(*colors[0][1],1)\n    for pos,c in colors[1:]: cr.elements.new(pos).color=(*c,1)\n    l.new(tex.outputs[\'Fac\'],ramp.inputs[0]); l.new(ramp.outputs[0],p.inputs[\'Base Color\'])\n    if bump:\n        b=n.new(\'ShaderNodeBump\'); b.inputs[\'Strength\'].default_value=bump; b.inputs[\'Distance\'].default_value=.32; l.new(tex.outputs[\'Fac\'],b.inputs[\'Height\']); l.new(b.outputs[\'Normal\'],p.inputs[\'Normal\'])\n    return m\n\nrock=proc(\'Limestone | stratified weathering\',[(.18,(.075,.09,.10)),(.48,(.27,.30,.29)),(.76,(.62,.60,.50))],.32,stretch=(1.5,1.5,.18))\nstone=proc(\'Ancient architecture | carved limestone\',[(.18,(.12,.15,.15)),(.48,(.36,.37,.32)),(.77,(.66,.65,.54))],.65,bump=.35,stretch=(.8,.8,1.2))\ntrim=proc(\'Pale architectural trim\',[(.2,(.22,.25,.24)),(.5,(.52,.54,.47)),(.8,(.76,.74,.62))],.9,bump=.2)\ndark=proc(\'Weathered recesses\',[(.2,(.035,.05,.05)),(.5,(.12,.15,.14)),(.8,(.27,.28,.23))],1.1)\ngrass=proc(\'Alpine grass and exposed earth\',[(.16,(.045,.075,.025)),(.40,(.15,.25,.052)),(.62,(.28,.40,.085)),(.82,(.48,.49,.19))],.20,bump=.18)\nsnow=proc(\'Snow | blue alpine shadows\',[(.15,(.22,.37,.48)),(.44,(.69,.80,.85)),(.78,(.92,.96,.98))],.36,bump=.2)\nroof=proc(\'Terracotta roofs\',[(.15,(.14,.045,.017)),(.50,(.39,.15,.054)),(.85,(.68,.33,.14))],2.8,bump=.15)\nplaster=proc(\'Town walls | warm stone\',[(.2,(.25,.19,.13)),(.5,(.57,.45,.28)),(.8,(.77,.69,.48))],1.7)\nroad=simple(\'Dusty limestone paths\',(.39,.33,.20),.92)\nwindow=simple(\'Dark windows\',(.026,.036,.042),.7)\nleaf=simple(\'Dark alpine trees\',(.036,.095,.039),.92)\nleaf2=simple(\'Sunlit alpine trees\',(.10,.20,.065),.9)\ntrunk=simple(\'Tree trunks\',(.14,.09,.05),.9)\nwater=proc(\'Deep turquoise lake\',[(.15,(.009,.045,.052)),(.48,(.018,.12,.14)),(.8,(.065,.25,.25))],.8,rough=.23,bump=.19,stretch=(.8,1.7,1),detail=3)\np=water.node_tree.nodes.get(\'Principled BSDF\'); p.inputs[\'Metallic\'].default_value=.22\nfall=proc(\'Waterfall | flowing silver ribbons\',[(.15,(.035,.14,.22)),(.36,(.16,.39,.52)),(.57,(.58,.77,.85)),(.80,(.94,.98,1))],1.4,rough=.37,bump=.34,stretch=(2.3,2.3,.045),detail=4)\nfoam=proc(\'Whitewater foam\',[(.15,(.28,.50,.58)),(.45,(.66,.82,.86)),(.8,(.96,.99,1))],1.3,rough=.7,bump=.25)\n\n# ---- Batched primitive mesh helpers ----------------------------------------\nclass Batch:\n    def __init__(self): self.v=[]; self.f=[]; self.i=[]\n    def add(self, vs, fs, mat):\n        k=len(self.v); self.v.extend(vs); self.f.extend([tuple(k+j for j in f) for f in fs]); self.i.extend([mat]*len(fs))\n    def box(self,x,y,z,w,d,h,mat=0,angle=0):\n        ca,sa=cos(angle),sin(angle)\n        vs=[(x+a*ca-b*sa,y+a*sa+b*ca,z+c) for a,b,c in [(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h)]]\n        self.add(vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)\n    def roof(self,x,y,z,w,d,h,mat=0):\n        self.add([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),(x,y-d/2,z+h),(x,y+d/2,z+h)],[(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4),(0,3,2,1)],mat)\n    def cone(self,x,y,z,r,h,mat=0,n=7):\n        vs=[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z) for j in range(n)]+[(x,y,z+h)]\n        self.add(vs,[tuple(reversed(range(n)))]+[(j,(j+1)%n,n) for j in range(n)],mat)\n    def finish(self,name,col,mats,smooth=False): return mesh(name,self.v,self.f,col,mats,self.i,smooth)\n\n# ---- Terrain, river valley, and snow mountain ranges ------------------------\ndef river_center(y): return 3.0*sin((y+12)*.026) + 1.8*sin(y*.065)\ndef river_width(y): return 3.5+24*exp(-((y-26)/29)**2)+10*exp(-((y-137)/29)**2)+7*exp(-((y-240)/44)**2)\ndef edge(x): return -24+2.4*sin(x*.13)+1.0*sin(x*.45)\ndef ground(x,y):\n    d=abs(x-river_center(y)); w=river_width(y)\n    bank=1-exp(-max(0,d-w+1)**2/22)\n    rolling=2.5*noise(Vector((x*.055,y*.055,.2)))+1.1*noise(Vector((x*.17,y*.17,2.1)))\n    side=max(0,(abs(x)-48)/42); mountains=(side**1.45)*(20+16*sin(y*.032+x*.033)**2+22*max(0,noise(Vector((x*.035,y*.035,4.5)))))\n    return 6.8+bank*(7.2+rolling+mountains)\n\nNX,NY=(192,240) if HIGH_QUALITY else (148,186)\nV=[];F=[];I=[]\nfor j in range(NY+1):\n    t=j/NY\n    for i in range(NX+1):\n        x=-145+290*i/NX; y=edge(x)+(390-edge(x))*t; z=ground(x,y); V.append((x,y,z))\nfor j in range(NY):\n    for i in range(NX):\n        k=j*(NX+1)+i; F.append((k,k+1,k+NX+2,k+NX+1)); x,y,z=V[k]\n        slope=abs(V[k+1][2]-z)+abs(V[k+NX+1][2]-z)\n        I.append(2 if z>40+5*noise(Vector((x*.09,y*.09,2))) else 1 if slope>7 or z>28 else 0)\nmesh(\'Continuous alpine valley\',V,F,terrain_c,[grass,rock,snow],I,True)\n\n# Eroded cliff face below the valley\'s southern lip.\nV=[]; F=[]; I=[]; levels=23\nfor j in range(levels+1):\n    t=j/levels\n    for i in range(NX+1):\n        x=-145+290*i/NX; y=edge(x); top=ground(x,y); z=top-(top+66)*t\n        y += (5*sin(x*.45)+2*sin(x*.87+z*.07)+3*noise(Vector((x*.2,z*.10,1.7))))*sin(pi*t) + 7*t\n        V.append((x,y,z))\nfor j in range(levels):\n    for i in range(NX):\n        k=j*(NX+1)+i; F.append((k,k+NX+1,k+NX+2,k+1)); I.append(0 if j>1 or i%5 else 1)\nmesh(\'Waterfall escarpment | eroded vertical strata\',V,F,terrain_c,[rock,grass],I,True)\n\n# Mountain buttresses and jagged alpine peaks on both sides, blending into the valley.\ndef mountain(name,cx,cy,r,h):\n    n=56; layers=28; vs=[]; fs=[]; ids=[]\n    base=ground(cx,cy)-5\n    for j in range(layers+1):\n        t=j/layers\n        for i in range(n):\n            a=2*pi*i/n; ridge=1+.16*sin(5*a)+.12*sin(9*a+.7)+.07*sin(17*a)\n            rr=r*(1-t)**1.2*ridge; x=cx+rr*cos(a)+t*t*r*.12; y=cy+rr*sin(a)\n            z=base+h*t+(1-t)*6*noise(Vector((x*.12,y*.12,t*4)))\n            vs.append((x,y,z))\n    for j in range(layers):\n        for i in range(n):\n            k=j*n+i; q=j*n+(i+1)%n; fs.append((k,q,q+n,k+n)); x,y,z=vs[k]; ids.append(1 if j/layers>.38+.15*noise(Vector((x*.06,y*.06,1))) else 0)\n    mesh(name,vs,fs,terrain_c,[rock,snow],ids,True)\nfor side in [-1,1]:\n    for k in range(5):\n        mountain(\'Alpine spire %s %02d\'%(side,k), side*(88+random.uniform(0,27)),35+k*61+random.uniform(-15,15),random.uniform(28,46),random.uniform(50,104))\n\n# ---- Monumental rings: stepped cross-section, radial ribs, masonry ---------\ndef band(name,y,zc,r0,r1,depth,mat,segments=144):\n    vs=[];fs=[]\n    for i in range(segments):\n        a=2*pi*i/segments\n        for r,dy in [(r0,-depth/2),(r1,-depth/2),(r1,depth/2),(r0,depth/2)]: vs.append((r*cos(a),y+dy,zc+r*sin(a)))\n    for i in range(segments):\n        j=(i+1)%segments\n        for k in range(4): fs.append((4*i+(k+1)%4,4*j+(k+1)%4,4*j+k,4*i+k))\n    return mesh(name,vs,fs,rings_c,[mat],smooth=False)\n\ndef ring(index,y,r,depth):\n    zc=r+8; inner=r*.79\n    band(\'Ring %d | monolithic body\'%index,y,zc,inner,r,depth,stone)\n    # Thin concentric carved courses, both faces.\n    for face in [-1,1]:\n        for k,frac in enumerate([.025,.12,.22,.40,.53,.74,.90,.98]):\n            mid=inner+(r-inner)*frac; thick=(.32 if k%3 else .70)*(r/80)\n            band(\'Ring %d | cornice %d %d\'%(index,face,k),y+face*(depth/2+.25),zc,mid-thick,mid+thick,1.0 if k%3==0 else .65,trim if k%2==0 else dark,144)\n    # Deep inner and outer stepped ledges.\n    for j in range(4):\n        band(\'Ring %d | inner vault course %d\'%(index,j),y+(j-1.5)*depth/4,zc,inner-.65,inner+.55,1.1,trim)\n    b=Batch(); n=96 if index==1 else 72\n    for i in range(n):\n        a=2*pi*i/n; da=.012 if i%4 else .025\n        for face in [-1,1]:\n            for j in range(3):\n                rlo=inner+(r-inner)*(.08+j*.30); rhi=rlo+(r-inner)*.23\n                yy=y+face*(depth/2+.40); projection=(.7 if i%4 else 1.7)*face\n                vs=[(rr*cos(aa),yy+dy,zc+rr*sin(aa)) for dy in [0,projection] for rr,aa in [(rlo,a-da),(rhi,a-da),(rhi,a+da),(rlo,a+da)]]\n                b.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],0 if i%4 else 1)\n        # Outer buttresses along the ring edges.\n        if i%4==0:\n            a0=a-.018; a1=a+.018\n            vs=[(rr*cos(aa),y+dy,zc+rr*sin(aa)) for dy in [-depth*.52,depth*.52] for rr,aa in [(r-.5,a0),(r+2.1,a0),(r+2.1,a1),(r-.5,a1)]]\n            b.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],1)\n    b.finish(\'Ring %d | radial ribs and pilasters\'%index,rings_c,[dark,trim])\n    # Side foundations make the arches look rooted in the landscape.\n    base=Batch()\n    for side in [-1,1]:\n        for k in range(4):\n            xx=side*(r*.48+k*r*.11); zz=ground(xx,y)-3\n            base.box(xx,y,zz,r*.15,depth+6-k*.6,8+k*2,0)\n    base.finish(\'Ring %d | ruined foundations\'%index,rings_c,[stone])\nring(1,60,80,16)\nring(2,168,65,14)\nring(3,277,52,12)\n\n# ---- Lake, river, and continuous waterfalls -------------------------------\nV=[];F=[]; across=24; length=220\nfor j in range(length+1):\n    y=-24+(390+24)*j/length; c=river_center(y); w=river_width(y)\n    for i in range(across+1):\n        x=c+w*(2*i/across-1); z=10+.035*sin(x*1.6+y*.75)+.025*sin(y*1.7-x*.5); V.append((x,y,z))\nfor j in range(length):\n    for i in range(across):\n        k=j*(across+1)+i; F.append((k,k+1,k+across+2,k+across+1))\nmesh(\'Winding river and turquoise lakes\',V,F,water_c,[water],smooth=True)\n\n# Main cascading water sheet: broaden and split as water descends.\ndef waterfall(name,cx,cy,top,bottom,width,seed):\n    rng=random.Random(seed); V=[];F=[];I=[]; n=48; levels=75\n    for j in range(levels+1):\n        t=j/levels; z=top+(bottom-top)*t\n        for i in range(n+1):\n            u=2*i/n-1; x=cx+u*width*(1+.38*t)+.30*sin(i*.83+t*12)*sin(pi*t)\n            y=cy-3.0*sin(pi*t*.65)-.40*sin(i*1.9+t*7)-.15*rng.random(); V.append((x,y,z))\n    for j in range(levels):\n        for i in range(n):\n            k=j*(n+1)+i; F.append((k,k+n+1,k+n+2,k+1)); I.append(1 if i%11==0 or (j>58 and i%3==0) else 0)\n    mesh(name,V,F,water_c,[fall,foam],I,True)\n    # Thin overlapping streaks give a layered appearance from the hero camera.\n    b=Batch()\n    for k in range(24):\n        u=rng.uniform(-.95,.95); w=rng.uniform(.055,.21); vs=[];fs=[]\n        for j in range(26):\n            t=j/25; x=cx+u*width*(1+.38*t)+.2*sin(k+t*9); y=cy-3.0*sin(pi*t*.65)-.75; z=top+(bottom-top)*t\n            vs.extend([(x-w,y,z),(x+w,y-.08,z)])\n        for j in range(25): fs.append((2*j,2*j+1,2*j+3,2*j+2))\n        b.add(vs,fs,0)\n    b.finish(name+\' | whitewater filaments\',water_c,[foam],True)\nwaterfall(\'Grand waterfall into the abyss\',river_center(-24),-24.5,10,-65,5.0,10)\n# Side cascades visually extend the central drop; small outlets in cliff rock.\nfor idx,(x,w) in enumerate([(-29,1.2),(22,1.5),(31,.9)]):\n    waterfall(\'Cliff spring %02d\'%idx,x,edge(x)-.2,ground(x,edge(x))-.5,-50,w,20+idx)\n\n# White foam patches on the lake near the lip, drawn as low mesh strips.\nb=Batch()\nfor k in range(65):\n    y=random.uniform(-23,-11); x=river_center(y)+random.uniform(-.85,.85)*river_width(y)\n    b.box(x,y,10.07,random.uniform(.12,.42),random.uniform(.5,1.5),.025,0,random.uniform(-.2,.2))\nb.finish(\'River rapids and surface foam\',water_c,[foam])\n\n# ---- Lost city: batched architecture, terracotta roofs, bridges ------------\ncity=Batch(); paths=Batch()\ndef building(x,y,w,d,h):\n    z=ground(x,y)-.12\n    city.box(x,y,z,w,d,h,0)\n    if random.random()<.74: city.roof(x,y,z+h,w*1.07,d*1.07,random.uniform(.35,.8),1)\n    else: city.box(x,y,z+h,w*1.08,d*1.08,.20,2)\n    if y<65:\n        for f in range(1,max(2,int(h/.85))):\n            for q in [-.24,.24]: city.box(x+w*q,y-d/2-.025,z+.25+f*.72,.20,.065,.33,3)\n    if random.random()<.1:\n        city.box(x,y,z+h+.1,w*.38,d*.38,h*.6,2)\n        city.cone(x,y,z+h+h*.6,w*.27,.75,1)\n\nfor side in [-1,1]:\n    for row in range(19):\n        y=-12+row*4.4\n        for c in range(6):\n            x=river_center(y)+side*(river_width(y)+2.7+c*3.6)+random.uniform(-.5,.5)\n            if random.random()<.22 or abs(x)>54: continue\n            yy=y+random.uniform(-.7,.7); w=random.uniform(1.5,2.8); d=random.uniform(1.8,3.15); h=random.uniform(1.6,4.8)\n            building(x,yy,w,d,h)\n        if row%3==0:\n            x=river_center(y)+side*(river_width(y)+7); paths.box(x,y,ground(x,y)+.02,9,1.0,.05,0)\n# Distant settlements along the river.\nfor j in range(120):\n    y=random.uniform(97,285); s=random.choice([-1,1]); x=river_center(y)+s*(river_width(y)+random.uniform(4,19))\n    building(x,y,random.uniform(1.8,3.0),random.uniform(1.8,3.0),random.uniform(1.6,3.8))\n# Towers near the waterfall lip.\nfor x,y in [(-15,-14),(16,-11),(-31,10),(32,38),(-25,48)]:\n    z=ground(x,y); city.box(x,y,z,4.0,3.7,10.5,2); city.box(x,y,z+10.5,4.5,4.2,.6,0); city.box(x,y,z+11.1,2.3,2.3,2,2); city.cone(x,y,z+13.1,1.8,2.5,1)\n    for f in range(2,11,2): city.box(x,y-1.88,z+f,.35,.10,.9,3)\ncity.finish(\'Ancient city | houses, rooftops and towers\',city_c,[plaster,roof,trim,window])\npaths.finish(\'Town streets\',city_c,[road])\n\n# Arched bridges with open spans above the river.\nfor idx,y in enumerate([-19,11,68,124,210]):\n    c=river_center(y); w=river_width(y)+2.0; deckz=15.5; b=Batch(); n=56; vs=[]; fs=[]\n    for i in range(n+1):\n        x=-w+2*w*i/n; t=x/w; low=10.6+3.1*sqrt(max(0,1-t*t));\n        vs.extend([(c+x,y-1.0,low),(c+x,y-1.0,deckz),(c+x,y+1.0,deckz),(c+x,y+1.0,low)])\n    for i in range(n):\n        for k in range(4): fs.append((4*i+k,4*(i+1)+k,4*(i+1)+(k+1)%4,4*i+(k+1)%4))\n    b.add(vs,fs,0)\n    for s in [-1,1]:\n        b.box(c,y+s*.94,deckz,2*w,.16,.25,1)\n        for k in range(max(3,int(w*1.8))): b.box(c-w+(2*w)*(k+.5)/max(3,int(w*1.8)),y+s*.94,deckz,.19,.19,.66,1)\n    b.finish(\'Stone bridge %02d\'%idx,city_c,[stone,trim])\n\n# ---- Vegetation: lightweight low-poly trees -------------------------------\nb=Batch()\nfor k in range(1350 if HIGH_QUALITY else 760):\n    y=random.uniform(-19,330); x=random.uniform(-76,76); d=abs(x-river_center(y)); w=river_width(y)\n    if d<w+1 or (y<72 and d<w+25) or ground(x,y)>28: continue\n    z=ground(x,y); h=random.uniform(.65,2.8); r=h*.25\n    b.cone(x,y,z,r*.24,h*.6,2,5)\n    b.cone(x,y,z+h*.18,r,h*.67,random.choice([0,1]),7)\n    b.cone(x,y,z+h*.43,r*.69,h*.58,random.choice([0,1]),7)\nb.finish(\'Instanced-look alpine forest | lightweight mesh\',terrain_c,[leaf,leaf2,trunk])\n\n# ---- Foreground overlook and lone explorer --------------------------------\n# An irregular ledge occupies the lower-left of the portrait camera.\ndef ledge_height(x,y): return 16.0+2.7*sin(x*.073)+1.3*sin(y*.14)+2.0*noise(Vector((x*.17,y*.17,5)))\nV=[];F=[];I=[]; n=55; m=42\nfor j in range(m+1):\n    t=j/m\n    for i in range(n+1):\n        u=i/n; x=-102+u*(91-20*t); y=-166+t*(92+10*sin(u*pi)); z=ledge_height(x,y); V.append((x,y,z))\nfor j in range(m):\n    for i in range(n):\n        k=j*(n+1)+i; F.append((k,k+1,k+n+2,k+n+1)); I.append(0)\nmesh(\'Explorer foreground | grassy overlook\',V,F,fore_c,[grass],I,True)\n# Front and right cliff faces descend into shadow.\nfor name,top in [(\'front\',V[m*(n+1):(m+1)*(n+1)]),(\'right\',[V[j*(n+1)+n] for j in range(m+1)])]:\n    vs=[];fs=[]; rows=18; nn=len(top)\n    for j in range(rows+1):\n        t=j/rows\n        for x,y,z in top: vs.append((x+(3*sin(y*.23)+1.3*sin(x*.9))*sin(pi*t),y+4*t,z-(z+60)*t))\n    for j in range(rows):\n        for i in range(nn-1):\n            k=j*nn+i; fs.append((k,k+1,k+nn+1,k+nn))\n    mesh(\'Overlook \'+name+\' cliff\',vs,fs,fore_c,[rock],smooth=True)\n\ncoat=simple(\'Explorer | dark navy jacket\',(.035,.06,.085),.82)\npants=simple(\'Explorer | charcoal trousers\',(.026,.03,.032),.85)\nskin=simple(\'Explorer | skin\',(.36,.20,.115),.75)\npack=simple(\'Explorer | ochre backpack\',(.35,.16,.048),.9)\nboot=simple(\'Explorer | boots\',(.025,.024,.018),.9)\ndef sphere(name,loc,scale,mat,col):\n    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc); o=move(bpy.context.object,col); o.name=name; o.scale=scale; o.data.materials.append(mat)\n    for p in o.data.polygons: p.use_smooth=True\n    return o\n\ndef limb(name,a,b,r,mat):\n    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=d.length,location=(a+b)/2); o=move(bpy.context.object,fore_c); o.name=name; o.rotation_euler=d.to_track_quat(\'Z\',\'Y\').to_euler(); o.data.materials.append(mat); return o\nhx,hy=-28,-102; hz=ledge_height(hx,hy)+.08\nsphere(\'Explorer torso\',(hx,hy,hz+1.19),(.25,.15,.36),coat,fore_c)\nsphere(\'Explorer head\',(hx,hy,hz+1.70),(.13,.12,.155),skin,fore_c)\nsphere(\'Explorer backpack\',(hx,hy-.17,hz+1.22),(.21,.14,.27),pack,fore_c)\nfor s in [-1,1]:\n    limb(\'Explorer leg\',(hx+s*.12,hy,hz+.91),(hx+s*.15,hy+.025,hz+.17),.083,pants)\n    sphere(\'Explorer boot\',(hx+s*.15,hy+.10,hz+.075),(.10,.16,.09),boot,fore_c)\n    limb(\'Explorer arm\',(hx+s*.24,hy,hz+1.38),(hx+s*.31,hy+.04,hz+.90),.066,coat)\n    sphere(\'Explorer hand\',(hx+s*.31,hy+.04,hz+.88),(.062,.065,.075),skin,fore_c)\n\n# ---- Camera, lighting and compatible render settings ---------------------\ndef get_object(name, kind, make_data):\n    obj = next((o for o in light_c.objects if o.name.startswith(name) and o.type == kind), None)\n    if obj is None:\n        obj = bpy.data.objects.new(name, make_data())\n        light_c.objects.link(obj)\n    return obj\n\n# Create the camera first, so an optional lighting issue cannot leave it absent.\ncam = get_object(\'Portrait cinema camera\', \'CAMERA\', lambda: bpy.data.cameras.new(\'Portrait cinema camera\'))\ncam.location = (-6, -153, 33)\ncam.rotation_euler = (Vector((0, 85, 54)) - cam.location).to_track_quat(\'-Z\', \'Y\').to_euler()\ncam.data.lens = 36\ncam.data.sensor_fit = \'HORIZONTAL\'\ncam.data.clip_start = .1\ncam.data.clip_end = 2000\nscene.camera = cam\n\nsun = get_object(\'Afternoon sun\', \'LIGHT\', lambda: bpy.data.lights.new(\'Afternoon sun\', \'SUN\'))\nsun.data.type = \'SUN\'\nsun.data.energy = 2.8\nsun.data.angle = math.radians(3)\nsun.rotation_euler = (math.radians(28), math.radians(-32), math.radians(-35))\nfill = get_object(\'Cool valley bounce\', \'LIGHT\', lambda: bpy.data.lights.new(\'Cool valley bounce\', \'AREA\'))\nfill.data.type = \'AREA\'\nfill.data.energy = 45000\nfill.data.shape = \'DISK\'\nfill.data.size = 80\nfill.data.color = (.60, .76, 1)\nfill.location = (-65, -65, 95)\nfill.rotation_euler = (Vector((0, 40, 0)) - fill.location).to_track_quat(\'-Z\', \'Y\').to_euler()\n\n# No version-dependent sky model or NISHITA enum. Stable world shader nodes.\nworld = bpy.data.worlds.new(\'Infinite Kingdom | compatible blue sky\')\nscene.world = world\nworld.use_nodes = True\nnt = world.node_tree\nnt.nodes.clear()\nbg = nt.nodes.new(\'ShaderNodeBackground\')\nbg.inputs[\'Color\'].default_value = (.17, .39, .70, 1)\nbg.inputs[\'Strength\'].default_value = .65\nout = nt.nodes.new(\'ShaderNodeOutputWorld\')\nnt.links.new(bg.outputs[\'Background\'], out.inputs[\'Surface\'])\n\n# Select an available Eevee engine, with safe fallback.\nfor engine in (\'BLENDER_EEVEE_NEXT\', \'BLENDER_EEVEE\', \'CYCLES\'):\n    try:\n        scene.render.engine = engine\n        break\n    except (TypeError, ValueError):\n        continue\nif scene.render.engine == \'CYCLES\':\n    scene.cycles.samples = 16\n    scene.cycles.use_denoising = True\nscene.render.resolution_x = 720\nscene.render.resolution_y = 960\nscene.render.resolution_percentage = 100\nscene.render.image_settings.file_format = \'PNG\'\nscene.render.film_transparent = False\nfor transform in (\'AgX\', \'Filmic\', \'Standard\'):\n    try:\n        scene.view_settings.view_transform = transform\n        break\n    except (TypeError, ValueError):\n        continue\nscene.view_settings.exposure = 0\nscene.view_settings.gamma = 1\ntry:\n    scene.view_settings.look = \'AgX - Medium High Contrast\'\nexcept (TypeError, ValueError):\n    pass\nscene.render.filepath = \'//Infinite_Kingdom_Render.png\'\nfor screen in bpy.data.screens:\n    for area in screen.areas:\n        if area.type == \'VIEW_3D\':\n            space = area.spaces.active\n            space.clip_end = 2000\n            if space.region_3d:\n                space.region_3d.view_perspective = \'CAMERA\'\n\n\n# ---- Optional localized volumetric spray ----------------------------------\nif VOLUMETRIC_MIST:\n    mist=bpy.data.materials.new(\'Waterfall spray | procedural volume\'); mist.use_nodes=True; nt=mist.node_tree; nt.nodes.clear()\n    out=nt.nodes.new(\'ShaderNodeOutputMaterial\'); vol=nt.nodes.new(\'ShaderNodeVolumePrincipled\'); vol.inputs[\'Color\'].default_value=(.80,.90,1,1); vol.inputs[\'Density\'].default_value=.06\n    tex=nt.nodes.new(\'ShaderNodeTexNoise\'); tex.inputs[\'Scale\'].default_value=3.3; ramp=nt.nodes.new(\'ShaderNodeMapRange\'); ramp.inputs[\'From Min\'].default_value=.38; ramp.inputs[\'From Max\'].default_value=.78; ramp.inputs[\'To Max\'].default_value=.10\n    nt.links.new(tex.outputs[\'Fac\'],ramp.inputs[\'Value\']); nt.links.new(ramp.outputs[0],vol.inputs[\'Density\']); nt.links.new(vol.outputs[0],out.inputs[\'Volume\'])\n    for i in range(7):\n        sphere(\'Waterfall spray %02d\'%i,(random.uniform(-11,11),-29+random.uniform(-4,5),-38+random.uniform(-18,8)),(random.uniform(5,12),7,8),mist,atmo_c)\n\n\n# ---- Save an editable project automatically -------------------------------\nif SAVE_PROJECT:\n    source = bpy.path.abspath(source_filepath) if source_filepath else \'\'\n    folder = os.path.dirname(os.path.abspath(source)) if source else \'\'\n    if not folder or not os.path.isdir(folder) or not os.access(folder, os.W_OK):\n        folder = os.path.expanduser(\'~\')\n    path = os.path.join(folder, \'Infinite_Kingdom_V2.blend\')\n    i = 2\n    while os.path.exists(path):\n        path = os.path.join(folder, \'Infinite_Kingdom_V2_%02d.blend\' % i)\n        i += 1\n    try:\n        bpy.ops.wm.save_as_mainfile(filepath=path)\n        print(\'INFINITE KINGDOM V2 saved:\', path)\n    except (RuntimeError, OSError) as exc:\n        print(\'Scene built. Save manually using File > Save As:\', exc)\n\n'
# --- Animation upgrade: works with existing V2, or the embedded standalone builder. ---
import bpy, os, math
from mathutils import Vector

source_text = getattr(getattr(bpy.context, 'space_data', None), 'text', None)
script_path = getattr(source_text, 'filepath', '')

def is_kingdom(s):
    return any(o.name.startswith('Ring 1 | monolithic body') for o in s.objects) and any(o.name.startswith('Continuous alpine valley') for o in s.objects)

scene = bpy.context.scene
if not is_kingdom(scene):
    scene = next((s for s in bpy.data.scenes if is_kingdom(s)), None)
if scene is None:
    # The original V2 builder is bundled; no previous file required.
    exec(compile(EMBEDDED_V2, 'Infinite_Kingdom_V2_embedded.py', 'exec'), globals())
if bpy.context.window:
    bpy.context.window.scene = scene

FPS = 24
SECONDS = 16
END = FPS * SECONDS
scene.frame_start = 1
scene.frame_end = END
scene.frame_step = 1
scene.use_preview_range = False
scene.render.fps = FPS
scene.render.fps_base = 1.0

# Keep the original still camera intact; add a dedicated flight camera.
cam_name = 'Infinite Kingdom | Flight camera'
cam = next((o for o in scene.objects if o.name.startswith(cam_name) and o.type == 'CAMERA'), None)
if cam is None:
    cam = bpy.data.objects.new(cam_name, bpy.data.cameras.new(cam_name))
    scene.collection.objects.link(cam)
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.rotation_mode = 'QUATERNION'
cam.data.sensor_fit = 'HORIZONTAL'
cam.data.sensor_width = 36
cam.data.clip_start = 0.15
cam.data.clip_end = 2000
cam.data.dof.use_dof = False
scene.camera = cam

# All coordinates refer to the actual V2 model: rings at y=60, 168, 277.
# Fly along the central openings, above the water, buildings and bridges.
# seconds, camera position, look target, lens in mm
shots = [
    (0.0, (-18,-145,34), (0,65,48), 32),
    (2.0, (-11,-104,41), (0,72,44), 32),
    (4.0, (0,-47,49), (0,105,47), 30),
    (6.0, (2,15,55), (0,152,55), 29),
    (8.0, (1,81,57), (0,211,54), 28),
    (10.0, (-2,145,54), (0,268,48), 29),
    (12.0, (1,210,50), (0,325,47), 28),
    (14.0, (2,270,48), (0,366,41), 30),
    (16.0, (0,316,59), (0,390,34), 32),
]
# Interpolate position and look target smoothly, with eased end points.
def catmull(a,b,c,d,t):
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)

def sample(t, k):
    j=next((i for i in range(len(shots)-1) if t <= shots[i+1][0]), len(shots)-2)
    u=max(0.0,min(1.0,(t-shots[j][0])/(shots[j+1][0]-shots[j][0])))
    vals=[shots[max(0,min(len(shots)-1,i))][k] for i in (j-1,j,j+1,j+2)]
    if k in (1,2): vals=[Vector(v) for v in vals]
    return catmull(*vals,u)

last_q=None
for f in range(1,END+1):
    t=(f-1)*SECONDS/(END-1)
    pos=sample(t,1); target=sample(t,2)
    q=(target-pos).to_track_quat('-Z','Y')
    if last_q is not None and q.dot(last_q)<0: q.negate()
    last_q=q.copy()
    cam.location=pos
    cam.rotation_quaternion=q
    cam.data.lens=sample(t,3)
    cam.keyframe_insert(data_path='location',frame=f,group='Flight')
    cam.keyframe_insert(data_path='rotation_quaternion',frame=f,group='Flight')
    cam.data.keyframe_insert(data_path='lens',frame=f)

# Animate the procedural water patterns, not a costly fluid simulation.
# Existing object coordinate -> multiply -> noise, so insert a moving offset.
def animate_water(mat, end_offset):
    if not mat or not mat.use_nodes: return
    nt=mat.node_tree; nodes=nt.nodes; links=nt.links
    n=nodes.get('IK animated water offset')
    if n is None:
        mult=next((n for n in nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='MULTIPLY'),None)
        if not mult or not mult.inputs[0].is_linked: return
        old=mult.inputs[0].links[0]; src=old.from_socket; links.remove(old)
        n=nodes.new('ShaderNodeVectorMath'); n.operation='ADD'; n.name='IK animated water offset'; n.label='Animated water flow'; n.location=(mult.location.x-210,mult.location.y-180)
        links.new(src,n.inputs[0]); links.new(n.outputs['Vector'],mult.inputs[0])
    sock=n.inputs[1]
    # Driver produces continuous linear motion, including during viewport playback.
    for i,v in enumerate(end_offset):
        try: sock.driver_remove('default_value',i)
        except (TypeError, RuntimeError): pass
        if abs(v)>1e-9:
            fc=sock.driver_add('default_value',i); fc.driver.type='SCRIPTED'; fc.driver.expression='(frame-1)*%.10f'%(v/(END-1))
        else: sock.default_value[i]=0.0

materials={m for o in scene.objects if o.type=='MESH' for m in o.data.materials if m}
for mat in materials:
    if mat.name.startswith('Waterfall | flowing silver ribbons'):
        animate_water(mat,(0,0,72))
    elif mat.name.startswith('Deep turquoise lake'):
        animate_water(mat,(0,7,0))

# Mark the journey without touching other timeline markers.
for marker in list(scene.timeline_markers):
    if marker.name.startswith('IK | '): scene.timeline_markers.remove(marker)
for second,title in [(0,'Explorer overlook'),(4,'Waterfall and ancient city'),(8,'Through the rings'),(13,'Final valley reveal')]:
    scene.timeline_markers.new('IK | '+title,frame=1+second*FPS)

# Laptop-friendly first render. Full motion, reduced resolution.
r=scene.render
r.resolution_x=480; r.resolution_y=640; r.resolution_percentage=100
r.film_transparent=False; r.use_file_extension=True
if hasattr(r,'use_sequencer'): r.use_sequencer=False
for engine in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','CYCLES'):
    try: r.engine=engine; break
    except (TypeError,ValueError): continue
if r.engine=='CYCLES':
    scene.cycles.samples=12; scene.cycles.use_denoising=True
# File output API differs between Blender 4.x and 5.x.
folder=os.path.dirname(bpy.data.filepath) if bpy.data.filepath else ''
if not folder and script_path: folder=os.path.dirname(os.path.abspath(bpy.path.abspath(script_path)))
if not folder or not os.path.isdir(folder) or not os.access(folder,os.W_OK): folder=os.path.expanduser('~')
out_dir=os.path.join(folder,'Infinite_Kingdom_Video'); os.makedirs(out_dir,exist_ok=True)
settings=r.image_settings
try:
    if hasattr(settings,'media_type'): settings.media_type='VIDEO'
    settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='MEDIUM'
    r.filepath=os.path.join(out_dir,'Infinite_Kingdom_Flythrough_')
    video_ready=True
except (TypeError,ValueError,AttributeError,RuntimeError) as e:
    if hasattr(settings,'media_type'): settings.media_type='IMAGE'
    settings.file_format='PNG'
    r.filepath=os.path.join(out_dir,'frame_')
    video_ready=False
    print('Video encoder unavailable, saving PNG frames instead:',e)
scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active; space.clip_end=2000
            if space.region_3d: space.region_3d.view_perspective='CAMERA'
            if space.shading.type in {'RENDERED','MATERIAL'}: space.shading.type='SOLID'

# Save a new copy rather than overwrite V2.
path=os.path.join(folder,'Infinite_Kingdom_Animated.blend'); i=2
while os.path.exists(path):
    path=os.path.join(folder,'Infinite_Kingdom_Animated_%02d.blend'%i); i+=1
try: bpy.ops.wm.save_as_mainfile(filepath=path)
except (RuntimeError,OSError) as e: print('Use File > Save As to keep the project:',e)
print('Animation ready: 384 frames, 24 fps, 16 seconds. Render > Render Animation.')
print('Output:',r.filepath)
if not video_ready: print('PNG sequence fallback: video encoder was unavailable.')
