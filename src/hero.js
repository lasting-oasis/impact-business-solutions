/* Hero: a halftone field in 3D. A ball drops, and the dots ripple out from where it lands.
   When the search has an answer, the camera swings overhead and the dots draw that area's icon. */
(function(){
  var holder=document.getElementById('field');
  var THREE=window.THREE;
  if(!holder||!THREE){return;}
  var calm=!!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var canvas=document.createElement('canvas');
  var renderer;
  try{renderer=new THREE.WebGLRenderer({canvas:canvas,antialias:true,alpha:true});}catch(e){return;}
  renderer.setClearColor(0x000000,0);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
  canvas.setAttribute('aria-hidden','true');
  holder.insertBefore(canvas,holder.firstChild);

  var FOV=38,CAM_Y=4.2,CAM_Z=9,PITCH=24*Math.PI/180;
  var SIN=Math.sin(PITCH),COS=Math.cos(PITCH),TAN=Math.tan(FOV*Math.PI/360);
  var Z_NEAR=5.6,Z_FAR=-17,WAVE=5.2,BALL=0.62;
  /* The overhead view, centred on the picture. DETAIL pulls the camera back and spreads the picture over more dots:
     at 1.7 an icon spans about 28 dots across instead of 16, so it reads as a sharper image. */
  var DETAIL=1.7,TOP_Y=13.65*DETAIL,TOP_Z=-3.6,topFade=-9.5;
  var picS=8.2,camTopZ=TOP_Z;    /* picture size on the ground and where the overhead camera sits; set per screen shape */
  var scene=new THREE.Scene();
  var camera=new THREE.PerspectiveCamera(FOV,2,0.1,120);
  scene.add(new THREE.AmbientLight(0xffffff,0.7));
  var sun=new THREE.DirectionalLight(0xffffff,0.95);
  sun.position.set(-5,9,7);
  scene.add(sun);

  /* Dots are discs turned to face the camera, so each one stays a clean circle. */
  var disc=new THREE.CircleGeometry(1,24);
  var dotMat=new THREE.MeshBasicMaterial({color:0xffffff});
  var PEN=new THREE.Color(0x1838B4);
  var dots=null,base=null,count=0,gap=0.5,aspect=2;
  var picKey=null,picA=null,picB=null,picK=1,mixT=0,mixGoal=0;

  /* Pictures, drawn on a 48 by 48 grid: f fills, c cuts out, s strokes. */
  var PICS={
    'website':[['f','M7 6h34a4 4 0 0 1 4 4v28a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V10a4 4 0 0 1 4-4z'],['c','M9 19h30v17H9z'],['f','M13 23h9v9h-9z'],['f','M26 23h9v4h-9z']],
    'brand-and-print':[['f','M7 9h34a4 4 0 0 1 4 4v22a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V13a4 4 0 0 1 4-4z'],['c','M9 15h30v18H9z'],['f','M24 24a6 6 0 1 1-12 0 6 6 0 0 1 12 0z'],['f','M28 21h8v6h-8z']],
    'local-visibility':[['f','M24 46c10-11 16-19 16-26a16 16 0 0 0-32 0c0 7 6 15 16 26z'],['c','M30 20a6 6 0 1 1-12 0 6 6 0 0 1 12 0z']],
    'sales':[['f','M5 5h19l20 20-18 18L5 22z'],['c','M19 15a4 4 0 1 1-8 0 4 4 0 0 1 8 0z']],
    'operations':[['f','M8 9h32v36H8z'],['c','M13 16h22v24H13z'],['f','M17 3h14v10H17z'],['s','M18 28l5 5 8-10',5]],
    'books':[['f','M9 4h27a4 4 0 0 1 4 4v37H14a5 5 0 0 1-5-5z'],['c','M16 12h17v7H16z'],['c','M15 35h20v4H15z']],
    'automation':[['f','M30 1 6 28h14l-4 19 26-30H28z']],
    'ai-systems':[['f','M20 2c2 12 7 17 19 19-12 2-17 7-19 19-2-12-7-17-19-19 12-2 17-7 19-19z'],['f','M38 28c1.2 5.6 3.4 7.8 9 9-5.6 1.2-7.8 3.4-9 9-1.2-5.6-3.4-7.8-9-9 5.6-1.2 7.8-3.4 9-9z']],
    'monthly':[['f','M5 9h38v36H5z'],['c','M10 20h28v20H10z'],['f','M13 3h5v10h-5z'],['f','M30 3h5v10h-5z'],['f','M25 28h9v8h-9z']]
  };
  var masks={},MASK=96;
  function mask(key){
    if(masks[key]!==undefined){return masks[key];}
    var out=null;
    try{
      var c=document.createElement('canvas');c.width=MASK;c.height=MASK;
      var x=c.getContext('2d');
      x.scale(MASK/48,MASK/48);x.lineCap='round';x.lineJoin='round';
      PICS[key].forEach(function(op){
        var p=new Path2D(op[1]);
        x.globalCompositeOperation=op[0]==='c'?'destination-out':'source-over';
        if(op[0]==='s'){x.lineWidth=op[2];x.stroke(p);}else{x.fill(p);}
      });
      var d=x.getImageData(0,0,MASK,MASK).data;
      out=new Float32Array(MASK*MASK);
      for(var i=0;i<MASK*MASK;i++){out[i]=d[i*4+3]/255;}
    }catch(e){out=null;}
    masks[key]=out;
    return out;
  }
  /* How much of each dot the picture covers, from 0 to 1. */
  function fill(arr,key){
    var m=key?mask(key):null;
    for(var i=0;i<count;i++){
      var v=0;
      if(m){
        var u=(base[i*2]+picS/2)/picS,w=(base[i*2+1]-(TOP_Z-picS/2))/picS;
        if(u>0&&u<1&&w>0&&w<1){
          var cx=Math.floor(u*MASK),cy=Math.floor(w*MASK),sum=0;
          for(var dy=-2;dy<=2;dy+=2){
            for(var dx=-2;dx<=2;dx+=2){
              var px=cx+dx,py=cy+dy;
              if(px>=0&&px<MASK&&py>=0&&py<MASK){sum+=m[py*MASK+px];}
            }
          }
          v=sum/9;
        }
      }
      arr[i]=v;
    }
  }

  function halfWidth(g){return (g*COS+CAM_Y*SIN)*TAN*aspect;}

  function layout(){
    var sp=0.5,pts=[];
    /* On a wide screen the field often runs below the fold, so the picture is smaller and sits higher. */
    var wide=aspect>2.4;
    picS=(wide?6.9:8.2)*DETAIL;camTopZ=TOP_Z+(wide?0.9*DETAIL:0);
    var topHalf=TOP_Y*TAN*aspect*1.12+0.6,topFar=TOP_Z-TOP_Y*TAN*1.2,topNear=TOP_Z+TOP_Y*TAN*1.2+3;
    topFade=topFar;
    for(var tries=0;tries<7;tries++){
      pts=[];
      var row=0;
      for(var z=Z_NEAR;z>=Z_FAR;z-=sp*0.866,row++){
        var half=halfWidth(CAM_Z-z);
        if(z<=topNear&&z>=topFar&&topHalf>half){half=topHalf;}
        var n=Math.ceil((half+sp)/sp),off=(row%2)*sp/2;
        for(var i=-n;i<=n;i++){pts.push(i*sp+off,z);}
      }
      if(pts.length/2<=6400){break;}
      sp*=1.15;
    }
    gap=sp;count=pts.length/2;base=new Float32Array(pts);
    if(dots){scene.remove(dots);if(dots.dispose){dots.dispose();}}
    dots=new THREE.InstancedMesh(disc,dotMat,count);
    dots.frustumCulled=false;
    var m=dots.instanceMatrix.array;
    for(var k=0;k<count;k++){m[k*16+15]=1;}
    dots.setColorAt(0,new THREE.Color(0,0,0));
    scene.add(dots);
    picA=new Float32Array(count);picB=new Float32Array(count);picK=1;
    fill(picB,picKey);
  }

  var ball=new THREE.Mesh(new THREE.SphereGeometry(BALL,40,28),new THREE.MeshPhongMaterial({color:0x1838B4,specular:0xffffff,shininess:70}));
  var shadow=new THREE.Mesh(new THREE.CircleGeometry(1,32),new THREE.MeshBasicMaterial({color:0x000000,transparent:true,opacity:0.2,depthWrite:false}));
  shadow.rotation.x=-Math.PI/2;
  shadow.position.y=0.02;
  ball.visible=false;shadow.visible=false;
  scene.add(shadow);scene.add(ball);

  var clock=0,imps=[],drop=null,nextDrop=0.4;
  function addImpact(x,z,amp){
    imps.push({x:x,z:z,t:clock,amp:amp});
    if(imps.length>7){imps.shift();}
  }
  function startDrop(x,z){drop={x:x,z:z,t:clock,hit:0};nextDrop=clock+3.8;}
  function randomSpot(){
    var g=6.5+Math.random()*6;
    return {x:(Math.random()*2-1)*halfWidth(g)*0.6,z:CAM_Z-g};
  }

  /* The camera swings from its low angle to straight overhead as a picture comes in. */
  function ease(){return mixT*mixT*(3-2*mixT);}
  function pose(){
    var e=ease();
    camera.position.set(0,CAM_Y+(TOP_Y-CAM_Y)*e,CAM_Z+(camTopZ-CAM_Z)*e);
    camera.rotation.x=-(PITCH+(Math.PI/2-PITCH)*e);
  }

  /* Size, lift and tint every dot from the ripples passing through it and the picture it belongs to. */
  function wave(){
    var arr=dots.instanceMatrix.array,col=dots.instanceColor.array;
    var r0=gap*0.27,top=gap*0.5,e=ease();
    var pitch=PITCH+(Math.PI/2-PITCH)*e,cp=Math.cos(pitch),sn=Math.sin(pitch);
    for(var i=0;i<count;i++){
      var x=base[i*2],z=base[i*2+1];
      var h=0.05*Math.sin(x*0.55+clock*0.9)*Math.sin(z*0.45-clock*0.7);
      for(var k=0;k<imps.length;k++){
        var p=imps[k],a=clock-p.t;
        if(a<0){continue;}
        var dx=x-p.x,dz=z-p.z,d=Math.sqrt(dx*dx+dz*dz);
        var u=(d-WAVE*a)/(0.9+0.2*a);
        if(u>3||u<-3){continue;}
        h+=p.amp*Math.exp(-a/1.5)*Math.exp(-u*u)*Math.cos((d-WAVE*a)*2.1);
      }
      var g=CAM_Z-z;
      var fade=g<16?1:Math.max(0,1-(g-16)/10);
      var mult=1,cov=0;
      if(e>0){
        cov=picA[i]+(picB[i]-picA[i])*picK;
        mult=1+e*(1.39*cov-0.64);
        if(z>topFade){fade+=(1-fade)*e;}
      }
      var s=r0*fade*Math.max(0.12,(1+1.25*h)*mult);
      if(s>top){s=top;}
      var o=i*16;
      arr[o]=s;arr[o+5]=s*cp;arr[o+6]=-s*sn;arr[o+9]=s*sn;arr[o+10]=s*cp;
      arr[o+12]=x;arr[o+13]=h*0.55;arr[o+14]=z;
      var c=h>0?Math.min(1,h*1.6):0,pc=cov*e;
      if(pc>c){c=pc;}
      var o3=i*3;
      col[o3]=PEN.r*c;col[o3+1]=PEN.g*c;col[o3+2]=PEN.b*c;
    }
    dots.instanceMatrix.needsUpdate=true;
    dots.instanceColor.needsUpdate=true;
  }

  var T1=0.5,T2=0.62,T3=0.4,T4=1.0,T5=0.35,H0=7,H1=1.7,H2=0.55;
  function moveBall(){
    if(!drop){ball.visible=false;shadow.visible=false;return;}
    var b=clock-drop.t,y=0,s=1,sq=0;
    if(b<T1){var u=b/T1;y=H0*(1-u*u);}
    else{
      if(drop.hit<1){drop.hit=1;addImpact(drop.x,drop.z,1);}
      var b2=b-T1;
      if(b2<T2){var v=b2/T2;y=H1*4*v*(1-v);sq=Math.max(0,1-b2/0.12);}
      else{
        if(drop.hit<2){drop.hit=2;addImpact(drop.x,drop.z,0.45);}
        var b3=b2-T2;
        if(b3<T3){var w=b3/T3;y=H2*4*w*(1-w);sq=Math.max(0,1-b3/0.1)*0.6;}
        else{
          if(drop.hit<3){drop.hit=3;addImpact(drop.x,drop.z,0.2);}
          var b4=b3-T3;
          if(b4<T4){sq=Math.max(0,1-b4/0.1)*0.35;}
          else{
            var b5=b4-T4;
            if(b5<T5){s=1-b5/T5;}
            else{drop=null;ball.visible=false;shadow.visible=false;return;}
          }
        }
      }
    }
    var sy=s*(1-0.22*sq),sx=s*(1+0.12*sq);
    ball.visible=true;shadow.visible=true;
    ball.scale.set(sx,sy,sx);
    ball.position.set(drop.x,BALL*sy+y,drop.z);
    var lift=Math.min(1,y/H0),r=BALL*s*(1.25-0.55*lift);
    shadow.scale.set(r,r,r);
    shadow.position.x=drop.x;shadow.position.z=drop.z;
    shadow.material.opacity=0.28*(1-0.8*lift)*s;
  }

  function step(){
    if(!drop&&clock>=nextDrop&&mixGoal===0){var p=randomSpot();startDrop(p.x,p.z);}
    moveBall();
    while(imps.length&&clock-imps[0].t>6){imps.shift();}
    wave();
  }

  /* Reduced motion: one still frame, either a ripple already spread or the picture already drawn. */
  var rest={x:1.2,z:-1.5};
  function drawStill(){
    clock=0;drop=null;mixT=mixGoal;picK=1;
    if(mixGoal){
      imps=[];ball.visible=false;shadow.visible=false;
    }else{
      imps=[{x:rest.x,z:rest.z,t:-1.1,amp:1}];
      ball.visible=true;shadow.visible=true;
      ball.scale.set(1,1,1);
      ball.position.set(rest.x,BALL,rest.z);
      shadow.scale.set(BALL*1.25,BALL*1.25,BALL*1.25);
      shadow.position.x=rest.x;shadow.position.z=rest.z;
      shadow.material.opacity=0.28;
    }
    pose();wave();
    renderer.render(scene,camera);
  }

  var running=false,raf=0,last=0,seen=true,home=true,live=false;
  function tick(now){
    raf=0;
    if(!running){return;}
    var dt=(now-last)/1000;
    if(!(dt>0)){dt=0.016;}
    if(dt>0.05){dt=0.05;}
    last=now;clock+=dt;
    if(mixT!==mixGoal){var dm=dt/0.95;mixT=Math.abs(mixGoal-mixT)<=dm?mixGoal:mixT+(mixGoal>mixT?dm:-dm);}
    if(picK<1){picK=Math.min(1,picK+dt/0.4);}
    pose();step();
    renderer.render(scene,camera);
    raf=requestAnimationFrame(tick);
  }
  function sync(){
    var on=!calm&&seen&&home&&!document.hidden&&live;
    if(on&&!running){running=true;last=performance.now();raf=requestAnimationFrame(tick);}
    else if(!on&&running){running=false;if(raf){cancelAnimationFrame(raf);raf=0;}}
  }

  function setPicture(key){
    key=(key&&PICS[key])?key:null;
    if(key===picKey){return;}
    picKey=key;
    if(key){
      if(dots){
        for(var i=0;i<count;i++){picA[i]+=(picB[i]-picA[i])*picK;}
        fill(picB,key);
        picK=mixT>0?0:1;
      }
      mixGoal=1;
    }else{
      mixGoal=0;nextDrop=clock+0.8;
    }
    if(calm&&live){drawStill();}
  }

  function resize(){
    var w=holder.clientWidth,h=holder.clientHeight;
    if(!w||!h){return;}
    renderer.setSize(w,h,false);
    var a=w/h;
    camera.aspect=a;
    camera.updateProjectionMatrix();
    if(!dots||Math.abs(a-aspect)/aspect>0.03){aspect=a;layout();}
    if(calm){drawStill();}
    else if(!running){pose();step();renderer.render(scene,camera);}
    if(!live){live=true;holder.classList.add('is-live');}
    sync();
  }

  var ray=new THREE.Raycaster(),ndc=new THREE.Vector2(),ground=new THREE.Plane(new THREE.Vector3(0,1,0),0),hit=new THREE.Vector3();
  function spot(ev){
    var r=canvas.getBoundingClientRect();
    if(!r.width||!r.height){return null;}
    ndc.set(((ev.clientX-r.left)/r.width)*2-1,-(((ev.clientY-r.top)/r.height)*2-1));
    camera.updateMatrixWorld();
    ray.setFromCamera(ndc,camera);
    if(!ray.ray.intersectPlane(ground,hit)){return null;}
    var g=Math.max(5.2,Math.min(19,CAM_Z-hit.z));
    return {x:hit.x,z:CAM_Z-g};
  }
  canvas.addEventListener('click',function(ev){
    var p=spot(ev);
    if(!p){return;}
    if(!calm){startDrop(p.x,p.z);}
    else if(!mixGoal){rest=p;drawStill();}
  });
  var lastHover=0;
  canvas.addEventListener('pointermove',function(ev){
    if(calm||ev.pointerType!=='mouse'){return;}
    var now=performance.now();
    if(now-lastHover<240){return;}
    lastHover=now;
    var p=spot(ev);
    if(p){addImpact(p.x,p.z,0.2);}
  });

  if(window.ResizeObserver){new ResizeObserver(resize).observe(holder);}
  else{window.addEventListener('resize',resize);}
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(es){seen=es[es.length-1].isIntersecting;sync();}).observe(holder);
  }
  document.addEventListener('visibilitychange',sync);
  document.addEventListener('ibs:view',function(e){home=e.detail==='home';sync();});
  document.addEventListener('ibs:picture',function(e){setPicture(e.detail);});
  window.__ibsHero={state:function(){return {key:picKey,mix:mixT};}};
  home=document.getElementById('home').classList.contains('is-on');
  setPicture(window.__ibsPicture||null);
  resize();
})();
