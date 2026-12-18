#version 430
// Composição SDR. O mapa de profundidade está em milímetros no espaço da câmera.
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
const vec2 disk[12]=vec2[](
  vec2(.319,.064),vec2(-.097,.346),vec2(-.37,-.135),vec2(.19,-.41),
  vec2(.52,.237),vec2(-.34,.54),vec2(-.57,-.39),vec2(.397,-.62),
  vec2(.78,.44),vec2(-.54,.76),vec2(-.84,-.54),vec2(.65,-.76));
float depth(float z) {
  return perspectiva.x*perspectiva.y/(perspectiva.y-z*(perspectiva.y-perspectiva.x));
}
float rand(vec2 p) {
  vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
vec3 background(vec2 p) {
  float time=estilo.x;
  vec2 r=(p-vec2(posicao.x,1.-posicao.y))*vec2(1.77778,1.);
  vec2 d=(p-.5)*vec2(1.77778,1.);
  vec3 light=vec3(.008,.022,.047)
   +vec3(.013,.061,.087)*exp(-1.95*dot(d,d))
   +(.080*tom+vec3(.006,.033,.036))*exp(-3.1*dot(r,r));
  vec2 k=d-vec2(.7+.037*sin(.25*time),.39);
  light+=(.105*tom+vec3(.03,.048,.047))*exp(-6.*dot(k,k));
  k=d-vec2(-.54,-.45);
  light+=vec3(.046,.034,.038)*exp(-5.6*dot(k,k));
  vec2 g=d*13.5+vec2(.053*time,.24);
  vec2 u=abs(fract(g+.5)-.5);
  float a=1.-smoothstep(.003,.014,min(u.x,u.y));
  float b=1.-smoothstep(.010,.027,max(u.x,u.y));
  light+=estilo.y*(.018*a+.081*b)*vec3(.44,.89,1.)*smoothstep(.16,.71,length(r));
  // Motes quase imperceptíveis em profundidades distintas.
  for(int i=0;i<2;i++) {
    vec2 pr=d*(i==0?7.:11.)+vec2(time*.068,-time*.101)*(i==0?1.:1.61);
    vec2 cell=floor(pr);
    float phase=rand(cell+3.2);
    float dist=length(fract(pr)-.11-.78*vec2(phase,rand(cell)));
    float z=(.021+.016*sin(phase*31.+time*.87))*(1.-smoothstep(.0,.014+phase*.014,dist));
    light+=z*(.5+tom);
  }
  return light*estilo.z;
}
void main(){
  vec2 p=vec2(uv.x,1.-uv.y);
  vec2 tex=1./tela;
  vec4 m=texture(placa,p);
  vec3 bg=background(p);
  float dist=depth(texture(distancia,p).r);
  float edge=length(vec2(dFdx(dist),dFdy(dist)));
  vec3 a=bg;
  if(m.a>.001){
    if(nuvem>.5){
      a=m.rgb+(1.-m.a)*bg;
    } else {
      float mm=dist*(perspectiva.w/perspectiva.z)/tela.x;
      float radius=clamp(1.78/mm,5.,41.);
      float blur=clamp(abs(dist-perspectiva.z-foco.x)*foco.y*tela.x/1920.,0.,9.);
      float ao=0.;
      vec4 b=vec4(0);
      for(int i=0;i<12;i++){
        vec2 offset=disk[i]*radius;
        float h=dist-depth(texture(distancia,p+tex*offset).r);
        float r=length(offset)*mm;
        float z=max(0.,h-max(.07*r,.013));
        ao+=z/(r+z+.001)*(1.-smoothstep(1.2,4.5,h));
        if(blur>.52)b+=texture(placa,p+tex*disk[i]*blur);
      }
      ao=clamp(ao*.108,0.,.55)*mix(1.,.25,smoothstep(3.*mm,7.*mm,edge));
      if(blur>.52)m=mix(m,b/12.,.87*smoothstep(.52,1.8,blur));
      vec3 rgb=m.rgb*(1.-ao);
      vec3 film=rgb*(1.025+.39*rgb*(1.-rgb))-.042;
      float y=dot(film,vec3(.2126,.7152,.0722));
      film=mix(vec3(y),film,1.15);
      film+=vec3(.004,.015,.027)*(1.-smoothstep(.02,.52,y));
      a=film+(1.-m.a)*bg;
    }
    if(scan>-1.) {
      float dx=abs(p.x-.13*(p.y-.5)-scan);
      a+=tom*(.55*exp(-465.*dx)+.16*exp(-32.*dx));
    }
  }
  vec2 v=uv-.5;
  a*=1.-estilo.w*dot(v,v)*.73;
  a+=(rand(gl_FragCoord.xy)-.5)*.006;
  pixel=vec4(clamp(a,0.,1.),1.);
}
