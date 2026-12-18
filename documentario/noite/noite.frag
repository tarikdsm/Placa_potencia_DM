#version 430
// Quadro vertical. Distâncias no espaço da câmera em milímetros.
in vec2 uv;
out vec4 pixel;
uniform sampler2D placa;
uniform sampler2D distancia;
uniform vec4 perspectiva;
uniform vec3 posicao;
uniform vec4 estilo;
uniform vec2 tela;
uniform vec2 foco;
uniform float nuvem;
uniform float scan;
uniform vec3 tom;
const vec2 disc[12]=vec2[](
 vec2(.32,.064),vec2(-.097,.35),vec2(-.42,-.12),vec2(.21,-.39),
 vec2(.52,.24),vec2(-.31,.46),vec2(-.57,-.39),vec2(.4,-.61),
 vec2(.77,.015),vec2(-.1,.75),vec2(-.7,.52),vec2(.002,-.87));
float depth(float z) {
 return perspectiva.x*perspectiva.y/(perspectiva.y-z*(perspectiva.y-perspectiva.x));
}
float hash(vec2 p) {
 vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
vec3 night(vec2 p){
 float t=estilo.x;
 vec2 r=(p-vec2(posicao.x,1.-posicao.y))*vec2(1.,tela.y/tela.x);
 float R=length(r);
 vec3 ink=vec3(.010,.021,.055)+vec3(.014,.031,.06)*exp(-3.*R*R);
 vec2 left=r+vec2(.37,.04*sin(t*.7));
 vec2 right=r-vec2(.38,.18+.08*cos(t*.5));
 ink+=(.18*tom+.034)*exp(-8.9*dot(left,left));
 ink+=vec3(.088,.136,.24)*exp(-8.*dot(right,right));
 ink+=vec3(.013,.057,.1)*exp(-14.*R*R);
 vec2 g=(r+vec2(.007*t,.0))*10.;
 vec2 dp=abs(fract(g+.5)-.5);
 float crosshair=(1.-smoothstep(.002,.019,min(dp.x,dp.y)))*(1.-smoothstep(.015,.09,max(dp.x,dp.y)));
 ink+=crosshair*(.13+.08*tom)*estilo.y;
 for(int j=0;j<3;j++){
   float k=7.+float(j)*6.;
   vec2 pos=r*k+vec2(-.17,.24)*t*(.71+.67*float(j));
   vec2 cell=floor(pos);
   float q=hash(cell);
   float a=length(fract(pos)-.1-.8*vec2(q,hash(cell+4.66)));
   float spark=(.053+.05*sin(t*.97+q*33.))*(1.-smoothstep(0.,.018+q*.016,a));
   ink+=spark*tom;
 }
 return ink*estilo.z;
}
void main(){
 vec2 p=vec2(uv.x,1.-uv.y), tex=1./tela;
 vec4 albedo=texture(placa,p);
 vec3 bg=night(p);
 float d=depth(texture(distancia,p).r);
 vec3 rgb=bg;
 if(albedo.a>.001){
   if(nuvem>.5){
     rgb=albedo.rgb+(1.-albedo.a)*bg;
   }else{
     float mm=d*(perspectiva.w/perspectiva.z)/tela.x;
     float aoSize=clamp(1.48/mm,4.,37.);
     float blur=clamp(abs(d-perspectiva.z-foco.x)*foco.y*tela.x/1320.,0.,8.);
     float shadow=0.;
     vec4 b=vec4(0);
     for(int j=0;j<12;j++){
       vec2 delta=disc[j]*aoSize;
       float h=d-depth(texture(distancia,p+tex*delta).r);
       float r=length(delta)*mm;
       float z=max(0.,h-max(.065*r,.012));
       shadow+=z/(r+z+.0001)*(1.-smoothstep(1.1,4.4,h));
       if(blur>.38)b+=texture(placa,p+tex*disc[j]*blur);
     }
     float ao=clamp(shadow*.098,0.,.53);
     if(blur>.38)albedo=mix(albedo,b/12.,.85*smoothstep(.38,1.8,blur));
     vec3 c=albedo.rgb*(1.-ao);
     c=c*(1.02+.35*c*(1.-c))-.037;
     float l=dot(c,vec3(.2126,.7152,.0722));
     c=mix(vec3(l),c,1.18)+vec3(.003,.012,.034)*(1.-smoothstep(.0,.49,l));
     rgb=c+(1.-albedo.a)*bg;
   }
   if(scan>-.75) {
     float h=abs(p.x-.24*(p.y-.5)-scan);
     rgb+=tom*(.56*exp(-410.*h)+.19*exp(-26.*h));
   }
 }
 vec2 v=uv-.5;
 rgb*=1.-estilo.w*dot(v,v)*.68;
 rgb+=(hash(gl_FragCoord.xy)-.5)*.005;
 pixel=vec4(clamp(rgb,0.,1.),1.);
}
