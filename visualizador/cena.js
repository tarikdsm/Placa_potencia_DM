// Medidas em mm. A origem do inventário é o canto superior esquerdo da frente.
function criarCena(T,D,events){
 const map=document.getElementById('map'),pi=Math.PI,V=T.Vector3;
 let canvas=document.getElementById('web'),renderer,cpu=false;
 function software(){
   const fresh=canvas.cloneNode(false);canvas.replaceWith(fresh);canvas=fresh;
   renderer=criarCPU(T,canvas);cpu=true;
 }
 try{
   if(new URLSearchParams(location.search).has('cpu')||location.hash==='#cpu')throw Error();
   const options={alpha:true,antialias:true,powerPreference:'low-power'};
   const context=canvas.getContext('webgl2',options)||canvas.getContext('webgl',options);
   if(!context)throw Error();
   renderer=new T.WebGLRenderer({canvas,context,...options});
   renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
   renderer.outputColorSpace=T.SRGBColorSpace;
 }catch{software()}
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,1,1400),root=new T.Group();
 cam.position.z=600;scene.add(root);
 const light=new T.DirectionalLight(0xfff9eb,2.05);
 light.position.set(-65,100,155);light.castShadow=true;
 Object.assign(light.shadow.camera,{left:-92,right:92,top:92,bottom:-92,near:10,far:380});
 light.shadow.mapSize.set(2048,2048);light.shadow.bias=-.00012;light.shadow.normalBias=.05;
 const rim=new T.DirectionalLight(0xc4ddff,1.25);rim.position.set(6,-3,4);
 scene.add(new T.HemisphereLight(0xe6f1ff,0xd5ddf3,1.24),light,rim);
 const all={},parts={},objects=[],surface=new T.Group(),F=new T.Group(),B=new T.Group();
 root.add(surface,F,B);
 const wp=(x,y,z=0)=>new V(x-50,37.5-y,z);
 const material=(c,m=0,r=.68)=>new T.MeshStandardMaterial({color:c,metalness:m,roughness:r});
 function piece(parent,geo,mat,v,key){
   const obj=new T.Mesh(geo,mat);parent.add(obj);obj.position.copy(v);
   obj.userData.key=key;obj.receiveShadow=true;
   objects.push(obj);return obj
 }
 function boardPaint(back){
   const tile=document.createElement('canvas'),s=22;
   tile.width=100*s;tile.height=75*s;
   const c=tile.getContext('2d');
   c.scale(s,s);c.fillStyle=back?'#126346':'#11664c';c.fillRect(0,0,100,75);
   c.lineJoin=c.lineCap='round';
   function poly(pts,color,width){
     c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
     c.strokeStyle=color;c.lineWidth=width;c.stroke()
   }
   if(back){
     D.tracks.forEach((path,i)=>{
       const t=i<9?1.44:i<18?.78:.36;
       poly(path,'#0c5038',t+.26);poly(path,i<16?'#78a264':'#629569',t)
     });
     for(const {pos:[x,y],bridge} of D.pins){
       c.fillStyle='#0d513c';c.beginPath();c.arc(x,y,y<16?.73:1.21,0,2*pi);c.fill();
       c.fillStyle=bridge?'#d9a24b':'#baba86';c.beginPath();c.arc(x,y,y<16?.56:1.03,0,2*pi);c.fill()
     }
   }
   function print(txt,x,y,size,angle=0,col='#e1ebd8'){
     c.save();c.translate(x,y);c.rotate(angle);if(back)c.scale(-1,1);
     c.fillStyle=col;c.textAlign='center';c.textBaseline='middle';c.font='bold '+size+'px monospace';
     c.fillText(txt,0,0);c.restore()
   }
   const face=D.parts.filter(p=>p.face===(back?'B':'F'));
   const used=face.map(p=>[p.x,p.y,p.w+.22,p.h+.22]);
   for(const p of face){
     const {x,y,w,h}=p;
     c.save();c.translate(x,y);c.rotate((back?-1:1)*p.angle*pi/180);
     const circle=p.kind==='can';
     c.beginPath();
     if(circle)c.arc(0,0,w*.51,0,pi*2);else c.roundRect(-w/2-.12,-h/2-.12,w+.24,h+.24,Math.min(.45,h*.14));
     if(!back&&p.kind!=='empty'){
       c.shadowColor='rgba(0,10,7,.85)';c.shadowBlur=s*1.15;c.shadowOffsetY=s*.5;
       c.fillStyle='#0a4938';c.fill();c.shadowBlur=0;c.shadowOffsetY=0;c.shadowColor='transparent'
     }
     c.strokeStyle=p.kind==='empty'?'#dfc282':'#d1e3cb';c.lineWidth=back?.1:.15;c.stroke();c.restore()
   }
   for(const p of face){
     const fs=back?.68:1.02,a=p.id.length*fs*.62+.19,b=fs+.14;
     const dx=p.w/2+.31,dy=p.h/2+.31;
     for(const [x,y,r] of [[p.x,p.y+dy+b/2,0],[p.x,p.y-dy-b/2,0],[p.x+dx+b/2,p.y,1],[p.x-dx-b/2,p.y,1]]){
       const w=r?b:a,h=r?a:b;
       if(x-w/2<1||y-h/2<1||x+w/2>99||y+h/2>74||used.some(([u,v,A,B])=>Math.abs(x-u)<(A+w)/2&&Math.abs(y-v)<(B+h)/2))continue;
       print(p.id,x,y,fs,r*pi/2);used.push([x,y,w,h]);break
     }
   }
   if(back){
     print('11-03259-07',10,72.8,1.32);print('T1_BLACK',30,18.2,.89);print('T1_WHITE',18.5,18.2,.89);print('T1_YELLOW',35.2,59.2,.84);
   }else{
     print('11-03259-07',51,27,1.21);print('22V',70.8,3.1,1.52);print('54V',92.5,19,1.36);
   }
   // Fina variação de cor da máscara. Não cria cobre fictício.
   const a=c.getImageData(0,0,tile.width,tile.height),px=a.data;let seed=7157;
   for(let j=0;j<px.length;j+=4){seed=(seed*16807)%2147483647;const t=(seed/2147483647-.5)*9;px[j]+=t;px[j+1]+=t;px[j+2]+=t}
   c.putImageData(a,0,0);const tex=new T.CanvasTexture(tile);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;
   return tex
 }
 const shape=new T.Shape(D.edge.map(([x,y])=>new T.Vector2(x-50,37.5-y)));
 for(const [x,y,d] of D.holes){const hole=new T.Path();hole.absarc(x-50,37.5-y,d/2,0,2*pi,true);shape.holes.push(hole)}
 const core=new T.ExtrudeGeometry(shape,{bevelEnabled:false,depth:1.58,curveSegments:22});
 piece(surface,core,material(0x546e51),new V(0,0,-.79),'board');
 for(const sign of [1,-1]){
   const geo=new T.ShapeGeometry(shape,22),uv=geo.attributes.uv;
   for(let i=0;i<uv.count;i++)uv.setXY(i,.5+uv.getX(i)/100,.5+uv.getY(i)/75);
   const mat=new T.MeshStandardMaterial({map:boardPaint(sign<0),roughness:.69,metalness:.04,side:sign<0?T.BackSide:T.FrontSide});
   piece(surface,geo,mat,new V(0,0,sign*.801),'board');
   D.holes.forEach(([x,y,d],i)=>{
     piece(surface,new T.RingGeometry(d/2,d/2+.91,48),material(0xd08e36,.42,.34),wp(x,y,.818*sign),'Furo'+(i+1)).rotation.x=sign<0?pi:0
   })
 }
 const silver=material(0xc3c5bf,.55,.28);
 const fios=D.pins.filter(pin=>pin.wire);
 for(const pin of D.pins){
   const [x,y]=pin.pos,r=y<16?.39:.8,v=wp(x,y,-.81);
   const m=piece(surface,new T.SphereGeometry(r,16,9),silver,v,pin.id);m.scale.z=.69;
   piece(surface,new T.CylinderGeometry(r*.39,r*.52,.95,12),silver,wp(x,y,-1.21),pin.id).rotation.x=pi/2;
   all[pin.id]={obj:surface,local:wp(x,y,-1.73)}
 }
 for(const p of D.parts){
   const g=criarComponente(T,p,fios),sg=p.face==='F'?1:-1;
   const box=new T.Box3().setFromObject(g);
   const top=Math.max(.24,Math.min(box.max.z,p.kind==='conn'?5.5:30));
   (sg>0?F:B).add(g);g.position.copy(wp(p.x,p.y,.832*sg));
   g.rotation.set(0,sg<0?pi:0,-p.angle*pi/180,'YXZ');
   g.traverse(mesh=>{if(mesh.isMesh){mesh.userData.key??=p.id;objects.push(mesh)}});
   all[p.id]={obj:g,local:new V(0,0,top)};parts[p.id]=g
 }
 let W=1,H=1,scale=1,baseScale=1,zoom=1,ox=0,oy=0,raf=0,active=false,view='3D',explode=false;
 const side=()=>new V(0,0,1).applyQuaternion(root.quaternion).z>0?'F':'B';
 function world(id){
   const a=all[id];return a?a.local.clone().applyMatrix4(a.obj.matrixWorld):new V()
 }
 function screen(v){
   const q=v.clone().project(cam);return [(q.x+1)*W/2,(1-q.y)*H/2]
 }
 function project(id){return screen(world(id))}
 function onBoard(x,y,back){return screen(wp(x,y,back?-1:1).applyMatrix4(surface.matrixWorld))}
 function frame(){
   const small=W<550||H<470;
   const pts=[];
   for(const [x,y] of D.edge)for(const z of [-1.7,1])pts.push(wp(x,y,z));
   for(const p of D.parts){
     const a=all[p.id],g=a.obj;
     if(p.face==='B'&&!explode&&side()==='F')continue;
     for(const x of [-1,1])for(const y of [-1,1]){
       pts.push(new V(x*p.w*.5,y*p.h*.5,a.local.z).applyMatrix4(g.matrix).add(g.parent.position))
     }
   }
   const bb=new T.Box3().setFromPoints(pts.map(v=>v.applyQuaternion(root.quaternion)));
   const sz=bb.getSize(new V()),center=bb.getCenter(new V());
   const reserveX=small?49:106, reserveY=small?78:158;
   baseScale=Math.max(.5,Math.min((W-reserveX)/sz.x,(H-reserveY)/sz.y));
   zoom=1;ox=-center.x*baseScale-(small?9:7);oy=center.y*baseScale-(small?0:7)
 }
 function refresh(){
   scale=baseScale*zoom;
   Object.assign(cam,{left:(-W/2-ox)/scale,right:(W/2-ox)/scale,top:(H/2+oy)/scale,bottom:(-H/2+oy)/scale});
   cam.updateProjectionMatrix();cam.updateMatrixWorld();root.updateMatrixWorld(true)
 }
 function draw(){
   raf=0;refresh();
   const q=Math.min(cpu?(active?.69:1.48):Math.max(1.1,Math.min(2,devicePixelRatio)),Math.sqrt((cpu?2300000:4200000)/(W*H)));
   const w=Math.round(W*q),h=Math.round(H*q);
   if(canvas.width!==w||canvas.height!==h)renderer.setSize(w,h,false);
   renderer.render(scene,cam);
   const axes=document.getElementById('axes');
   const labels=[];
   axes.innerHTML=['#ff8b8e','#83e0b9','#81b3ff'].map((c,i)=>{
     const a=new V();a.setComponent(i,1);a.applyQuaternion(root.quaternion);
     let x=31+a.x*23,y=31-a.y*23;
     if(labels.some(([u,t])=>Math.hypot(x-u,y-t)<15)){
       const len=Math.hypot(a.x,a.y)||1;
       x=31+18*a.x/len-13*a.y/len;y=31-18*a.y/len-13*a.x/len
     }
     labels.push([x,y]);
     return '<line x1="31" y1="31" x2="'+x+'" y2="'+y+'" stroke="'+c+'" stroke-width="1.5"/><circle cx="'+x+'" cy="'+y+'" r="7" fill="#13212a" stroke="'+c+'"/><text text-anchor="middle" x="'+x+'" y="'+(y+3)+'" fill="'+c+'" font-family="Plex" font-size="9">'+'XYZ'[i]+'</text>'
   }).join('')+'<circle cx="31" cy="31" r="3" fill="#c6d3dc"/>';
   events.draw({W,H,side:side(),view,explode,scale,zoom,active,cpu,project,onBoard});
 }
 function render(){if(!raf)raf=requestAnimationFrame(draw)}
 function orient(mode){
   view=mode;explode=mode==='E';F.position.z=explode?47:0;B.position.z=explode?-47:0;
   root.rotation.set(mode==='F'||mode==='B'?0:explode?-1.10:-.69,mode==='B'?pi:0,mode==='F'||mode==='B'?0:explode?-.12:-.23,'XYZ');
   root.updateMatrixWorld(true);frame();render()
 }
 function fit(){frame();render()}
 function focus(id,factor=2.4,newSide){
   if(newSide&&newSide!==side())orient(newSide);
   zoom=factor;refresh();
   const c=world(id);
   ox=-c.x*scale;oy=c.y*scale;render()
 }
 function zoomBy(f,x=W/2,y=H/2){
   const old=zoom;zoom=Math.min(18,Math.max(.45,zoom*f));
   ox=(ox-x+W/2)*zoom/old+x-W/2;oy=(oy-y+H/2)*zoom/old+y-H/2;render()
 }
 function spin(dx,dy){
   root.rotateOnWorldAxis(new V(0,1,0),dx*.007);
   root.rotateOnWorldAxis(new V(1,0,0),dy*.007);view=explode?'E':'3D';render()
 }
 let glowed=[];
 function glow(ids,color=0x167c68){
   for(const [m,saved] of glowed)m.emissive.copy(saved);
   glowed=[];const seen=new Set();
   ids.forEach(id=>parts[id]?.traverse(m=>{
     if(m.userData.key===id&&m.material?.emissive&&!seen.has(m.material)){
       glowed.push([m.material,m.material.emissive.clone()]);seen.add(m.material);
       m.material.emissive.setHex(color).multiplyScalar(.56)
     }
   }));render()
 }
 const ray=new T.Raycaster();
 function hit(x,y){
   refresh();ray.setFromCamera(new T.Vector2(2*x/W-1,1-2*y/H),cam);
   const h=ray.intersectObjects(objects,false)[0];
   if(!h)return null;
   const id=h.object.userData.key;
   if(id!=='board')return {id};
   const v=surface.worldToLocal(h.point.clone()),u=v.x+50,b=37.5-v.y;
   if(!explode&&Math.abs(v.z)>.65){
     // Os locais livres têm ilhas separadas. O centro também é selecionável.
     const free=D.parts.find(p=>p.kind==='empty'&&p.face===(v.z<0?'B':'F')&&Math.abs(u-p.x)<=p.w/2&&Math.abs(b-p.y)<=p.h/2);
     if(free)return {id:free.id}
   }
   if(v.z<0){
     let best=Math.max(.43,Math.min(1,4.2/scale)),index=-1;
     D.tracks.forEach((path,i)=>path.slice(1).forEach(([x1,y1],k)=>{
       const [x0,y0]=path[k],dx=x1-x0,dy=y1-y0,t=Math.max(0,Math.min(1,((u-x0)*dx+(b-y0)*dy)/(dx*dx+dy*dy)));
       const d=Math.hypot(u-x0-dx*t,b-y0-dy*t);
       if(d<best){best=d;index=i}
     }));
     if(index!==-1)return {id:'TR'+(index+1)}
   }
   return {id:'board',x:u,y:b,face:v.z>0?'F':'B'}
 }
 const pointers=new Map();let last=null,moved=false,drag=false,start=null,hover=0;
 const xy=e=>{const r=canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
 canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onpointerdown=e=>{
   if(![0,1,2].includes(e.button))return;
   canvas.setPointerCapture(e.pointerId);cancelAnimationFrame(hover);events.tip(null);
   last=start=xy(e);pointers.set(e.pointerId,last);drag=e.shiftKey||e.button!==0;
   moved=pointers.size>1;canvas.classList.add('grab')
 };
 canvas.onpointermove=e=>{
   const p=xy(e);
   if(!pointers.has(e.pointerId)){
     if(e.pointerType==='touch')return;
     cancelAnimationFrame(hover);hover=requestAnimationFrame(()=>{const t=hit(...p);events.tip(t,...p);canvas.style.cursor=t&&t.id!=='board'?'pointer':'grab'});return
   }
   const old=pointers.get(e.pointerId);pointers.set(e.pointerId,p);
   if(pointers.size>1){
     const other=Array.from(pointers.entries()).find(([key])=>key!==e.pointerId)[1],dist=q=>Math.hypot(other[0]-q[0],other[1]-q[1]);
     active=true;zoomBy(Math.max(.7,Math.min(1.4,dist(p)/Math.max(1,dist(old)))),(p[0]+other[0])/2,(p[1]+other[1])/2);
     ox+=(p[0]-old[0])*.5;oy+=(p[1]-old[1])*.5;last=p;return
   }
   if(!moved&&Math.hypot(start[0]-p[0],start[1]-p[1])<4)return;
   moved=active=true;const dx=p[0]-last[0],dy=p[1]-last[1];last=p;
   if(drag||e.shiftKey){ox+=dx;oy+=dy;render()}else spin(dx,dy)
 };
 function up(e){
   if(!pointers.delete(e.pointerId))return;
   if(pointers.size){last=Array.from(pointers.values())[0];return}
   canvas.classList.remove('grab');active=false;
   if(!moved&&e.type==='pointerup'&&!drag)events.click(hit(...xy(e)));
   render()
 }
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=up;
 canvas.onpointerleave=()=>{cancelAnimationFrame(hover);events.tip(null)};
 canvas.addEventListener('wheel',e=>{e.preventDefault();zoomBy(Math.exp(-Math.min(220,Math.max(-220,e.deltaY*(e.deltaMode===1?14:1)))*.00155),...xy(e))},{passive:false});
 canvas.ondblclick=e=>{const h=hit(...xy(e));if(h&&all[h.id])focus(h.id,3);else fit()};
 function resize(){W=Math.max(map.clientWidth,1);H=Math.max(map.clientHeight,1);frame();render()}
 new ResizeObserver(resize).observe(map);resize();orient('3D');
 return {orient,fit,focus,zoomBy,glow,render,side,spin,project,hit,get view(){return view},get zoom(){return zoom}}
}
