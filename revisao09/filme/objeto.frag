#version 430
in vec3 pos;
in vec3 normal;
in vec3 cor;
in vec3 s;
in vec2 superficie;
in vec4 realce;
in float progresso;
in float corte;
uniform vec3 olho;
uniform vec3 solar;
uniform sampler2DShadow mapa;
uniform float verso, luzMix;
out vec4 pixel;
float rand3(vec3 p){
    p=fract(p*.1031);p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float sombra(float nl){
    vec3 loc=vec3(s.xy,s.z-.00028-.00078*(1.-nl));
    vec2 stepUV=1.34/vec2(textureSize(mapa,0));
    return .22*texture(mapa,loc)
      +.195*texture(mapa,loc+vec3(.94*stepUV.x,.41*stepUV.y,0))
      +.195*texture(mapa,loc+vec3(-.4*stepUV.x,.94*stepUV.y,0))
      +.195*texture(mapa,loc+vec3(-.94*stepUV.x,-.41*stepUV.y,0))
      +.195*texture(mapa,loc+vec3(.4*stepUV.x,-.94*stepUV.y,0));
}
float panel(vec3 R,vec3 L,float w,float smoothness){
    float d=1.-dot(R,L);
    return smoothstep(w+smoothness,w,d);
}
vec3 spec(vec3 N,vec3 V,vec3 L,float r,vec3 f0){
    vec3 h=normalize(L+V);
    float nh=max(dot(N,h),0.);
    float a=r*r;
    float a2=a*a;
    float d=(nh*nh*(a2-1.)+1.);
    float D=a2/(d*d+.00008);
    float nl=max(dot(N,L),0.);
    float nv=max(dot(N,V),0.);
    float k=.125*(r+1.)*(r+1.);
    float f=1.-clamp(dot(V,h),0.,1.);
    vec3 F=f0+(1.-f0)*(f*f*f*f*f);
    return F*(D*nl*.08)/(mix(nl,1.,k)*mix(nv,1.,k)+.0001);
}
void main(){
    if(progresso>corte)discard;
    vec3 V=normalize(olho-pos);
    vec3 N=normalize(normal);
    if(dot(N,V)<0.) N=-N;
    float metal=superficie.x;
    float rough=superficie.y;
    vec3 albedo=cor;
    float a=clamp(dot(N,solar),0.,1.);
    float vis=sombra(a);
    vec3 R=reflect(-V,N);
    float fres=pow(clamp(1.-dot(N,V),0.,1.),3.);
    vec3 teto=mix(vec3(0,0,1),vec3(0,0,-1),verso);
    vec3 lateral=normalize(vec3(.69,.68,0)+.26*teto);
    vec3 rim=normalize(vec3(-.83,.6,.0)+.37*teto);
    float hemi=dot(N,teto)*.5+.5;
    float h=abs(pos.z+.8);
    float prox=mix(.73,1.,smoothstep(0.,3.,h));
    vec3 ambient=mix(vec3(.11,.13,.17),vec3(.35,.415,.53),hemi);
    vec3 C=ambient*prox;
    C+=a*vec3(1.42,1.36,1.24)*(.11+.89*vis);
    C+=max(0.,dot(N,lateral))*vec3(.36,.67,.83);
    C+=max(0.,dot(N,rim))*vec3(1.04,.56,.33);
    vec3 f0=mix(vec3(.039),albedo,metal);
    vec3 env=mix(vec3(.045,.066,.084),vec3(.41,.48,.58),dot(R,teto)*.5+.5);
    float r=rough*.39;
    env+=vec3(2.,1.85,1.67)*panel(R,solar,.108,r);
    env+=vec3(1.12,2.2,3.05)*panel(R,lateral,.05,r);
    env+=vec3(1.66,1.2,.76)*panel(R,rim,.036,r);
    env+=vec3(.86,1.1,1.4)*pow(1.-abs(R.z),7.);
    vec3 lit=C*albedo*(1.-metal*.86);
    lit+=env*(f0+(.67-f0)*fres)*mix(.91,.56,rough)*(.47+.53*vis);
    lit+=min(vec3(2.),spec(N,V,solar,rough,f0))*vis;
    lit+=spec(N,V,lateral,min(.85,rough+.14),f0)*vec3(.36,.78,1.);
    lit+=spec(N,V,rim,min(.85,rough+.12),f0)*vec3(1.,.68,.28);
    lit+=.052*vec3(.25,.66,.76)*fres;
    float noise=rand3(floor(pos*31.42));
    lit*=.976+noise*.048;
    // A luz de contorno identifica cada componente em destaque.
    float k=realce.a;
    lit=lit*(1.-.21*k)+realce.rgb*k*(.19+fres*.82+dot(N,teto)*.03);
    lit*=luzMix;
    vec3 result=pow(max(lit*1.08/(1.+lit*.74),vec3(.00001)),vec3(.47));
    pixel=vec4(result,1.);
}
