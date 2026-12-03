
function fmt(b){if(b<1024)return b+' B';if(b<1048576)return (b/1024).toFixed(1)+' KB';return (b/1048576).toFixed(2)+' MB'}
function gcd(a,b){return b?gcd(b,a%b):a}
function loadFile(file,cb){if(!file)return;if(!file.type.startsWith('image/')){showErr('Please choose an image file (JPG, PNG, WebP).');return}
 const url=URL.createObjectURL(file);const img=new Image();img.onload=()=>cb(img,url,file);img.onerror=()=>showErr('That image could not be read. It may be corrupt or unsupported.');img.src=url}
function showErr(m){let e=document.getElementById('err');if(e){e.textContent=m;e.style.display='block'}}
function hideErr(){let e=document.getElementById('err');if(e)e.style.display='none'}
function setupDrop(id,cb){let d=document.getElementById(id);if(!d)return;d.setAttribute('tabindex','0');d.setAttribute('role','button');d.setAttribute('aria-label','Choose an image: press Enter or click to browse, or drag and drop a file here');let inp=document.createElement('input');inp.type='file';inp.accept='image/*';inp.hidden=true;d.appendChild(inp);d.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();inp.click()}});
 d.onclick=()=>inp.click();inp.onchange=()=>cb(inp.files[0]);
 d.ondragover=e=>{e.preventDefault();d.classList.add('drag')};d.ondragleave=()=>d.classList.remove('drag');d.ondrop=e=>{e.preventDefault();d.classList.remove('drag');cb(e.dataTransfer.files[0])}}
function download(blob,name){let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)}
function canvasTo(canvas,type,q,cb){canvas.toBlob(b=>{if(!b)showErr('Processing failed in this browser. Try a smaller image.');else cb(b)},type,q)}
