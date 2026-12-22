/* LinuxKoronos browser desktop preview; it does not replace the Linux host kernel. */
(() => {
  "use strict";
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const profileKey = "linuxkoronos.desktop.profile";
  const sizeKey = "linuxkoronos.desktop.iconSize";
  const wallpaperKey = "linuxkoronos.desktop.wallpaper";
  const clickIntervalKey = "linuxkoronos.desktop.doubleClickMs";
  function clickInterval() {
    const value = Number(localStorage.getItem(clickIntervalKey));
    return Number.isFinite(value) && value >= 150 && value <= 1000 ? value : 280;
  }
  const clickDistanceKey = "linuxkoronos.desktop.doubleClickDistancePx";
  function clickDistance() {
    const value = Number(localStorage.getItem(clickDistanceKey));
    return Number.isFinite(value) && value >= 2 && value <= 16 ? value : 6;
  }
  const labels = {chimera:"ChimeraIIOS",octavian:"OctavianOS",aurora:"Aurora",koronos:"Koronos",nova:"Nova",mobile:"Mobile OS"};
  const sizes = {large:92,medium:56,small:32};
  let iconSize = Number(localStorage.getItem(sizeKey)) || sizes.medium;
  let selected = null;
  let clickTimer = null;
  let clickCount = 0;
  let lastClickPoint = null;
  let zIndex = 10;

  function setProfile(id) {
    if (!Object.prototype.hasOwnProperty.call(labels,id)) id = "koronos";
    document.documentElement.dataset.profile = id;
    $("#profile").value = id;
    $("#brandName").textContent = labels[id];
    localStorage.setItem(profileKey,id);
  }

  function setIconSize(value) {
    iconSize = Math.max(24,Math.min(112,Number(value)||sizes.medium));
    document.documentElement.style.setProperty("--icon-size",iconSize+"px");
    localStorage.setItem(sizeKey,String(iconSize));
  }

  function setWallpaper(name) {
    const allowed = ["aurora","marine","glass","night"];
    if (!allowed.includes(name)) name = "aurora";
    document.documentElement.dataset.wallpaper = name;
    $("#wallpaper").value = name;
    localStorage.setItem(wallpaperKey,name);
  }

  function showProperties(node) {
    const app = node.dataset.app || "shortcut";
    const name = $(".shortcut-name",node)?.textContent || app;
    openWindow(name+" — Properties", "<p><strong>Shortcut:</strong> "+name+"</p><p><strong>Target:</strong> <code>"+app+"</code></p><p>Triple-click opens this properties view. This is a browser desktop preview.</p>");
  }

  function openWindow(title, body) {
    const win = document.createElement("section");
    win.className = "window";
    win.style.zIndex = String(++zIndex);
    const head = document.createElement("header");
    const label = document.createElement("span");
    label.textContent = title;
    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "×";
    close.setAttribute("aria-label","Close window");
    close.addEventListener("click",()=>{win.remove();refreshRunning();});
    head.append(label,close);
    const content = document.createElement("div");
    content.className = "body";
    content.innerHTML = body;
    win.append(head,content);
    $("#windows").append(win);
    win.addEventListener("pointerdown",()=>{win.style.zIndex=String(++zIndex);});
    enableWindowMove(win, head);
    refreshRunning();
  }

  // Drag a window by its title bar. Buttons remain clickable and movement is
  // clamped so at least 120px of the title bar stays reachable on screen.
  function enableWindowMove(win, handle) {
    let drag = null;
    handle.style.cursor = "grab";
    handle.addEventListener("pointerdown", event => {
      if (event.button !== 0 || event.target.closest("button")) return;
      const rect = win.getBoundingClientRect();
      const parent = $("#windows").getBoundingClientRect();
      drag = {
        pointerId: event.pointerId,
        x: event.clientX,
        y: event.clientY,
        left: rect.left - parent.left,
        top: rect.top - parent.top,
        parentWidth: parent.width,
        parentHeight: parent.height
      };
      handle.setPointerCapture(event.pointerId);
      handle.style.cursor = "grabbing";
      win.style.zIndex = String(++zIndex);
    });
    handle.addEventListener("pointermove", event => {
      if (!drag || event.pointerId !== drag.pointerId) return;
      const maxLeft = Math.max(0, drag.parentWidth - 120);
      const maxTop = Math.max(0, drag.parentHeight - 36);
      const left = Math.min(maxLeft, Math.max(0, drag.left + event.clientX - drag.x));
      const top = Math.min(maxTop, Math.max(0, drag.top + event.clientY - drag.y));
      win.style.left = left + "px";
      win.style.top = top + "px";
    });
    const stop = event => {
      if (!drag || event.pointerId !== drag.pointerId) return;
      drag = null;
      handle.style.cursor = "grab";
    };
    handle.addEventListener("pointerup", stop);
    handle.addEventListener("pointercancel", stop);
    handle.addEventListener("lostpointercapture", () => { drag = null; handle.style.cursor = "grab"; });
  }

  function openApp(id) {
    const title = id === "voiceconnect" ? "VoiceConnect" : id.charAt(0).toUpperCase()+id.slice(1);
    const descriptions = {
      files:"File manager preview. File operations are not connected to the host filesystem.",
      terminal:"Terminal preview. This browser shell does not execute host commands.",
      voiceconnect:"VoiceConnect launcher preview. Install the separate VoiceConnect client to place real peer-to-peer calls.",
      browser:"Browser application placeholder.",
      settings:"Desktop profile, icon view, opacity and taskbar controls are available in the toolbar.",
      system:"System metrics are not connected to the Linux host in this browser preview.",
      help:"LinuxKoronos is currently a Linux-hosted process adapter, not a freestanding Koronos desktop kernel."
    };
    openWindow(title,"<p>"+(descriptions[id]||"Application preview")+"</p><p><strong>Mode:</strong> browser preview</p>");
  }

  function refreshRunning() {
    const host=$("#running");
    host.replaceChildren();
    $$(".window").forEach(win=>{
      const button=document.createElement("button");
      button.textContent=win.querySelector("header span")?.textContent||"Window";
      button.addEventListener("click",()=>{win.style.zIndex=String(++zIndex);});
      host.append(button);
    });
  }

  function selectShortcut(node) {
    $$(".shortcut").forEach(item=>item.classList.toggle("selected",item===node));
    selected=node;
  }

  function wireShortcuts() {
    const shortcuts = $$('.shortcut');
    const desktopShortcuts = $$('.shortcut',$('#icons'));
    shortcuts.forEach(node=>{
      node.addEventListener("click",event=>{
        event.stopPropagation();
        const point = {x:event.clientX,y:event.clientY};
        if(lastClickPoint && Math.hypot(point.x-lastClickPoint.x,point.y-lastClickPoint.y)>clickDistance()) clickCount=0;
        lastClickPoint=point;
        clickCount++;
        if(clickTimer) clearTimeout(clickTimer);
        if(clickCount>=3){
          clickCount=0;clickTimer=null;lastClickPoint=null;selectShortcut(node);showProperties(node);return;
        }
        clickTimer=setTimeout(()=>{
          if(clickCount===1) selectShortcut(node);
          else if(clickCount===2){selectShortcut(node);openApp(node.dataset.app);}
          clickCount=0;clickTimer=null;
        },clickInterval());
      });
      node.addEventListener("dblclick",event=>event.preventDefault());
      node.addEventListener("contextmenu",event=>{
        event.preventDefault();selectShortcut(node);
        const menu=$("#contextMenu");menu.hidden=false;menu.style.left=Math.min(event.clientX,innerWidth-190)+"px";menu.style.top=Math.min(event.clientY,innerHeight-190)+"px";
      });
      node.addEventListener("dragstart",event=>event.dataTransfer.setData("text/plain",node.dataset.app));
      node.addEventListener("dragover",event=>event.preventDefault());
      node.addEventListener("drop",event=>{
        event.preventDefault();
        const moving=$(".shortcut[data-app='"+event.dataTransfer.getData("text/plain")+"']");
        if(moving&&moving!==node) node.before(moving);
      });
    });
    $("#icons").addEventListener("wheel",event=>{
      if(!event.ctrlKey)return;
      event.preventDefault();setIconSize(iconSize+(event.deltaY<0?8:-8));
    },{passive:false});
    $("#desktop").addEventListener("click",event=>{
      if(event.target===$("#desktop")){$$(".shortcut").forEach(n=>n.classList.remove("selected"));selected=null;}
    });
    return desktopShortcuts.length;
  }

  function wire() {
    $("#profile").addEventListener("change",event=>setProfile(event.target.value));
    $("#wallpaper").addEventListener("change",event=>setWallpaper(event.target.value));
    $("#large").addEventListener("click",()=>setIconSize(sizes.large));
    $("#medium").addEventListener("click",()=>setIconSize(sizes.medium));
    $("#small").addEventListener("click",()=>setIconSize(sizes.small));
    $("#taskbarPosition").addEventListener("click",()=>$("#taskbar").classList.toggle("vertical"));
    $("#rtl").addEventListener("click",()=>{document.documentElement.dir=document.documentElement.dir==="rtl"?"ltr":"rtl";});
    $("#opacity").addEventListener("input",event=>document.documentElement.style.setProperty("--taskbar-opacity",String(Number(event.target.value)/100)));
    $("#start").addEventListener("click",()=>openWindow("Start menu","<p>Choose an application from the desktop shortcuts.</p>"));
    $("#contextMenu").addEventListener("click",event=>{
      const action=event.target.dataset.action;
      if(!action)return;
      if(action==="open"&&selected)openApp(selected.dataset.app);
      if(action==="properties"&&selected)showProperties(selected);
      if(sizes[action])setIconSize(sizes[action]);
      $("#contextMenu").hidden=true;
    });
    document.addEventListener("click",event=>{
      if(!event.target.closest("#contextMenu")&&!event.target.closest(".shortcut"))$("#contextMenu").hidden=true;
    });
    document.addEventListener("keydown",event=>{
      if(event.ctrlKey&&event.shiftKey&&["1","2","3"].includes(event.key)){
        event.preventDefault();setIconSize(sizes[{1:"large",2:"medium",3:"small"}[event.key]]);
      }
      if(event.key==="Escape")$("#contextMenu").hidden=true;
      if(event.ctrlKey && (event.key==="+" || event.key==="=" || event.key==="-")){
        event.preventDefault();
        setIconSize(iconSize + (event.key==="-" ? -8 : 8));
      }
      if(event.key==="Enter"&&selected&&document.activeElement===document.body)openApp(selected.dataset.app);
    });
  }

  function clock() {
    const now=new Date();
    $("#clock").textContent=now.toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"});
    $("#date").textContent=now.toLocaleDateString();
  }

  setProfile(localStorage.getItem(profileKey)||"koronos");
  setWallpaper(localStorage.getItem(wallpaperKey)||"aurora");
  setIconSize(iconSize);
  wireShortcuts();
  wire();
  clock();setInterval(clock,15000);
})();
