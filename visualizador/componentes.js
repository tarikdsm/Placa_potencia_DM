/* Reconstrução visual da 11-03259-07. Todas as medidas estão em mm.
   A superfície da placa é Z = 0. Os terminais são representações mecânicas
   aproximadas e não fornecem pinagem nem criam ligações no esquema. */
function criarComponente(THREE, p) {
  const T=THREE, {id,kind,w,h}=p, g=new T.Group(), pi=Math.PI;
  const ink=0xb7b8b5, black=0x222429, ceramic=0xbe9468, ferrite=0x38383a;
  const tape=0xffdd40, tin=0xc5cbcb, copper=0xc26a32, ivory=0xebe8db;
  const palette=new Map();
  g.name=id;
  function paint(color,roughness=.54,metalness=.02){
    const k=[color,roughness,metalness].join('/');
    if(!palette.has(k))palette.set(k,new T.MeshStandardMaterial({color,roughness,metalness}));
    return palette.get(k);
  }
  const metal=paint(tin,.31,.55), lead=paint(0xd9d9d0,.24,.38);
  const foil=paint(tape,.33), winding=paint(copper,.29,.46);
  function mount(geometry,m,x=0,y=0,z=0,rx=0,ry=0,rz=0){
    const mesh=new T.Mesh(geometry,typeof m==='number'?paint(m):m);
    mesh.position.set(x,y,z);
    mesh.rotation.set(rx,ry,rz,'ZXY');
    mesh.castShadow=mesh.receiveShadow=true;
    g.add(mesh);
    return mesh;
  }
  // z designa a base de cada caixa. Arredondar somente as arestas aparentes.
  function box(dx,dy,dz,m,x=0,y=0,z=0,r=0,rz=0){
    const geo=r && T.RoundedBoxGeometry ?
      new T.RoundedBoxGeometry(dx,dy,dz,1,Math.min(r,dx*.47,dy*.47,dz*.47)) :
      new T.BoxGeometry(dx,dy,dz);
    return mount(geo,m,x,y,z+dz/2,0,0,rz);
  }
  function rod(r,height,m,x=0,y=0,z=0,n=24){
    return mount(new T.CylinderGeometry(r,r,height,n),m,x,y,z+height/2,pi/2);
  }
  function torus(r,wire,m,x,y,z,rx=0,segments=44){
    return mount(new T.TorusGeometry(r,wire,7,segments),m,x,y,z,rx);
  }
  function bead(x,y,z,rx,ry,rz,m){
    const v=mount(new T.SphereGeometry(1,18,10),m,x,y,z);
    v.scale.set(rx,ry,rz);
  }
  function tube(points,r,m,n=14){
    const curve=new T.CatmullRomCurve3(points.map(a=>new T.Vector3(...a)));
    return mount(new T.TubeGeometry(curve,n,r,9,false),m);
  }
  // Impressão exclusivamente a partir de inscrições visíveis nas fotografias.
  function decal(geometry,aspect,draw,x,y,z,rx=0,rz=0){
    const c=document.createElement('canvas');
    c.width=aspect>2.2?512:256;
    c.height=Math.max(64,Math.round(c.width/aspect));
    const ctx=c.getContext('2d');
    ctx.textAlign='center';ctx.textBaseline='middle';
    draw(ctx,c.width,c.height);
    const map=new T.CanvasTexture(c);
    map.colorSpace=T.SRGBColorSpace;
    map.anisotropy=4;
    const mat=new T.MeshStandardMaterial({map,roughness:.65,alphaTest:.25});
    const mesh=mount(geometry,mat,x,y,z,rx,0,rz);
    mesh.name='Tinta';
    mesh.userData.tinta=true;
    mesh.castShadow=false;
    return mesh;
  }
  function print(txt,dx,dy,z,c=ink,x=0,y=0,rz=0,rx=0){
    const rows=txt.split('|');
    return decal(new T.PlaneGeometry(dx,dy),dx/dy,(ctx,W,H)=>{
      ctx.fillStyle='#'+c.toString(16).padStart(6,'0');
      ctx.font='600 '+(H/rows.length*.84)+'px monospace';
      rows.forEach((s,i)=>ctx.fillText(s,W/2,H*(i+.5)/rows.length,W*.97));
    },x,y,z,rx,rz);
  }
  function through(x,y,height=2,r=.3){
    rod(r*1.95,.08,paint(0xdbae67,.35,.36),x,y);
    mount(new T.CylinderGeometry(r*1.11,r*1.8,.38,12),lead,x,y,.25,pi/2);
    rod(r,height,metal,x,y,0,12);
  }
  function pad(x,y,a,b){
    box(a,b,.07,paint(0xc79759,.42,.46),x,y,.02);
    box(a*.94,b*.93,.14,lead,x,y,.08,.062);
  }
  function twoPads(dx,dy,wid=.26){
    for(const sign of [-1,1]){
      if(dx>dy)pad(sign*dx*(.5-wid/2),0,dx*wid,dy*.95);
      else pad(0,sign*dy*(.5-wid/2),dx*.95,dy*wid);
    }
  }
  if(kind==='empty'){
    if(id==='U9'){
      for(let k=0;k<4;k++)for(const s of [-1,1])pad(s*(w/2+.56),(k-1.5)*1.24,1.25,.5);
    } else twoPads(w,h,id==='PC56'?.22:.29);
  } else if(kind==='can'){
    const dark=['XC1','XC2','XC6'].includes(id);
    const height=({XC1:25,XC2:20,XC6:11,XC3:13,XC4:13})[id]||7.5;
    const r=.469*Math.min(w,h),top=height-.14;
    if(dark){
      const sleeve=paint(0x15171c,.27);
      for(const s of [-1,1])through(s*r*.49,0,1.4,Math.min(.4,.11*r));
      rod(r*.9,1.6,0x242226,0,0,.55,44);
      rod(r,height-2.32,sleeve,0,0,1.76,56);
      torus(r-.42,.47,sleeve,0,0,1.1);
      torus(r-.41,.48,sleeve,0,0,height-.52);
      const value=({XC1:'68µF 400V',XC2:'33µF 400V'})[id];
      if(value){
        const dx=2*pi*(r+.025),dy=height-2.6;
        // Repete a impressão ao redor da manga de proteção dos dois CapXon.
        decal(new T.CylinderGeometry(r+.025,r+.025,dy,56,1,true),dx/dy,(ctx,W,H)=>{
          ctx.fillStyle='#abb2b4';ctx.fillRect(W*.44,0,W*.12,H);
          ctx.save();ctx.translate(W/2,H/2);ctx.rotate(-pi/2);
          ctx.font='bold '+Math.round(W*.059)+'px sans-serif';
          for(const side of [-1,1]){
            ctx.fillText('CapXon',0,W*.14*side,H*.88);
            ctx.fillText(value,0,W*.222*side,H*.92);
            ctx.fillText(value,0,W*.366*side,H*.92);
          }
          ctx.restore();
          ctx.fillStyle='#27282d';ctx.font='bold '+H*.24+'px monospace';
          for(const y of [.2,.54,.88])ctx.fillText('−',W/2,H*y);
        },0,0,1.84+dy/2,pi/2,id==='XC1'?0:2.6);
        // Dobra da manga na borda da tampa, conforme as fotos 1 e 13.
        const arc=new T.RingGeometry(r*.751,r*.948,32,1,pi/2-.375,.75);
        mount(arc,paint(0xabb2b4,.41,.15),0,0,height-.226,0,0,id==='XC1'?0:2.6);
      }
      rod(r*.95,.34,sleeve,0,0,height-.58,48);
      rod(r*.748,.32,metal,0,0,height-.46,48);
      for(const a of [.24,.24+pi/2]){
        box(r*1.44,.023*r,.022,0x686b6f,0,0,top,0,a);
        box(r*1.44,.009*r,.025,lead,-.012*r*Math.sin(a),.012*r*Math.cos(a),top,0,a);
      }
    } else {
      const shell=paint(0xd4d6d3,.38,.42);
      const base=id==='XC3'||id==='XC4'?.7:1.1;
      box(w*.92,h*.92,.77,black,0,0,.19,.29);
      for(const s of [-1,1])pad(0,s*h*.49,w*.31,h*.20);
      rod(r*.94,1.6,shell,0,0,base,40);
      rod(r,top-base-1.27,shell,0,0,base+1.27,44);
      torus(r-.21,.22,shell,0,0,base+.37);
      torus(r-.13,.15,shell,0,0,top);
      const dx=r*1.985;
      const codes=({XC3:['330','35V','PDJ15'],XC4:['330','35V','PDJ15'],PC58:['47','35V','PMZ23']})[id]||['18','63V','PMZ25'];
      decal(new T.CircleGeometry(dx/2,48),1,(ctx,W,H)=>{
        ctx.fillStyle='#1060ae';ctx.fillRect(0,0,W*.235,H);
        ctx.font='bold 36px sans-serif';
        for(const [k,row] of ['CapXon',...codes].entries())ctx.fillText(row,W*.56,H*(.23+k*.175),W*.55);
      },0,0,top+.028,0,({XC3:pi/2,XC4:pi/2,PC58:-pi/2,PC64:-pi/2})[id]||0);
    }
  } else if(id==='T1'){
    // Ferrite, carretel, bobinagem e fita amarela vista de frente e pelas laterais.
    box(w*.79,h*.92,2.55,black,0,0,.85,.7);
    for(const s of [-1,1]){
      box(w*.82,2.5,17.5,ferrite,0,s*h*.399,3.1,.65);
      box(w*.93,1.15,17.9,black,0,s*h*.338,3,.39);
    }
    box(w*.83,h*.67,16.9,winding,0,0,3.2,1.6);
    for(const s of [-1,1]){
      for(let k=-3;k<=3;k++){
        box(1.2,1.12,16.1,k%2?winding:0x955224,s*w*.402,k*2.85,3.7,.4);
      }
    }
    const a=w*.452,b=h*.427;
    const outline=[[-a+1,-b],[-a*.71,-b],[-a*.64,-b+2.4],[a*.64,-b+2.4],
      [a*.71,-b],[a-1,-b],[a,-b+1],[a,b-1],[a-1,b],[4.6,b],[3.7,b-3],
      [-3.7,b-3],[-4.6,b],[-a+1,b],[-a,b-1],[-a,-b+1]];
    const path=new T.Shape(outline.map(([x,y])=>new T.Vector2(x,y)));
    const geom=new T.ExtrudeGeometry(path,{depth:2.7,bevelSegments:2,bevelThickness:.29,bevelSize:.29});
    mount(geom,paint(0x363738,.47),0,0,20.61);
    box(w*.936,h*.546,.29,foil,0,0,23.58,.11);
    for(const s of [-1,1]){
      box(.31,h*.546,21,foil,s*w*.465,0,2.71,.12);
      box(.27,h*.91,21.4,paint(0xd7a72f,.35),s*w*.451,0,1.8,.11);
      box(w*.91,.23,19.8,paint(0xeabf49,.42),0,s*h*.446,2.12,.10);
    }
    print('ATQ27|455|2223 M',18,12.3,23.906,0x6b5535);
    tube([[.2,10.6,22],[0,11.9,24.2],[1,14.9,24.5],[5,16.2,19],[7,17,5]],.94,0x17181b);
    tube([[1.4,10.9,22],[1.8,12.6,25],[2.6,16,24.7],[4,17,17],[4,17.6,.6]],.93,0xd1a182);
    tube([[8,-13.4,5],[10,-14.3,6],[14,-17,3.2],[15,-17.6,.25]],.66,0xd99430);
  } else if(id==='XL1'){
    const body=paint(0x27272a,.39), spool=paint(0xe9dbc2,.58);
    box(w*.92,h*.93,2.3,body,0,0,.62,.44);
    for(const s of [-1,1]){
      box(w*.929,2.08,18.4,body,0,s*h*.428,1.95,.47);
      box(w*.9,3.3,2.3,body,0,s*h*.401,18.1,.32);
      box(1.6,h*.89,17.8,body,s*w*.413,0,2.17,.3);
    }
    // Espiras individuais separadas por ressaltos do carretel.
    for(let k=-2;k<=2;k++){
      const y=k*3.67;
      torus(6.27,.57,spool,0,y,11,pi/2,34);
      if(k<2)for(let j=0;j<5;j++)
        torus(6.11,.29,j%2?winding:paint(0xa64e20,.31,.43),0,y+.71+j*.569,11,pi/2,34);
    }
    box(w*.44,h*.965,.32,foil,w*.171,0,20.41,.12);
    for(const s of [-1,1])box(w*.44,.34,17.88,foil,w*.171,s*h*.477,2.71,.14);
  } else if(id==='XG1'){
    const resin=paint(0x10779a,.18,.13);
    bead(-w*.22,0,.71,w*.28,h*.464,1.93,resin);
    bead(w*.22,.13,.69,w*.278,h*.463,2.08,resin);
    bead(0,-.28,.62,w*.352,h*.385,1.89,resin);
    tube([[-1.7,0,2.56],[-.3,.17,2.55],[1.04,.15,2.62],[2,.3,2.78]],.085,0x1d3991,10);
  } else if(kind==='disc'){
    const mov=id==='MOV1',radius=w*.464,m=paint(mov?0xeea818:0x0c62b0,.24);
    for(const s of [-1,1])through(s*radius*.51,0,radius*.91,.31);
    const depth=Math.min(h*.91,radius*.75);
    const profile=[[0,0],[radius*.68,.015],[radius*.88,.11],[radius*.985,.34],
      [radius,.51],[radius*.985,.69],[radius*.89,.9],[radius*.68,.985],[0,1]];
    const geo=new T.LatheGeometry(profile.map(([r,y])=>new T.Vector2(r,depth*(y-.5))),42);
    mount(geo,m,0,0,radius+1.75);
    if(mov)print('TVR|10511*',7,3.25,radius+1.75,0x865124,0,depth*.5+.035,pi,-pi/2);
  } else if(id==='XQ1'){
    for(const s of [-1,0,1])box(.65,.52,3.32,metal,2.54*s,0,.026);
    box(w*.813,h*.7,9.97,black,0,0,2.9,.4);
    box(w*.811,.89,13.15,metal,0,h*.419,2.91,.15);
  } else if(id==='XBR1'){
    for(let k=0;k<4;k++)box(.55,.89,3.61,metal,0,(k-1.5)*5.08,0);
    box(w*.886,h*.988,11.76,black,0,0,2.65,.31);
    box(w*.91,h*.99,.32,0x343439,0,0,5.51,.1);
  } else if(['C23','XC5','XF1'].includes(id)){
    const fuse=id==='XF1',height=fuse?8.24:id==='XC5'?12.8:16.6;
    const resin=fuse?0x29282a:0xc6c7c1;
    box(w*.926,h*.962,height,resin,0,0,.39,fuse?.54:.38);
    box(w*.914,h*.954,.41,fuse?black:0x9c9d93,0,0,.08,.13);
    if(fuse)print('392|T 2A 250V',7.69,3.29,height+.41,0xede8d8);
  } else if(id==='J1'){
    const shell=paint(0xe8e5cf,.34);
    box(w*.66,h*.91,9.67,shell,.41,0,.81,.45);
    box(6,h*.866,9.18,0xc6c8bb,7.71,0,.978,.46);
    for(const x of [-5.8,5.99])box(.73,h*.977,10.3,shell,x,0,.45,.21);
    for(const s of [-1,1]){
      const y=s*h*.26;
      through(-w*.453,y,4.46,.46);
      box(3.69,.82,.78,metal,-7.74,y,4.13,.11);
      box(1.32,3.62,3.64,0x888578,10.4,y,3.66,.21);
      tube([[10.1,y,5.45],[14,y,5.5],[17.6,y+.7,6],[21,y+2,7.24],[23.1,y+3.2,8.1]],1.23,
        paint(s<0?0xf3ecdf:0x1c1c21,.31));
    }
  } else if(kind==='conn'){
    const angled=id==='J3';
    box(w*.977,h*.977,3.38,ivory,0,0,.16,.17);
    box(w*.916,h*.836,2.17,0xf3efe8,0,0,3.54,.14);
    for(const s of [-1,1])box(.46,h*.84,4.64,ivory,s*w*.471,0,.37,.11);
    box(w*.46,.56,1.42,ivory,0,-h*.477,2.05,.13);
    const colors=angled?[0xc3282b,0xf5ede1,0x0c625c,0x16171a]:[0x16171a,0x0c625c,0xf5ede1,0xc3282b];
    for(let i=0;i<4;i++){
      const u=(i-1.5)*w*.209;
      box(1.38,1.93,.3,0x514c44,u,0,5.49,.088);
      tube([[u,0,5.56],[u,.03,7.32],[u*.85,.8,9.4],[u*.72,2.7,10.5],[u*.47,4.44,11.1]],.54,paint(colors[i],.31));
    }
    const route=angled?[[0,4.12,11.03],[-.76,7.65,11.91],[-2.6,10.41,12.2],[-5.4,13.9,12.51]]:
      [[0,4.12,11.03],[1.6,7.43,11.65],[5.55,9.46,11.72],[10.5,10.64,11.64]];
    tube(route,2.04,paint(0x22232a,.81));
  } else if(kind==='chip'){
    const mosfet=id.startsWith('PQ');
    const values={
      PU1:'LM5121|MH', U4:'uP9307PSAA|DFCG000.01|2210', U7:'T4A3', U8:'M19|1008 • X',
      PQ16:'B030|N10R', PQ17:'B030|N10R|1G01', PQ9:'D011|N10R|1L01'
    };
    const z=id==='U8'?2.48:mosfet?.94:1.01;
    const n={U4:5,U8:2,PU1:10,U7:2}[id]||4;
    const vertical=['PU1','PQ9','PQ16'].includes(id);
    const dx=w*(mosfet?.9:.936),dy=h*(mosfet?.895:.927);
    box(dx,dy,z,black,0,0,.23,.157);
    const spread=vertical?dy:dx,reach=(vertical?dx:dy)/2;
    const pitch=spread/n;
    for(const sign of [-1,1]){
      const count=id==='U7'&&sign===1?1:n;
      for(let k=0;k<count;k++){
        const a=(k-(count-1)/2)*pitch;
        const b=pitch*(mosfet?.44:.422),len=mosfet?.45:id==='U8'?1.26:.78;
        const q=sign*(reach+len*.344);
        if(vertical)pad(q,a,len,b*1.18);
        else pad(a,q,b*1.18,len);
        if(mosfet)continue;
        const inner=sign*(reach+.15);
        const foot=sign*(reach+.48*len);
        const flat=sign*(reach-.087);
        const points=[[flat,.29+z*.389],[inner,.29+z*.346],[foot,.31],[q+sign*len*.33,.24]];
        const shape=new T.Shape();
        shape.moveTo(points[0][0],points[0][1]+.092);
        for(const [x,y] of points.slice(1))shape.lineTo(x,y+.092);
        for(const [x,y] of points.reverse())shape.lineTo(x,y-.092);
        const pin=new T.ExtrudeGeometry(shape,{depth:b,bevelEnabled:false});
        if(vertical)mount(pin,metal,0,a+b/2,0,pi/2);
        else mount(pin,metal,a-b/2,0,0,pi/2,0,pi/2);
      }
    }
    const angle={PU1:pi/2,U4:pi,U8:-pi/2,PQ16:-pi/2,PQ17:pi,PQ9:pi/2}[id]||0;
    const turning=Math.abs(angle)===pi/2;
    print(values[id],(turning?dy:dx)*.721,(turning?dx:dy)*.582,z+.248,ink,0,0,angle);
    const corner={PU1:[1,-1],U8:[1,1],U4:[1,1],PQ9:[1,-1],PQ17:[1,1],PQ16:[-1,1]}[id];
    if(corner)rod(.149,.021,0x777976,dx*.398*corner[0],dy*.37*corner[1],z+.232,14);
  } else if(id==='XL2'||/^P?L/.test(id)){
    const large=id==='XL2',marked=large||['L7','PL10'].includes(id);
    const z=large?7.57:2.38;
    twoPads(w,h,.226);
    box(w*.899,h*.887,z*.68,0x333333,0,0,.23,.16);
    box(w*.926,h*.941,z,paint(marked?0x9f9d97:0x4c4e4f,.69,.17),0,0,.476,w*.103);
    if(marked)print(large?'121':'1R0',w*.622,h*.414,z+.5,0x514f50);
    else box(w*.605,h*.082,.028,0x212121,0,-h*.281,z+.48);
  } else {
    // Resistores, cerâmicos e diodos com terminações estanhadas.
    const vert=h>w,L=Math.max(w,h),B=Math.min(w,h);
    const ceramicBody=/^P?C/.test(id)||['XSM1','XSM4','XSM6'].includes(id);
    const diode=/^P?D/.test(id);
    const m=ceramicBody?ceramic:black;
    const dz=Math.min(diode?2.1:1.57,B*(diode?.51:ceramicBody?.69:.33));
    const line=vert?pi/2:0,base=.175;
    if(id==='D6'){
      pad(0,h*.358,w*.837,h*.252);
      for(const s of [-1,1])pad(s*w*.21,-h*.368,w*.36,h*.225);
    }else twoPads(w,h,.255);
    box(L*(diode?.677:.79),B*.877,dz,m,0,0,base,Math.min(.139,B*.09),line);
    if(!diode)for(const sign of [-1,1]){
      const d=sign*L*.338;
      box(L*.152,B*.906,dz+.065,metal,vert?0:d,vert?d:0,base-.022,.06,line);
    }
    const markings={D6:'10T100',D11:'DX',D9:'A7',D1:'A7',R4:'2002',R20:'R470',R72:'105',
      R73:'105',R1:'R30',R37:'2613',R38:'2613',PR22:'R060',PR78:'R060',PD108:'F09',PD16:'CA'};
    if(markings[id])print(markings[id],L*.474,B*.516,dz+base+.014,ink,0,0,line);
  }
  // Os filetes de cola são apenas aproximações dos contornos da foto 1.
  // Permanecem junto ao corpo da peça para não ocultar trilhas na placa.
  if(p.face==='F'){
    const glue=paint(0xe6d8a4,.36);
    if(id==='XC3'||id==='XC4'){
      bead(0,-4.96,1.21,5.66,2.5,1.02,glue);
      bead(2.18,-5.87,1.0,3.8,1.9,.84,glue);
      bead(4.85,-2,1.32,1.83,3.81,1.3,glue);
    } else if(id==='XC6'){
      bead(0,.68,.96,4.7,4.68,.88,glue);
      bead(1.76,1.56,1.48,2.73,3.13,1.66,glue);
    } else if(id==='XL2'){
      for(const s of [-1,1]){
        bead(0,s*6.15,1.15,6.9,1.66,1.14,glue);
        bead(s*5.54,s*5.42,1.43,1.81,2.55,1.65,glue);
      }
    } else if(id==='C17'){
      bead(-.64,-.36,.92,5.54,3.73,.88,glue);
      bead(.27,-1.82,1.72,4.39,1.62,1.64,glue);
    } else if(id==='XF1'||id==='MOV1'){
      bead(0,1.65,1.01,w*.55,2.52,.91,glue);
    } else if(id==='XC5'){
      for(const s of [-1,1])bead(s*2.78,0,1.25,1.73,7.25,1.22,glue);
    }
  }
  return g;
}
