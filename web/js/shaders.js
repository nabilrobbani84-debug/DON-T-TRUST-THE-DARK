// All GLSL lives here. World space is metres, Y up. Baked light is stored gamma-encoded in four groups:
// x = normal lamps (RGB), y = failing lamp, z = lockdown red, w = mains power.
export const COMMON = /* glsl */`
precision highp float; precision highp sampler2D; precision highp sampler2DShadow;
#define PI 3.14159265
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float h12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y); }
float beam(float c,float co){ float r=clamp((1.-c)/(1.-co),0.,1.); r=sqrt(r); return (exp(-r*r*7.)*1.25+.34*smoothstep(1.,.62,r)+.1*exp(-pow((r-.52)*13.,2.)))*smoothstep(1.,.86,r); }`;
export const VERT = /* glsl */`
in vec4 aP; in vec4 aN; in vec2 aT;
uniform vec3 uLo, uSz; uniform float uUs, uTs; uniform mat4 uObj;
#ifdef ARCH
in vec2 aL; out vec2 vL;
#endif
#ifdef PROPS
in vec4 aC0, aC1; uniform vec4 uGrp, uK; uniform vec3 uTint[3], uT0; out vec3 vB;
#endif
#ifdef INST
in vec4 iA; in vec2 iB; uniform float uWind;  // position + scale, yaw + phase
#endif
#ifdef SKIN
in vec4 aJ, aW; uniform vec4 uBone[87]; uniform float uVoid; 
#endif
uniform float uTime; out vec3 vW, vN; out vec2 vT;
void main(){
  vec3 p=aP.xyz*uSz+uLo, n=aN.xyz;
#ifdef SKIN
  vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0); for(int i=0;i<4;i++){ int j=int(aJ[i]+.5)*3; r0+=uBone[j]*aW[i]; r1+=uBone[j+1]*aW[i]; r2+=uBone[j+2]*aW[i]; }
  vec4 q=vec4(p,1); p=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); n=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n));
  if(uVoid>0.){ float t=floor(uTime*13.); vec3 k=vec3(sin(p.y*17.+t*4.1),sin(p.x*21.+t*2.7),sin(p.z*19.+p.y*9.+t*3.3)); p+=n*(.03+.05*k.x*k.y)*uVoid+vec3(k.z*.05*step(.86,fract(p.y*1.7+t*.37)),0,0)*uVoid*4.; }
#endif
#ifdef INST
  { float c=cos(iB.x), s=sin(iB.x); p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)*iA.w; n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);
    float g=uWind*(.6+.4*sin(uTime*.31+iA.x*.05)), k=INST*p.y*p.y; p.x+=k*g*(.6+sin(uTime*1.3+iB.y)+.35*sin(uTime*3.1+iB.y*2.+p.y)); p.z+=k*g*.5*cos(uTime*1.1+iB.y*1.7); p+=iA.xyz; }
#endif
  vec4 w=uObj*vec4(p,1); vW=w.xyz; vN=mat3(uObj)*n; vT=aT*uUs*uTs;
#ifdef ARCH
  vL=aL;
#endif
#ifdef PROPS
  vec3 a=pow(aC0.rgb,vec3(2.5))*uK.x*uGrp.x*uT0, b=pow(aC1.rgb,vec3(2.5))*uK.yzw*uGrp.yzw; vB=a+b.x*uTint[0]+b.y*uTint[1]+b.z*uTint[2];
#ifdef INST
  vB*=(.62+.38*normalize(vN).y)*(.8+.4*fract(iB.y*3.7));
#endif
#endif
  gl_Position=projectionMatrix*viewMatrix*w;
#ifdef VM
  gl_Position.z=gl_Position.z*.05-gl_Position.w*.95;
#endif
}`;
export const DEPTH_FRAG = 'precision highp float; out vec4 o; void main(){ o=vec4(1); }';
export const DEPTH_CUT = 'precision highp float; in vec2 vT; uniform sampler2D tA; out vec4 o; void main(){ if(texture(tA,vT).a<.5) discard; o=vec4(1); }';
export const FRAG = COMMON + /* glsl */`
in vec3 vW, vN; in vec2 vT; out vec4 outC;
uniform vec3 uCam; uniform float uTime; uniform vec4 uGrp, uK; uniform vec3 uTint[3], uT0, uFc; uniform float uFog;
uniform vec4 uLp[6]; uniform vec3 uLc[6];            // baked lamps, used for highlights and normal-map relief only
uniform vec4 uSp[4], uSd[4]; uniform vec3 uSc[4];    // torches: position+range, direction+cos, colour
uniform vec4 uPp[2]; uniform vec3 uPc[2];            // flares
uniform sampler2DShadow tSh; uniform mat4 uShM; uniform float uShOn;
uniform sampler2D tA, tN, tR, tGr; uniform vec3 uCol; uniform vec2 uRM; uniform float uNs, uWrap, uLite, uHit;
#ifdef ARCH
in vec2 vL; uniform sampler2D tL0, tL1;
#endif
#ifdef PROPS
in vec3 vB;
#endif
#ifdef DYN
uniform vec3 uAmb[6];
#endif
#ifdef FLOOR
uniform sampler2D tRf; uniform mat4 uRVP; uniform vec4 uWet; uniform vec4 uRip[4]; uniform float uRfOn;
#endif
vec3 bump(vec3 N, vec3 m){ vec3 a=dFdx(vW), b=dFdy(vW); vec2 c=dFdx(vT), d=dFdy(vT); vec3 p=cross(b,N), q=cross(N,a); vec3 T=p*c.x+q*d.x, B=p*c.y+q*d.y; float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); return normalize(mat3(T*k,B*k,N)*m); }
float D(float nh,float a){ float a2=a*a, d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d+1e-6); }
float Vis(float nl,float nv,float a){ float k=a*.5; return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k)+1e-4); }
float shadow(vec3 p, vec3 N){
  vec4 s=uShM*vec4(p+N*.025,1); if(s.w<=0.) return 0.; vec3 q=s.xyz/s.w; if(any(lessThan(q,vec3(0)))||any(greaterThan(q,vec3(1)))) return 0.;
  float r=ign(gl_FragCoord.xy)*6.283, o=0.; const int NT=SHTAPS; float sz=(1.+4.*smoothstep(.96,.999,q.z))/1024.;
  for(int i=0;i<NT;i++){ float t=float(i)*2.4+r, d=sqrt((float(i)+.5)/float(NT))*sz*1.6; o+=texture(tSh,vec3(q.xy+vec2(cos(t),sin(t))*d,q.z-.0007)); } return o/float(NT); }
void main(){
  vec3 Ng=normalize(vN), V=normalize(uCam-vW), N=Ng; float dist=length(uCam-vW);
#ifdef TWOSIDED
  if(dot(Ng,V)<0.){ Ng=-Ng; N=Ng; }
#endif
  vec4 A=vec4(uCol,1.); float ao=1., rough=uRM.x, metal=uRM.y;
#ifdef MAPA
  vec4 ta=texture(tA,vT);
 #ifdef DETILE
  vec2 T2=vec2(vT.y,-vT.x)*.71+vec2(.37,.11); float dm=smoothstep(.38,.62,vn(vW.xz*.31)*.65+vn(vW.xz*1.3+4.)*.35); ta=mix(ta,texture(tA,T2),dm);
 #endif
  A*=ta;
#endif
#ifdef CUT
 #ifdef INST
  { vec2 q=fwidth(vT)*512.; A.a*=1.+.28*max(0.,log2(max(q.x,q.y))); }
 #endif
  if(A.a<CUT) discard;
#endif
#ifdef DECAL
  if(A.a<.02) discard;
#endif
#ifdef MAPR
  vec3 orm=texture(tR,vT).rgb;
 #ifdef DETILE
  orm=mix(orm,texture(tR,T2).rgb,dm);
 #endif
  ao=orm.r; rough=orm.g; metal=orm.b*uRM.y;
#endif
#ifdef MAPN
  if(uLite<.5){ vec3 m=texture(tN,vT).xyz*2.-1.;
 #ifdef DETILE
    { vec3 m2=texture(tN,T2).xyz*2.-1.; m=mix(m,vec3(-m2.y,m2.x,m2.z),dm); }
 #endif
    m.xy*=uNs; N=bump(Ng,m); }
#endif
  float wet=0.;
#ifdef GRUNGE
  { float up=step(.7,abs(Ng.y)); vec2 g=up>.5?vW.xz*.105:vec2(abs(Ng.x)>.5?vW.z:vW.x,vW.y*.9)*.16; vec4 q=texture(tGr,g); vec4 q2=texture(tGr,g*3.7+.31);
    float st=q.r*.6+q2.r*.4; A.rgb*=mix(.62,1.22,st); if(up<.5) A.rgb*=mix(vec3(1),vec3(.52,.44,.34),q.g*.55); rough=clamp(rough+(q2.b-.5)*.22,.05,1.);
  #ifdef FLOOR
    wet=smoothstep(uWet.x,uWet.x+.16,q.a*.75+q2.a*.25); wet=max(wet,uWet.z);
  #endif
  }
#endif
  vec3 sheen=vec3(0);
#ifdef FLOOR
  if(uWet.z>.5&&uLite<.5){ // standing water: moving normals, floor seen through a teal layer
    vec2 p=vW.xz; float t=uTime; vec2 g=vec2(0); for(int i=0;i<5;i++){ float f=2.1+float(i)*2.3, a=float(i)*2.4+.6; vec2 d=vec2(cos(a),sin(a)); g+=d*cos(dot(p,d)*f+t*(1.1+float(i)*.37)+vn(p*1.3+float(i))*4.)*.018; }
    g+=(vec2(vn(p*5.+t*.7),vn(p*5.+9.-t*.6))-.5)*.05;
    for(int i=0;i<4;i++){ vec4 r=uRip[i]; vec2 d=p-r.xy; float l=length(d)+1e-3, a=r.z; float w=exp(-pow((l-a*1.15)*4.2,2.))*r.w*exp(-a*1.3); g+=d/l*cos((l-a*1.15)*26.)*w*.55; }
    vec2 u=vT+g*.22; A.rgb=texture(tA,u).rgb*uCol*vec3(.20,.34,.36); N=normalize(vec3(-g.x,1.,-g.y)); rough=.045; metal=0.; ao=1.; }
  else { A.rgb*=mix(1.,.45,wet); rough=mix(rough,.05,wet); N=normalize(mix(N,Ng,wet*.93));
    if(uWet.y>0.&&uLite<.5&&dist<22.){ vec2 g=vec2(0); for(int i=0;i<3;i++){ vec2 q=vW.xz*(2.3+float(i)*1.1)+float(i)*7.3, c=floor(q), f=fract(q)-.5; float h=h12(c+float(i)*31.), t=fract(uTime*(.8+h*.6)+h*9.); f-=(vec2(h12(c+3.1),h12(c+7.7))-.5)*.5; float d=length(f), e=d-t*.42; g+=f/(d+1e-3)*sin(e*44.)*exp(-e*e*130.)*(1.-t); } N=normalize(N+vec3(g.x,0.,g.y)*uWet.y*(.12+.5*wet)*smoothstep(22.,5.,dist)); } }
#endif
  vec3 irr=vec3(0);
#ifdef ARCH
  { vec3 a=pow(texture(tL0,vL).rgb,vec3(2.5))*uK.x*uGrp.x*uT0, b=pow(texture(tL1,vL).rgb,vec3(2.5))*uK.yzw*uGrp.yzw; irr=a+b.x*uTint[0]+b.y*uTint[1]+b.z*uTint[2]; }
#endif
#ifdef PROPS
  irr=vB;
#endif
#ifdef DYN
  { vec3 n2=N*N; irr=(N.x>0.?uAmb[0]:uAmb[1])*n2.x+(N.y>0.?uAmb[2]:uAmb[3])*n2.y+(N.z>0.?uAmb[4]:uAmb[5])*n2.z; }
#endif
  float nv=max(dot(N,V),1e-3), al=max(rough*rough,.0025); vec3 f0=mix(vec3(.04),A.rgb,metal), dif=A.rgb*(1.-metal), spec=vec3(0), lit=vec3(0);
  if(uLite<.5){ // highlights and relief from the baked lamps, faded where the bake says the lamp is hidden
    float e=1e-4, eb=1e-4; vec3 sp=vec3(0);
    for(int i=0;i<6;i++){ vec3 L=uLp[i].xyz-vW; float d2=dot(L,L)+.04; L*=inversesqrt(d2); float at=1./(d2+uLp[i].w*uLp[i].w), g=max(dot(Ng,L),0.), nl=max(dot(N,L),0.); float w=dot(uLc[i],vec3(.33))*at; e+=w*(g*.8+.2*g*g+.02); eb+=w*(nl+.02);
      if(nl>0.){ vec3 H=normalize(L+V); float a2=clamp(al+uLp[i].w*.22*inversesqrt(d2),0.,1.); float nz=al/a2; sp+=uLc[i]*at*nl*D(max(dot(N,H),0.),a2)*nz*Vis(nl,nv,a2); } }
    float l=dot(irr,vec3(.33)); 
#ifndef DYN
    irr*=mix(1.,clamp(eb/e,.35,1.7),.8);
#endif
    spec+=sp*f0*24.*smoothstep(0.,.5,l/(e*1.3)); }
  lit=irr*ao; vec3 F=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-nv,5.); spec+=irr*ao*F*mix(.9,.35,rough);
  for(int i=0;i<4;i++){ // torches
    if(uSc[i].x<=0.) continue;
#ifdef VM
    if(i==0) continue; // your own beam starts in front of your hand
#endif
    vec3 L=uSp[i].xyz-vW; float d2=dot(L,L), d=sqrt(d2); L/=d; float c=dot(-L,uSd[i].xyz); if(c<uSd[i].w) continue;
    float nl=dot(N,L); float w=(nl+uWrap)/(1.+uWrap); if(w<=0.) continue; float s=beam(c,uSd[i].w)/(6.+1.1*pow(d,1.6))*smoothstep(uSp[i].w,uSp[i].w*.5,d); if(i==0&&uShOn>.5&&uLite<.5) s*=shadow(vW,Ng); if(s<=0.) continue;
    lit+=uSc[i]*s*w; nl=max(nl,0.); vec3 H=normalize(L+V); vec3 Fh=f0+(1.-f0)*pow(1.-max(dot(V,H),0.),5.); spec+=uSc[i]*s*nl*Fh*min(D(max(dot(N,H),0.),max(al,.012))*Vis(nl,nv,al),40.)*.9; }
  for(int i=0;i<2;i++){ if(uPc[i].x<=0.) continue; vec3 L=uPp[i].xyz-vW; float d2=dot(L,L); L*=inversesqrt(d2); float nl=max(dot(N,L),0.); lit+=uPc[i]*nl/(d2+.2)*smoothstep(uPp[i].w,0.,sqrt(d2)); }
  vec3 col=dif*lit+spec;
#ifdef FLOOR
  if(uRfOn>.5&&uLite<.5){ vec4 r=uRVP*vec4(vW,1); vec2 u=r.xy/r.w*.5+.5+N.xz*vec2(.9,.9)*(uWet.z>.5?.55:.10); float ro=mix(rough,.03,wet); vec3 q=textureLod(tRf,clamp(u,.002,.998),ro*6.5).rgb; float fr=.045+.955*pow(1.-max(dot(N,V),0.),5.)*(1.-ro*.75); col+=q*fr*mix(1.,.55,smoothstep(.15,.6,ro))*uWet.w; }
#endif
#ifdef RIM
  col+=vec3(.5,.02,.01)*pow(1.-nv,3.)*uHit+vec3(.012,.016,.02)*pow(1.-nv,4.)*(.4+vn(vW.xy*9.+uTime*3.));
#endif
  { float ft=exp(-dist*uFog); col=col*ft+uFc*(1.-ft); }
#ifdef GLASS
  float ga=clamp(uRM.y+.5*pow(1.-nv,4.),0.,1.); outC=vec4(col*ga+spec*.8,ga); return;
#endif
  outC=vec4(max(col,0.),A.a);
}`;
export const EMIS = COMMON + /* glsl */`
in vec3 vW, vN; in vec2 vT; out vec4 outC; uniform vec3 uCol; uniform float uGi, uTime, uFog, uKind; uniform vec3 uCam, uFc; uniform sampler2D tA; uniform vec4 uGrp;
void main(){ float g=uGi<0.?1.:uGrp[int(uGi+.5)]; vec3 c=uCol; vec2 p=vT;
  if(uKind>.5&&uKind<1.5){ float n=h12(floor(p*vec2(150,110))+floor(uTime*24.)); float b=smoothstep(.02,.0,abs(fract(p.y-uTime*.13)-.5)-.04); float e=smoothstep(.0,.06,p.x)*smoothstep(1.,.94,p.x)*smoothstep(0.,.06,p.y)*smoothstep(1.,.94,p.y); c*=(.25+.75*n+.7*b)*e; }
  if(uKind>1.5&&uKind<2.5){ vec4 t=texture(tA,vec2(p.x*.25,.5+p.y*.25)); c=mix(vec3(.9,.05,.03),vec3(2.6,2.2,2.),smoothstep(.45,.8,t.g))*uCol; }
  if(uKind>2.5&&uKind<3.5){ // flooded side of the hatch: a lit surface line, silt below
    float s=.86+.012*sin(p.x*21.+uTime*1.3)+.008*sin(p.x*47.-uTime*2.1); float d=s-p.y; vec3 deep=mix(vec3(.10,.42,.48),vec3(.015,.07,.09),smoothstep(0.,.9,d)); float fl=vn(vec2(p.x*9.+uTime*.2,p.y*30.-uTime*.5)); deep+=vec3(.25,.7,.75)*smoothstep(.05,.0,abs(d)-.012*fl)*(.4+fl); deep+=vec3(.05,.16,.18)*step(.93,h12(floor(vec2(p.x*60.,p.y*110.+uTime*3.))))*.5; float rock=vn(p*vec2(7.,9.)+3.)*.22+.05; deep*=mix(.25,1.,smoothstep(rock-.05,rock+.03,p.y)); c=(d<0.?vec3(.02,.05,.055):deep)*uCol; }
  if(uKind>3.5&&uKind<4.5){ c=texture(tA,p).rgb*uCol; }
  c*=g; { float ft=exp(-length(uCam-vW)*uFog*.6); c=c*ft+uFc*(1.-ft); } outC=vec4(c,1); }`;
export const FSQ = 'out vec2 vU; void main(){ vU=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(vU*2.-1.,0,1); }';
export const VOL = COMMON + /* glsl */`
in vec2 vU; out vec4 outC; uniform sampler2D tD, tGr; uniform mat4 uIVP; uniform vec3 uCam; uniform float uTime, uDen, uShOn; uniform vec4 uLv[8]; uniform vec3 uLw[8]; uniform vec4 uSp[4], uSd[4]; uniform vec3 uSc[4]; uniform vec4 uPp[2]; uniform vec3 uPc[2]; uniform sampler2DShadow tSh; uniform mat4 uShM;
void main(){ float z=texture(tD,vU).r; vec4 q=uIVP*vec4(vec3(vU,z)*2.-1.,1); vec3 P=q.xyz/q.w, R=P-uCam; float T=min(length(R),34.); R=normalize(R); vec3 c=vec3(0);
  for(int i=0;i<8;i++){ if(uLw[i].x+uLw[i].y+uLw[i].z<=0.) continue; vec3 l=uLv[i].xyz-uCam; float b=dot(l,R), h=sqrt(max(dot(l,l)-b*b,0.)+uLv[i].w); c+=uLw[i]*(atan((T-b)/h)-atan(-b/h))/h*exp(-max(b,0.)*uDen*.8); }
  for(int i=0;i<2;i++){ if(uPc[i].x<=0.) continue; vec3 l=uPp[i].xyz-uCam; float b=dot(l,R), h=sqrt(max(dot(l,l)-b*b,0.)+.02); c+=uPc[i]*.35*(atan((T-b)/h)-atan(-b/h))/h; }
  float j=ign(gl_FragCoord.xy+fract(uTime)*61.);
  for(int i=0;i<4;i++){ if(uSc[i].x<=0.) continue; const int N=STEPS; float t1=min(T,uSp[i].w), dt=t1/float(N); float s=0.;
    for(int k=0;k<N;k++){ float t=(float(k)+j)*dt; vec3 p=uCam+R*t, l=p-uSp[i].xyz; float d2=dot(l,l), d=sqrt(d2)+1e-3; float ca=dot(l/d,uSd[i].xyz); if(ca<uSd[i].w) continue; float v=beam(ca,uSd[i].w)/(d2+.6)*smoothstep(uSp[i].w,uSp[i].w*.4,d); if(i==0&&uShOn>.5){ vec4 m=uShM*vec4(p,1); v*=texture(tSh,vec3(m.xyz/m.w)-vec3(0,0,.0006)); }
      v*=.55+.9*vn(p.xz*1.4+vec2(p.y*1.9+uTime*.13,uTime*.09)); s+=v*exp(-t*uDen*.8)*dt; } c+=uSc[i]*s*(i==0?.11:.7); }
  outC=vec4(c*uDen,1); }`;
export const DOWN = 'precision highp float; in vec2 vU; out vec4 o; uniform sampler2D tA; uniform vec2 uPx; uniform float uFirst; vec3 s(vec2 d){ vec3 c=texture(tA,vU+d*uPx).rgb; if(uFirst>.5){ c=min(c,vec3(60)); c/=1.+max(c.r,max(c.g,c.b))*.04; } return c; } void main(){ vec3 c=s(vec2(0))*4.+s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)); c+=(s(vec2(0,-2))+s(vec2(0,2))+s(vec2(-2,0))+s(vec2(2,0)))*2.; o=vec4(c/16.,1); }';
export const UP = 'precision highp float; in vec2 vU; out vec4 o; uniform sampler2D tA; uniform vec2 uPx; void main(){ vec3 c=texture(tA,vU).rgb*4.; for(int i=0;i<4;i++){ vec2 d=vec2(i&1,i>>1)*2.-1.; c+=texture(tA,vU+d*uPx).rgb*2.; } c+=texture(tA,vU+vec2(uPx.x,0)*2.).rgb+texture(tA,vU-vec2(uPx.x,0)*2.).rgb+texture(tA,vU+vec2(0,uPx.y)*2.).rgb+texture(tA,vU-vec2(0,uPx.y)*2.).rgb; o=vec4(c/16.,1); }';
export const COMP = COMMON + /* glsl */`
in vec2 vU; out vec4 outC; uniform sampler2D tS, tV, tB; uniform float uTime, uExp, uWarp, uHurt, uGrain, uFade, uSat, uDead; uniform vec3 uGrade; uniform vec2 uRes;
vec3 aces(vec3 x){ x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*x; vec3 a=x*(x+.0245786)-.000090537, b=x*(.983729*x+.4329510)+.238081; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.); }
void main(){ vec2 u=vU, c=vU-.5; float r2=dot(c,c);
  if(uWarp>0.){ u+=uWarp*.018*vec2(sin(u.y*9.+uTime*1.7)+sin(u.y*23.-uTime*2.9)*.4,cos(u.x*7.-uTime*1.3)*.7); u+=c*uWarp*.05*sin(uTime*2.2)*r2; float g=step(.985,h12(vec2(floor(u.y*42.),floor(uTime*11.))))*uWarp; u.x+=g*.05*(h12(vec2(floor(uTime*17.),2.))-.5); }
  float ca=.0011+uWarp*.007+uHurt*.006; vec2 o=c*r2*4.*ca; vec3 s=vec3(texture(tS,u+o).r,texture(tS,u).g,texture(tS,u-o).b);
  if(uWarp>.55){ vec2 d=vec2(.012*sin(uTime*.9),.005*cos(uTime*1.3))*(uWarp-.55); s=mix(s,texture(tS,u+d).rgb,.38); }
  { vec2 q=1./vec2(textureSize(tV,0)); s+=.25*(texture(tV,u+q*vec2(.75,.25)).rgb+texture(tV,u+q*vec2(-.25,.75)).rgb+texture(tV,u+q*vec2(-.75,-.25)).rgb+texture(tV,u+q*vec2(.25,-.75)).rgb); } s=mix(s,texture(tB,u).rgb,.075); s*=uExp; float vg=smoothstep(1.05,.18,length(c*vec2(1.,.86))*1.32); s*=mix(.30,1.,vg);
  s*=uGrade; s=aces(s*1.15); float l=dot(s,vec3(.2126,.7152,.0722)); s=mix(vec3(l),s,uSat*(1.-uWarp*.35)*(1.-uDead*.9)); s=mix(s,s*vec3(1.,.93,.86)+vec3(.0,.004,.010),.25); 
  s+=vec3(.42,.0,.0)*uHurt*smoothstep(.12,.55,r2*1.6); s=pow(max(s,0.),vec3(1./2.2)); float n=h12(gl_FragCoord.xy+fract(uTime*7.31)*vec2(311.,173.))+h12(gl_FragCoord.xy*1.3+fract(uTime*3.7)*vec2(97.,211.))-1.; s+=n*uGrain*(.5+.5*(1.-l))*.036+(h12(gl_FragCoord.xy+.5)-.5)/255.; outC=vec4(s*uFade,1); }`;
export const FXAA = `precision highp float; in vec2 vU; out vec4 o; uniform sampler2D tA; uniform vec2 uPx; float L(vec3 c){ return dot(c,vec3(.299,.587,.114)); }
void main(){ vec3 m=texture(tA,vU).rgb; float a=L(texture(tA,vU+uPx*vec2(-1,-1)).rgb),b=L(texture(tA,vU+uPx*vec2(1,-1)).rgb),c=L(texture(tA,vU+uPx*vec2(-1,1)).rgb),d=L(texture(tA,vU+uPx*vec2(1,1)).rgb),e=L(m); float lo=min(e,min(min(a,b),min(c,d))),hi=max(e,max(max(a,b),max(c,d))); vec2 D=vec2(-((a+b)-(c+d)),((a+c)-(b+d))); float r=max((a+b+c+d)*.03125,.0078125),q=1./(min(abs(D.x),abs(D.y))+r); D=clamp(D*q,-8.,8.)*uPx; vec3 A=.5*(texture(tA,vU+D*(1./3.-.5)).rgb+texture(tA,vU+D*(2./3.-.5)).rgb),B=A*.5+.25*(texture(tA,vU-D*.5).rgb+texture(tA,vU+D*.5).rgb); float l=L(B); o=vec4(l<lo||l>hi?A:B,1); }`;
export const DUST_V = `precision highp float; in vec3 aS; uniform vec3 uCam; uniform float uTime, uPxs; uniform vec4 uSp[4], uSd[4]; uniform vec3 uSc[4]; uniform float uDrip; out float vA; out vec3 vC;
void main(){ vec3 s=aS; float B=7.; vec3 p; if(uDrip>.5&&s.x>.72){ p=vec3(s.x*37.,-uTime*(5.+s.y*2.)+s.y*50.,s.z*41.); } else p=s*B*3.+vec3(sin(uTime*.21+s.y*40.)*.5,-uTime*.035+sin(uTime*.3+s.x*30.)*.12,cos(uTime*.17+s.z*50.)*.5); p=mod(p-uCam+B*.5,B)-B*.5+uCam; vec4 v=viewMatrix*vec4(p,1); gl_Position=projectionMatrix*v; float d=-v.z; vec3 c=vec3(.010,.011,.012)*(uDrip>.5&&s.x>.72?6.:1.); for(int i=0;i<4;i++){ if(uSc[i].x<=0.) continue; vec3 l=p-uSp[i].xyz; float dd=length(l); float k=dot(l/dd,uSd[i].xyz); c+=uSc[i]*smoothstep(uSd[i].w,1.,k)*.045/(dd*dd+.7); } vC=c; vA=smoothstep(.25,.9,d)*smoothstep(B*.5,B*.3,d); gl_PointSize=clamp(uPxs*(.0035+.006*fract(s.x*91.))/d,1.,9.); }`;
export const DUST_F = 'precision highp float; in float vA; in vec3 vC; out vec4 o; void main(){ float r=length(gl_PointCoord-.5)*2.; o=vec4(vC*vA*smoothstep(1.,.2,r),0.); }';
export const PUFF_V = `precision highp float; in vec2 aQ; uniform vec4 uPos; out vec2 vU; void main(){ vU=aQ; vec4 v=viewMatrix*vec4(uPos.xyz,1); v.xy+=aQ*uPos.w; gl_Position=projectionMatrix*v; }`;
export const PUFF_F = COMMON + `in vec2 vU; out vec4 o; uniform vec4 uClr; uniform float uTime, uSeed; void main(){ float r=length(vU); float n=vn(vU*2.3+uSeed+uTime*.3)*.6+vn(vU*5.1-uTime*.4+uSeed)*.4; float a=smoothstep(1.,.1,r+n*.5-.2)*uClr.a; o=vec4(uClr.rgb*a,a*.35); }`;

// ---------------------------------------------------------------- outdoors
export const SKY_V = 'uniform vec3 uCam; out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*viewMatrix*vec4(uCam+position*50.,1); gl_Position=vec4(p.xy,p.w*.999995,p.w); }';
export const SKY_F = COMMON + /* glsl */`
in vec3 vD; out vec4 outC; uniform vec3 uMoon, uFc, uSkyC; uniform float uTime, uMo, uLite;
float fb(vec2 p){ float a=0.,k=.5; for(int i=0;i<5;i++){ a+=k*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+3.1; k*=.5; } return a; }
void main(){ vec3 d=normalize(vD); float y=d.y, m=dot(d,uMoon); vec3 c=mix(uFc*1.25,uSkyC,smoothstep(-.02,.55,y));
  vec2 q=d.xz/(max(y,0.)+.16); float t=uTime*.006, n=fb(q*1.15+vec2(t,t*.4)), w=smoothstep(.36,.72,n);
  float st=uLite>.5?0.:step(.9975,h12(floor(d.xz/(y+.35)*190.)))*smoothstep(.1,.5,y); c+=vec3(.5,.6,.75)*st*.10*(1.-w);
  float disc=smoothstep(.99955,.99968,m); vec2 mp=(d.xz-uMoon.xz)*62.; float mare=.55+.6*fb(mp+2.); vec3 mc=vec3(1.05,1.02,.92)*disc*mare*3.2;
  float hal=pow(max(m,0.),900.)*.5+pow(max(m,0.),60.)*.10+pow(max(m,0.),9.)*.035; float thin=fb(q*3.1-t*2.);
  c=mix(c,uSkyC*(.55+.5*thin)+uFc*.35,w*.8); c+=vec3(.55,.68,.9)*hal*(.35+.9*thin)*(1.-w*.35); c+=mc*(1.-w*.93); c*=uMo;
  float a=atan(d.x,d.z); for(int i=0;i<3;i++){ float f=float(i), s=22.+f*17., x=a*s+f*5.7, id=floor(x), h=h12(vec2(id,f+2.)), k=abs(fract(x)-.5)*2.; float e=(.085-.022*f)*(.55+.45*vn(vec2(a*2.6+f*9.,f)))+(.055-.012*f)*(.4+.8*h)*pow(1.-k,1.35)+.004*vn(vec2(a*240.,y*260.)); vec3 tc=uFc*mix(.85,.10,f*.5)*uMo; float cv=smoothstep(.003,-.003,y-e*mix(1.25,.72,f*.5)); c=mix(c,tc,cv); }
  outC=vec4(max(c,0.),1); }`;
export const RAIN_V = `precision highp float; in vec2 aQ; in vec4 iS; uniform vec3 uCam; uniform float uTime, uRain; uniform vec4 uRb[5], uSp[4], uSd[4]; uniform vec3 uSc[4], uFc; out float vA; out vec3 vC; out float vY;
void main(){ vec3 B=vec3(20.,11.,20.), vel=vec3(1.5,-9.5-iS.w*2.5,.7); vec3 p=iS.xyz*B+vel*uTime; p=mod(p-uCam+B*.5,B)-B*.5+uCam; bool ok=false; for(int i=0;i<5;i++) if(p.x>uRb[i].x&&p.x<uRb[i].z&&-p.z>uRb[i].y&&-p.z<uRb[i].w) ok=true; if(p.y<0.) ok=false;
  vec4 v=viewMatrix*vec4(p,1); vec3 a=mat3(viewMatrix)*normalize(vel); vec2 s=normalize(vec2(-a.y,a.x)+1e-5); float d=-v.z; float w=max(.0022,d*.0011); v.xyz+=a*aQ.y*(.17+.16*iS.w)+vec3(s*aQ.x*w,0.); gl_Position=ok&&iS.w<uRain?projectionMatrix*v:vec4(2,2,2,1);
  vec3 c=uFc*1.5+.004; for(int i=0;i<4;i++){ if(uSc[i].x<=0.) continue; vec3 l=p-uSp[i].xyz; float e=length(l); c+=uSc[i]*smoothstep(uSd[i].w,1.,dot(l/e,uSd[i].xyz))*.075/(e*e*.35+1.); } vC=c; vA=smoothstep(.3,1.2,d)*smoothstep(10.,6.,d)*min(1.,.0022/w*1.6); vY=aQ.y; }`;
export const RAIN_F = 'precision highp float; in float vA, vY; in vec3 vC; out vec4 o; void main(){ o=vec4(vC*vA*(1.-vY*vY),0.); }';
