/* LinuxKoronos browser desktop preview; it does not replace the Linux host kernel. */
(() => {
  "use strict";
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const profileKey = "linuxkoronos.desktop.profile";
  const sizeKey = "linuxkoronos.desktop.iconSize";
  const wallpaperKey = "linuxkoronos.desktop.wallpaper";
  const localeKey = "linuxkoronos.desktop.locale";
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
  const localeStrings = {
    en: {
      profile: "Desktop profile", wallpaper: "Background", large: "Large", medium: "Medium",
      small: "Small", taskbar: "Vertical taskbar", opacity: "Opacity",
      files: "Files", terminal: "Terminal", voiceconnect: "VoiceConnect",
      browser: "Browser", settings: "Settings", system: "System Monitor", help: "Help",
      status: "Ready", hint: "Single click: select · Double click: open · Triple click: properties · Ctrl+wheel: resize icons",
      rtlButton: "عربي / RTL"
    },
    ar: {
      profile: "ملف سطح المكتب", wallpaper: "الخلفية", large: "أيقونات كبيرة", medium: "أيقونات متوسطة",
      small: "أيقونات صغيرة", taskbar: "شريط مهام عمودي", opacity: "الشفافية",
      files: "الملفات", terminal: "الطرفية", voiceconnect: "فويس كونكت",
      browser: "المتصفح", settings: "الإعدادات", system: "مراقبة النظام", help: "المساعدة",
      status: "جاهز", hint: "نقرة للتحديد · نقرتان للفتح · ثلاث نقرات للخصائص · Ctrl+عجلة لتغيير حجم الأيقونات",
      rtlButton: "English / LTR"
    }
  };

  function setLocale(locale, persist = true) {
    const id = locale === "ar" ? "ar" : "en";
    const rtl = id === "ar";
    const strings = localeStrings[id];
    const root = document.documentElement;
    root.lang = id;
    root.dir = rtl ? "rtl" : "ltr";
    root.dataset.locale = id;
    if (persist) localStorage.setItem(localeKey, id);
    const profileLabel = document.querySelector('label[for="profile"]');
    const wallpaperLabel = document.querySelector('label[for="wallpaper"]');
    if (profileLabel) profileLabel.textContent = strings.profile;
    if (wallpaperLabel) wallpaperLabel.textContent = strings.wallpaper;
    for (const id of ["large", "medium", "small", "taskbarPosition"]) {
      const button = $("#" + id);
      if (button) button.textContent = strings[id === "taskbarPosition" ? "taskbar" : id];
    }
    const opacityLabel = document.querySelector(".opacity-control");
    if (opacityLabel && opacityLabel.firstChild) opacityLabel.firstChild.textContent = strings.opacity + " ";
    for (const node of $(".shortcut")) {
      const label = $(".shortcut-name", node);
      if (label && strings[node.dataset.app]) label.textContent = strings[node.dataset.app];
    }
    const status = $("#status");
    if (status) {
      const spans = status.querySelectorAll("span");
      if (spans[0]) spans[0].textContent = strings.status;
      if (spans[1]) spans[1].textContent = strings.hint;
    }
    const toggle = $("#rtl");
    if (toggle) {
      toggle.textContent = strings.rtlButton;
      toggle.setAttribute("aria-pressed", String(rtl));
      toggle.setAttribute("aria-label", rtl ? "Switch to English left-to-right layout" : "Switch to Arabic right-to-left layout");
    }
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
    refreshRunning();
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
    $("#rtl").addEventListener("click",()=>setLocale(document.documentElement.lang==="ar"?"en":"ar"));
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
