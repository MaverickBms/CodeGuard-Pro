(() => {
  "use strict";
  const canvas = document.getElementById("lost-kingdom-canvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const saveUrl = canvas.dataset.saveUrl || window.location.pathname + "guardar/";
  const csrf = document.querySelector("[name=csrfmiddlewaretoken]")?.value || "";
  const initial = JSON.parse(document.getElementById("lost-kingdom-state")?.textContent || "{}");
  const state = {
    x: clamp(initial.x ?? 130, 28, 1500), y: clamp(initial.y ?? 300, 28, 820),
    hp: clamp(initial.hp ?? 100, 0, 100), xp: clamp(initial.xp ?? 0, 0, 100000),
    level: clamp(initial.level ?? 1, 1, 99), talkedAda: Boolean(initial.talkedAda),
    talkedElyra: Boolean(initial.talkedElyra), runes: clamp(initial.runes ?? 0, 0, 3),
    lastSaved: 0
  };
  const world = { width: 1600, height: 900 };
  const keys = new Set();
  const obstacles = [
    {x:300,y:140,w:110,h:100},{x:690,y:110,w:100,h:120},{x:1080,y:170,w:150,h:100},
    {x:250,y:590,w:130,h:90},{x:840,y:610,w:160,h:100},{x:1320,y:560,w:110,h:130}
  ];
  const npcs = [
    {id:"ada",name:"Mentora Ada",x:490,y:340,color:"#b86bdb"},
    {id:"elyra",name:"Cronista Elyra",x:1130,y:410,color:"#e3c46c"}
  ];
  const runes = [{x:890,y:390,found:state.runes>0}];
  let camera={x:0,y:0},dialogueOpen=false,saveTimer=null,lastFrame=0;
  const $ = id => document.getElementById(id);
  function clamp(v,min,max){return Math.max(min,Math.min(max,Number(v)||0));}
  function roundedRect(x,y,w,h,r,color){ctx.fillStyle=color;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill();}
  function collides(x,y){
    if(x<22||y<22||x>world.width-22||y>world.height-22)return true;
    return obstacles.some(o=>x+10>o.x&&x-10<o.x+o.w&&y+10>o.y&&y-10<o.y+o.h);
  }
  function drawTree(x,y){
    ctx.fillStyle="#4c352c";ctx.fillRect(x-5,y+8,10,24);
    ctx.fillStyle="#1d6048";ctx.beginPath();ctx.arc(x,y,24,0,Math.PI*2);ctx.fill();
    ctx.fillStyle="#32815a";ctx.beginPath();ctx.arc(x-7,y-8,13,0,Math.PI*2);ctx.fill();
    ctx.fillStyle="#6da86a";ctx.fillRect(x-11,y-15,5,4);
  }
  function drawWorld(){
    ctx.fillStyle="#6d9c62";ctx.fillRect(0,0,canvas.width,canvas.height);
    for(let y=0;y<world.height;y+=48)for(let x=0;x<world.width;x+=48){
      const sx=x-camera.x,sy=y-camera.y;if(sx<-48||sy<-48||sx>canvas.width||sy>canvas.height)continue;
      ctx.fillStyle=((x/48+y/48)%3===0)?"#75a66a":"#709e63";ctx.fillRect(sx,sy,47,47);
      if((x*7+y*11)%13===0){ctx.fillStyle="#a9c47a";ctx.fillRect(sx+12,sy+15,3,3);}
    }
    // Camino de piedra y plaza
    ctx.fillStyle="#b6a27c";ctx.fillRect(0-camera.x,265-camera.y,world.width,100);
    ctx.fillStyle="#c7b58e";ctx.fillRect(0-camera.x,274-camera.y,world.width,82);
    ctx.fillStyle="#b8a47f";ctx.fillRect(410-camera.x,0-camera.y,120,world.height);
    ctx.fillStyle="#c9b78f";ctx.fillRect(422-camera.x,0-camera.y,96,world.height);
    // Agua
    ctx.fillStyle="#4e91a0";ctx.fillRect(720-camera.x,0-camera.y,145,900);
    ctx.fillStyle="#75bac0";for(let y=20;y<900;y+=48)ctx.fillRect(735-camera.x,y-camera.y,22,3);
    // Puente
    ctx.fillStyle="#8d6548";ctx.fillRect(730-camera.x,300-camera.y,125,34);
    ctx.fillStyle="#c19360";for(let x=735;x<850;x+=18)ctx.fillRect(x-camera.x,304-camera.y,4,26);
    // Casas
    drawHouse(145,170,"#b65f4f");drawHouse(1010,170,"#7e698d");drawHouse(120,690,"#a8794c");
    // Árboles
    [[60,80],[210,80],[580,95],[630,190],[940,90],[1450,100],[1510,400],[100,480],[560,500],[700,760],[1110,700],[1450,760],[390,790],[1300,80]].forEach(([x,y])=>drawTree(x-camera.x,y-camera.y));
    // Obstáculos visibles
    obstacles.forEach(o=>{ctx.fillStyle="#65725b";ctx.fillRect(o.x-camera.x,o.y-camera.y,o.w,o.h);ctx.fillStyle="#89936d";ctx.fillRect(o.x-camera.x+8,o.y-camera.y+8,o.w-16,o.h-16);});
    npcs.forEach(n=>drawNPC(n));
    if(!runes[0].found)drawRune(runes[0].x-camera.x,runes[0].y-camera.y);
    drawPlayer();
  }
  function drawHouse(x,y,roof){
    const sx=x-camera.x,sy=y-camera.y;
    ctx.fillStyle="#d5c5a0";ctx.fillRect(sx,sy+24,115,82);
    ctx.fillStyle=roof;ctx.beginPath();ctx.moveTo(sx-10,sy+28);ctx.lineTo(sx+57,sy-20);ctx.lineTo(sx+125,sy+28);ctx.closePath();ctx.fill();
    ctx.fillStyle="#523b32";ctx.fillRect(sx+45,sy+62,26,44);
    ctx.fillStyle="#e8d18a";ctx.fillRect(sx+12,sy+48,20,18);ctx.fillRect(sx+82,sy+48,20,18);
  }
  function drawNPC(n){
    const x=n.x-camera.x,y=n.y-camera.y;
    ctx.fillStyle="#263d32";ctx.fillRect(x-9,y+8,18,16);
    ctx.fillStyle=n.color;ctx.fillRect(x-10,y-8,20,19);
    ctx.fillStyle="#edc39a";ctx.fillRect(x-8,y-24,16,16);
    ctx.fillStyle="#46332d";ctx.fillRect(x-8,y-27,16,7);
    ctx.fillStyle="#fff";ctx.font="bold 12px sans-serif";ctx.textAlign="center";ctx.fillText(n.name,x,y-35);
  }
  function drawRune(x,y){
    ctx.save();ctx.translate(x,y);ctx.rotate(Math.PI/4);ctx.fillStyle="#7ce7f1";ctx.fillRect(-9,-9,18,18);ctx.fillStyle="#eaffff";ctx.fillRect(-4,-4,8,8);ctx.restore();
    ctx.fillStyle="#f7f4c6";ctx.font="bold 11px sans-serif";ctx.textAlign="center";ctx.fillText("E",x,y-18);
  }
  function drawPlayer(){
    const x=state.x-camera.x,y=state.y-camera.y;
    ctx.fillStyle="rgba(20,35,28,.25)";ctx.beginPath();ctx.ellipse(x,y+15,13,5,0,0,Math.PI*2);ctx.fill();
    ctx.fillStyle="#283c66";ctx.fillRect(x-9,y-2,18,21);
    ctx.fillStyle="#d7ad82";ctx.fillRect(x-7,y-19,14,15);
    ctx.fillStyle="#563d2e";ctx.fillRect(x-8,y-22,16,6);
    ctx.fillStyle="#d5dbe7";ctx.fillRect(x-10,y+1,20,4);
    ctx.fillStyle="#fff";ctx.fillRect(x-4,y-13,2,2);ctx.fillRect(x+3,y-13,2,2);
  }
  function nearestTarget(){
    const targets=npcs.map(n=>({...n,d:Math.hypot(n.x-state.x,n.y-state.y)}));
    if(!runes[0].found)targets.push({id:"rune",name:"Fragmento de runa",x:runes[0].x,y:runes[0].y,d:Math.hypot(runes[0].x-state.x,runes[0].y-state.y)});
    return targets.sort((a,b)=>a.d-b.d)[0];
  }
  function interact(){
    const target=nearestTarget();if(!target||target.d>58){showHint("No hay nada cerca para interactuar.");return;}
    if(target.id==="ada"){
      state.talkedAda=true;
      showDialogue("Mentora Ada","Las rutas antiguas han dejado de responder. Observa antes de actuar, viajero. Encuentra el fragmento de runa al otro lado del puente y tráelo a la biblioteca.");
      $("lk-objective").textContent=state.runes?"Regresa con Ada y comparte el fragmento.":"Busca el fragmento brillante al este del puente.";
    }else if(target.id==="elyra"){
      state.talkedElyra=true;
      showDialogue("Cronista Elyra","El Código Primordial no es un hechizo: es el tejido de reglas que mantiene unido este mundo. La Chispa aparece cuando alguien comprende y comparte una verdad.");
    }else if(target.id==="rune"){
      runes[0].found=true;state.runes=1;state.xp=Math.min(100000,state.xp+25);
      showDialogue("Fragmento recuperado","La runa vibra en tu mano. No has dominado el Código, pero has encontrado una pista. Regresa con Ada.");
      $("lk-objective").textContent="Regresa con Ada y comparte el fragmento.";
      updateHUD();scheduleSave();
    }
  }
  function showDialogue(name,message){dialogueOpen=true;$("lk-dialogue-name").textContent=name;$("lk-dialogue-text").textContent=message;$("lk-dialogue").hidden=false;}
  function closeDialogue(){$("lk-dialogue").hidden=true;dialogueOpen=false;}
  function showHint(message){$("lk-hint").textContent=message;window.setTimeout(()=>$("lk-hint").textContent="WASD / Flechas para moverte · E para interactuar",2200);}
  function updateHUD(){
    $("lk-health-bar").style.width=state.hp+"%";$("lk-health-value").textContent=state.hp+"/100";
    $("lk-xp-bar").style.width=(state.xp%100)+"%";$("lk-xp-value").textContent=(state.xp%100)+"/100";
    $("lk-player-level").textContent="Nivel "+state.level+" · Explorador";
    $("lk-stat-level").textContent=state.level;$("lk-stat-xp").textContent=state.xp;$("lk-stat-health").textContent=state.hp;$("lk-stat-runes").textContent=state.runes;
    const done=(state.talkedAda?1:0)+(state.runes?1:0);
    $("lk-quest-label").textContent=done+" de 2 objetivos";$("lk-quest-bar").style.width=(done/2*100)+"%";
    if(state.talkedAda&&state.runes){$("lk-objective").textContent="Has encontrado la primera pista. La aventura continúa.";}
  }
  function getPayload(){return {version:1,x:Math.round(state.x),y:Math.round(state.y),hp:state.hp,xp:state.xp,level:state.level,talkedAda:state.talkedAda,talkedElyra:state.talkedElyra,runes:state.runes};}
  async function save(){
    $("lk-save-status").textContent="Guardando…";
    try{
      const response=await fetch(saveUrl,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRFToken":csrf},body:JSON.stringify(getPayload())});
      if(!response.ok)throw new Error("HTTP "+response.status);
      $("lk-save-status").textContent="Partida guardada · "+new Date().toLocaleTimeString();
      state.lastSaved=Date.now();
    }catch(error){$("lk-save-status").textContent="No se pudo guardar. Comprueba el servidor local.";}
  }
  function scheduleSave(){window.clearTimeout(saveTimer);saveTimer=window.setTimeout(save,900);}
  function update(delta){
    if(dialogueOpen)return;
    let dx=0,dy=0;if(keys.has("ArrowLeft")||keys.has("a"))dx--;if(keys.has("ArrowRight")||keys.has("d"))dx++;if(keys.has("ArrowUp")||keys.has("w"))dy--;if(keys.has("ArrowDown")||keys.has("s"))dy++;
    if(!dx&&!dy)return;
    const length=Math.hypot(dx,dy)||1;dx=dx/length*delta*.19;dy=dy/length*delta*.19;
    const nx=state.x+dx,ny=state.y+dy;
    if(!collides(nx,state.y))state.x=nx;if(!collides(state.x,ny))state.y=ny;
    camera.x=clamp(state.x-canvas.width/2,0,world.width-canvas.width);camera.y=clamp(state.y-canvas.height/2,0,world.height-canvas.height);
    if(Date.now()-state.lastSaved>5000)scheduleSave();
  }
  function frame(timestamp){const delta=Math.min(32,timestamp-lastFrame||16);lastFrame=timestamp;update(delta);drawWorld();requestAnimationFrame(frame);}
  window.addEventListener("keydown",event=>{
    const key=event.key.length===1?event.key.toLowerCase():event.key;
    if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"," "].includes(key))event.preventDefault();
    if(key==="e"&&!event.repeat){if(dialogueOpen)closeDialogue();else interact();return;}
    if(key==="Escape"&&dialogueOpen){closeDialogue();return;}keys.add(key);
  });
  window.addEventListener("keyup",event=>keys.delete(event.key.length===1?event.key.toLowerCase():event.key));
  window.addEventListener("blur",()=>keys.clear());
  $("lk-dialogue-close").addEventListener("click",closeDialogue);
  $("lk-save").addEventListener("click",save);
  $("lk-help").addEventListener("click",()=>showDialogue("Controles","Muévete con WASD o las flechas. Acércate a un personaje u objeto y pulsa E para interactuar. Pulsa Escape para cerrar un diálogo. La partida se guarda automáticamente."));
  document.querySelectorAll(".lk-tabs button").forEach(button=>button.addEventListener("click",()=>{
    document.querySelectorAll(".lk-tabs button").forEach(b=>b.classList.toggle("active",b===button));
    document.querySelectorAll(".lk-panel-content").forEach(panel=>panel.hidden=panel.id!=="lk-panel-"+button.dataset.panel);
  }));
  updateHUD();camera.x=clamp(state.x-canvas.width/2,0,world.width-canvas.width);camera.y=clamp(state.y-canvas.height/2,0,world.height-canvas.height);
  requestAnimationFrame(frame);
  window.addEventListener("beforeunload",()=>{if(Date.now()-state.lastSaved>1500)save();});
})();
