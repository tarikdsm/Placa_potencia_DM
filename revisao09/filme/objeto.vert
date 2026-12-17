#version 430
uniform mat4 camera;
uniform mat4 luz;
uniform sampler2D dados;
in vec3 p;
in vec3 n;
in float id;
in vec4 base;
in vec2 params;
out vec3 pos;
out vec3 normal;
out vec3 cor;
out vec3 s;
out vec2 superficie;
out vec4 realce;
out float progresso;
out float corte;
void main(){
    int k=int(id);
    vec4 r0=texelFetch(dados,ivec2(0,k),0);
    vec4 r1=texelFetch(dados,ivec2(1,k),0);
    vec4 r2=texelFetch(dados,ivec2(2,k),0);
    vec4 op=texelFetch(dados,ivec2(4,k),0);
    vec4 u=vec4(p,1);
    pos=vec3(dot(r0,u),dot(r1,u),dot(r2,u));
    if(op.x<.5){
        gl_Position=vec4(2,2,2,1);
        return;
    }
    normal=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n));
    realce=texelFetch(dados,ivec2(3,k),0);
    cor=base.rgb*op.y;
    superficie=vec2(base.a,params.x);
    progresso=params.y>=1.9 && op.w>.5 ? params.y-2. : params.y;
    corte=op.z;
    s=(luz*vec4(pos,1)).xyz*.5+.5;
    gl_Position=camera*vec4(pos,1);
}
