#version 430
in vec2 uv;
out vec4 pixel;
uniform sampler2D placa;
uniform sampler2D distancia;
uniform vec4 perspectiva; // perto, longe, distância, largura na origem
uniform vec3 posicao; // centro e tamanho da esfera de foco
uniform vec4 estilo; // tempo, grade, luz do fundo, vinheta
uniform vec2 tela;
uniform vec2 foco; // desvio, abertura
float linearizar(float z){
    return perspectiva.x*perspectiva.y/(perspectiva.y-z*(perspectiva.y-perspectiva.x));
}
float hash21(vec2 p){
    vec3 q=fract(p.xyx*vec3(.103,.108,.0973));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
const vec2 amostra[12]=vec2[](
  vec2(.319,.064),vec2(-.097,.346),vec2(-.37,-.135),vec2(.19,-.41),
  vec2(.52,.237),vec2(-.34,.54),vec2(-.57,-.39),vec2(.397,-.62),
  vec2(.78,.44),vec2(-.54,.76),vec2(-.84,-.54),vec2(.65,-.76));
vec3 studio(vec2 p){
    vec2 centro=vec2(posicao.x,1.-posicao.y);
    vec2 aspect=vec2(1.778,1.);
    float t=estilo.x;
    vec2 q=(p-centro)*aspect;
    float r=dot(q,q);
    vec3 cor=vec3(.017,.029,.052);
    cor+=vec3(.041,.132,.152)*exp(-2.45*r);
    cor+=vec3(.018,.042,.071)*exp(-1.6*length(q+vec2(.65,-.31)));
    cor+=vec3(.069,.043,.025)*exp(-4.*dot(q-vec2(.56,.42),q-vec2(.56,.42)));
    vec2 gr=p*vec2(24.,13.5)+vec2(t*.032,.23);
    vec2 d=abs(fract(gr+.5)-.5);
    float grid=smoothstep(.018,.0,min(d.x,d.y))*.024+smoothstep(.026,.008,max(d.x,d.y))*.072;
    cor+=grid*estilo.y*vec3(.45,.91,1.)*smoothstep(.04,.48,length(q));
    return cor*estilo.z;
}
void main(){
    vec2 p=vec2(uv.x,1.-uv.y);
    vec4 m=texture(placa,p);
    float raw=texture(distancia,p).r;
    float dist=linearizar(raw);
    float unit=perspectiva.w/perspectiva.z;
    float mm=dist*unit/tela.x;
    vec3 bg=studio(p);
    vec3 result=bg;
    vec2 delta=vec2(dFdx(dist),dFdy(dist));
    if(m.a>.001){
        float ao=0.;
        float rad=min(34.,max(5.,1.54/mm));
        float coc=clamp(abs(dist-perspectiva.z-foco.x)*foco.y,0.,7.);
        vec4 b=vec4(0);
        float weight=0.;
        vec2 tex=1./tela;
        for(int i=0;i<12;i++){
            vec2 dp=amostra[i]*rad;
            float depth=linearizar(texture(distancia,p+dp*tex).r);
            float d=dist-depth;
            float r=length(dp)*mm;
            float e=max(0.,d-max(.08*r,.018));
            float thick=smoothstep(4.6,1.4,d);
            float ratio=e/(r+e+.0001);
            ao+=ratio*thick;
            if(coc>.5){
                vec4 n=texture(placa,p+amostra[i]*coc*tex);
                b+=n;weight+=1.;
            }
        }
        ao=clamp(ao*.104,0.,.56);
        ao*=mix(1.,.21,smoothstep(mm*3.,mm*7.,length(delta)));
        if(weight>1.)m=mix(m,b/weight,smoothstep(.51,1.68,coc)*.88);
        result=m.rgb*(1.-ao)+(1.-m.a)*bg;
    }
    vec2 edge=uv-.5;
    result*=1.-estilo.w*dot(edge,edge)*.61;
    result+=(hash21(gl_FragCoord.xy)-.5)*.007;
    pixel=vec4(result,1.);
}
