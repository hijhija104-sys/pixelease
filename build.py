#!/usr/bin/env python3
import os, json, textwrap
from pathlib import Path
ROOT = Path(__file__).resolve().parent  # Portable: always the folder containing build.py, on Windows/macOS/Linux
BASE="https://pixelease-1hw.pages.dev"  # CONFIRMED live production URL (Cloudflare Pages, verified 2 Dec 2026). If the production URL ever changes, update this line and re-run build.py (see README).
def w(path,content):
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8'); print("wrote", path)

CSS=r"""
:root{--blue:#2563eb;--navy:#0f2044;--light:#eff6ff;--grey:#e5e7eb;--text:#1f2937;--muted:#6b7280}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:var(--text);background:#fff;line-height:1.6}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
header{border-bottom:1px solid var(--grey);position:sticky;top:0;background:#fff;z-index:10}
.nav{max-width:1100px;margin:auto;display:flex;align-items:center;justify-content:space-between;padding:14px 20px;gap:16px;flex-wrap:wrap}
.logo{font-weight:800;font-size:22px;color:var(--navy)}.logo span{color:var(--blue)}
.navlinks{display:flex;gap:16px;flex-wrap:wrap;font-size:15px}.navlinks a{color:var(--text)}
.hero{background:var(--light);padding:56px 20px;text-align:center}.hero h1{color:var(--navy);font-size:40px;line-height:1.25;margin:0 0 10px}.hero p{font-size:19px;color:var(--muted)}
.btn{display:inline-block;background:var(--blue);color:#fff;padding:12px 22px;border-radius:8px;border:0;cursor:pointer;font-size:16px}.btn:hover{background:#1d4ed8;text-decoration:none}
.btn2{background:#fff;color:var(--blue);border:1px solid var(--blue)}
.wrap{max-width:1100px;margin:auto;padding:28px 20px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}
.card{border:1px solid var(--grey);border-radius:12px;padding:20px;background:#fff}.card h3{margin:6px 0;color:var(--navy)}
.drop{border:2px dashed #93c5fd;border-radius:12px;padding:36px;text-align:center;background:#f8fbff;cursor:pointer}
.drop.drag{background:#dbeafe}
input,select{padding:10px;border:1px solid var(--grey);border-radius:8px;font-size:15px;margin:4px 0;width:100%}
label{font-weight:600;font-size:14px}
.row{display:flex;gap:16px;flex-wrap:wrap}.col{flex:1;min-width:240px}
img.preview{max-width:100%;border:1px solid var(--grey);border-radius:8px}img.preview:not([src]){display:none}
.meta{background:#f9fafb;border:1px solid var(--grey);border-radius:8px;padding:14px;font-size:14px;white-space:pre-wrap}
.err{background:#fef2f2;border:1px solid #fecaca;color:#991b1b;padding:12px;border-radius:8px;margin:10px 0}
footer{border-top:1px solid var(--grey);margin-top:40px;padding:28px 20px;background:#f9fafb;font-size:14px}
.adslot{border:1px dashed var(--grey);color:var(--muted);text-align:center;padding:18px;margin:24px 0;border-radius:8px;font-size:13px}
@media(max-width:640px){.hero h1{font-size:30px}}
canvas#cropCanvas{max-width:100%;border:1px solid var(--grey);touch-action:none}
"""

JS_COMMON=r"""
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
"""

def layout(title,desc,path,body,extra_js=""):
    canon=f"{BASE}{path}"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | PixelEase</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">
<meta property="og:url" content="{canon}"><meta property="og:title" content="{title} | PixelEase"><meta property="og:description" content="{desc}"><meta property="og:type" content="website">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><script src="/assets/common.js"></script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"PixelEase - {title}","applicationCategory":"MultimediaApplication","operatingSystem":"Any","offers":{{"@type":"Offer","price":"0","priceCurrency":"USD"}}}}</script>
</head><body><header><nav class="nav" aria-label="Main"><a class="logo" href="/">Pixel<span>Ease</span></a>
<div class="navlinks"><a href="/">Home</a><a href="/all-tools.html">All Tools</a><a href="/image-compressor.html">Compressor</a><a href="/image-converter.html">Converter</a><a href="/image-resizer.html">Resizer</a><a href="/image-cropper.html">Cropper</a><a href="/image-dimensions-checker.html">Checker</a><a href="/about.html">About</a><a href="/contact.html">Contact</a></div></nav></header>
<main>{body}</main><div class="adslot" aria-label="Advertisement placeholder">Advertisement area — ads will only appear here after network approval</div>
<footer><div class="wrap"><strong>PixelEase</strong> — Free online image tools. All processing happens in your browser; your images are not uploaded to our servers.<br>
<a href="/privacy-policy.html">Privacy Policy</a> · <a href="/terms.html">Terms of Use</a> · <a href="/disclaimer.html">Disclaimer</a> · <a href="/about.html">About</a> · <a href="/contact.html">Contact</a> · <a href="/sitemap.xml">Sitemap</a><p>© 2026 PixelEase. Tools work best in current Chrome, Edge, Firefox and Safari.</p></div></footer>
{extra_js}</body></html>"""

TOOLS=[
 ("image-compressor.html","Image Compressor","Compress JPG, PNG and WebP images online for free. Reduce file size to 50KB, 100KB, 200KB or 500KB in your browser — no upload, no account."),
 ("image-converter.html","Image Converter","Convert JPG to PNG, PNG to JPG, JPG/PNG to WebP and WebP to JPG/PNG free in your browser."),
 ("jpg-to-png.html","JPG to PNG Converter","Convert JPG to PNG online free, in your browser."),
 ("png-to-jpg.html","PNG to JPG Converter","Convert PNG to JPG online free, with transparency warning."),
 ("webp-converter.html","WebP Converter","Convert images to and from WebP online free."),
 ("image-resizer.html","Image Resizer","Resize images online to custom sizes or presets like 1280x720, 1920x1080, 1080x1080 — free, no upload."),
 ("image-cropper.html","Image Cropper","Crop images online free with free, square, landscape and portrait ratios. Touch-friendly."),
 ("image-dimensions-checker.html","Image Dimensions Checker","Check image width, height, file size, format and aspect ratio instantly."),
 ("aspect-ratio-calculator.html","Aspect Ratio Calculator","Calculate aspect ratios and scaled dimensions instantly."),
 ("youtube-thumbnail-resizer.html","YouTube Thumbnail Resizer","Resize an image to the YouTube thumbnail size 1280x720."),
 ("youtube-banner-resizer.html","YouTube Banner Resizer","Resize an image to the YouTube banner size 2560x1440 and check the safe area."),
 ("social-media-resizer.html","Social Media Image Resizer","Resize images for Instagram, Facebook, X and LinkedIn presets."),
 ("metadata-viewer.html","Image Metadata Viewer","View image file details stored in the file header available to the browser."),
 ("base64-converter.html","Image to Base64 Converter","Convert an image to a Base64 data URL in your browser."),
 ("favicon-generator.html","Favicon Generator","Generate favicon PNG sizes from any image."),
 ("background-color.html","Background Color Changer","Replace transparent image background with a chosen colour."),
]

# ---------- tool bodies ----------
def hero_tool(name,sub): return f'<section class="hero"><h1>{name}</h1><p>{sub}</p></section><div class="wrap"><div id="err" class="err" style="display:none"></div>'

compressor_body=hero_tool("Free Image Compressor","Compress images in seconds. Your file never leaves your device.")+r"""
<div class="drop" id="drop"><strong>Choose an Image</strong><br>Drag &amp; drop or click to browse. JPG, PNG, WebP. Max recommended 25 MB.</div>
<div class="row" style="margin-top:20px"><div class="col"><h2>Original</h2><img class="preview" id="prev" alt="Original image preview"><div class="meta" id="meta1">No image yet</div></div>
<div class="col"><h2>Compressed</h2><img class="preview" id="outPrev" alt="Compressed image preview"><div class="meta" id="meta2">Result will appear here</div></div></div>
<label>Quality (10–100)</label><input type="range" id="q" min="10" max="100" value="80" oninput="document.getElementById('qv').textContent=this.value"><span id="qv">80</span>
<label>Target size preset</label><select id="target"><option value="0">None — use quality slider</option><option value="51200">50 KB</option><option value="102400">100 KB</option><option value="204800">200 KB</option><option value="512000">500 KB</option></select>
<label>Output format</label><select id="fmt"><option value="image/jpeg">JPG</option><option value="image/webp">WebP (smallest)</option><option value="image/png">PNG (lossless in browser)</option></select>
<p><button class="btn" onclick="compress()">Compress Image</button> <button class="btn btn2" onclick="location.reload()">Reset</button> <button class="btn" id="dl" style="display:none">Download Compressed Image</button></p>
<h2>Lossy vs lossless</h2><p><strong>Lossy</strong> (JPG, WebP) removes some detail your eye barely notices and gives the smallest files. <strong>Lossless</strong> (PNG) keeps every pixel, so files stay larger. For photos, lossy at quality 75–85 is usually the best balance. A target size is a goal, not a guarantee — very detailed images may not reach 50 KB without visible quality loss, and we will tell you the closest result instead of faking it.</p>
<h2>FAQ</h2><h3>Are my images uploaded?</h3><p>No. Compression runs in your browser with the Canvas API.</p><h3>Why is PNG still large?</h3><p>PNG is lossless. Choose JPG or WebP output for a much smaller file.</p></div>
<script>let cur=null,curFile=null,outBlob=null;
setupDrop('drop',f=>{hideErr();loadFile(f,(img,url,file)=>{cur=img;curFile=file;document.getElementById('prev').src=url;document.getElementById('meta1').textContent=`${file.name}\n${img.naturalWidth} x ${img.naturalHeight} px\n${fmt(file.size)} — ${file.type}`})});
async function tryQ(q,fmtT){return new Promise(res=>{let c=document.createElement('canvas');c.width=cur.naturalWidth;c.height=cur.naturalHeight;c.getContext('2d').drawImage(cur,0,0);c.toBlob(b=>res(b),fmtT,fmtT==='image/png'?undefined:q/100)})}
async function compress(){if(!cur){showErr('Choose an image first.');return}let t=+document.getElementById('target').value,f=document.getElementById('fmt').value,q=+document.getElementById('q').value;let b=await tryQ(q,f);
 if(t&&b.size>t){for(let qq of [70,60,50,40,30,20,12]){b=await tryQ(qq,f);if(b.size<=t)break}}
 outBlob=b;document.getElementById('outPrev').src=URL.createObjectURL(b);let saved=curFile?Math.max(0,Math.round((1-b.size/curFile.size)*100)):0;
 document.getElementById('meta2').textContent=`${fmt(b.size)} — ${saved}% smaller${t&&b.size>t?'\nNote: closest possible result is above your target at acceptable quality.':''}`;
 let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(b,'pixelease-compressed.'+(f==='image/png'?'png':f==='image/webp'?'webp':'jpg'))}
</script>"""

converter_body=lambda title,preset: hero_tool(title,"Convert in your browser — no upload, no account.")+f"""
<div class="drop" id="drop"><strong>Choose an Image</strong><br>Drag &amp; drop or click to browse.</div>
<label>Output format</label><select id="fmt">{preset}</select>
<div id="warn" class="err" style="display:none">Warning: JPG and WebP (in most browsers) do not keep full transparency the same way PNG does. Transparent areas will be filled with white.</div>
<p><button class="btn" onclick="conv()">Convert</button> <button class="btn" id="dl" style="display:none">Download Converted Image</button></p>
<img class="preview" id="outPrev" alt="Converted image preview"><div class="meta" id="meta2">Result will appear here</div>
<p>Transparency note: PNG and WebP can store transparency. JPG cannot — we warn you above and fill transparent pixels with white rather than silently removing them.</p></div>
<script>let cur=null;setupDrop('drop',f=>loadFile(f,(img,url)=>{{cur=img;document.getElementById('outPrev').src=url}}));
document.getElementById('fmt').addEventListener('change',e=>{{document.getElementById('warn').style.display=(e.target.value==='image/jpeg')?'block':'none'}});
function conv(){{if(!cur){{showErr('Choose an image first.');return}}let f=document.getElementById('fmt').value;let c=document.createElement('canvas');c.width=cur.naturalWidth;c.height=cur.naturalHeight;let x=c.getContext('2d');if(f==='image/jpeg'){{x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height)}}x.drawImage(cur,0,0);canvasTo(c,f,0.92,b=>{{document.getElementById('outPrev').src=URL.createObjectURL(b);document.getElementById('meta2').textContent=fmt(b.size)+' — '+f;let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(b,'pixelease-converted.'+(f==='image/png'?'png':f==='image/webp'?'webp':'jpg'))}})}}</script>"""

resizer_body=lambda title,W,H,note,lock_checked="checked": hero_tool(title,note)+f"""
<div class="drop" id="drop"><strong>Choose an Image</strong><br>Drag &amp; drop or click to browse.</div>
<div class="row"><div class="col"><label>Width (px)</label><input type="number" id="w" value="{W}"></div><div class="col"><label>Height (px)</label><input type="number" id="h" value="{H}"></div></div>
<label><input type="checkbox" id="lock" {lock_checked} style="width:auto"> Maintain aspect ratio (when on, typing a width or height calculates the other automatically. Choosing a preset or percentage turns this off, because those set both dimensions exactly)</label>
<label>Percentage</label><select id="pct"><option value="">Custom / preset</option><option>25</option><option>50</option><option>75</option><option>150</option><option>200</option></select>
<label>Preset</label><select id="preset"><option value="">Choose preset…</option><option value="1280x720">1280 × 720 (YouTube / HD)</option><option value="1920x1080">1920 × 1080 (Full HD)</option><option value="1080x1080">1080 × 1080 (Instagram square)</option><option value="1080x1350">1080 × 1350 (Instagram portrait)</option><option value="1200x628">1200 × 628 (Facebook link)</option><option value="2560x1440">2560 × 1440 (YouTube banner)</option></select>
<p><button class="btn" onclick="resize()">Resize Image</button> <button class="btn" id="dl" style="display:none">Download Resized Image</button></p>
<img class="preview" id="outPrev" alt="Resized preview"><div class="meta" id="meta2"></div>
<p>We never stretch an image unintentionally: with aspect lock on, changing width recalculates height from the original ratio.</p></div>
<script>let cur=null,ratio=1;setupDrop('drop',f=>loadFile(f,(img,url)=>{{cur=img;ratio=img.naturalWidth/img.naturalHeight;document.getElementById('outPrev').src=url;document.getElementById('w').value=img.naturalWidth;document.getElementById('h').value=img.naturalHeight}}));
document.getElementById('w').addEventListener('input',e=>{{if(document.getElementById('lock').checked&&e.target.value>0)document.getElementById('h').value=Math.max(1,Math.round(e.target.value/ratio))}});
document.getElementById('h').addEventListener('input',e=>{{if(document.getElementById('lock').checked&&e.target.value>0)document.getElementById('w').value=Math.max(1,Math.round(e.target.value*ratio))}});
document.getElementById('lock').addEventListener('change',e=>{{if(e.target.checked&&cur){{let w=+document.getElementById('w').value;if(w>0)document.getElementById('h').value=Math.max(1,Math.round(w/ratio))}}}});
document.getElementById('preset').addEventListener('change',e=>{{if(!e.target.value)return;let[a,b]=e.target.value.split('x');document.getElementById('lock').checked=false;document.getElementById('w').value=a;document.getElementById('h').value=b}});
document.getElementById('pct').addEventListener('change',e=>{{if(!cur||!e.target.value)return;document.getElementById('lock').checked=false;document.getElementById('w').value=Math.round(cur.naturalWidth*e.target.value/100);document.getElementById('h').value=Math.round(cur.naturalHeight*e.target.value/100)}});
function resize(){{if(!cur){{showErr('Choose an image first.');return}}let w=Math.round(+document.getElementById('w').value),h=Math.round(+document.getElementById('h').value);if(!w||!h||w<1||h<1){{showErr('Enter a valid width and height (whole numbers of 1 or more).');return}}if(w>12000||h>12000){{showErr('That size is too large for browser processing. Please keep each side at 12000 px or below.');return}}let c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(cur,0,0,w,h);canvasTo(c,'image/png',undefined,b=>{{document.getElementById('outPrev').src=URL.createObjectURL(b);document.getElementById('meta2').textContent=w+' x '+h+' px — '+fmt(b.size);let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(b,'pixelease-resized-'+w+'x'+h+'.png')}})}}</script>"""

cropper_body=hero_tool("Free Image Cropper","Drag the crop box on the image. Works with mouse and touch.")+r"""
<div class="drop" id="drop"><strong>Choose an Image</strong><br>Drag &amp; drop or click to browse.</div>
<label>Aspect ratio</label><select id="ratio"><option value="0">Free</option><option value="1">Square 1:1</option><option value="1.777">Landscape 16:9</option><option value="0.8">Portrait 4:5</option><option value="1.333">4:3</option></select>
<p>Drag inside the image to draw your crop area, then:</p><button class="btn" onclick="doCrop()">Crop &amp; Preview</button> <button class="btn" id="dl" style="display:none">Download Cropped Image</button>
<div style="margin-top:16px"><canvas id="cropCanvas" width="800" height="500"></canvas></div>
<img class="preview" id="outPrev" alt="Cropped preview"><div class="meta" id="meta2"></div></div>
<script>let cur=null,sel=null,start=null;let cv=document.getElementById('cropCanvas'),ctx=cv.getContext('2d');
setupDrop('drop',f=>loadFile(f,(img,url)=>{cur=img;draw()}));
function draw(){if(!cur)return;let s=Math.min(cv.width/cur.naturalWidth,cv.height/cur.naturalHeight);cv.dataset.s=s;ctx.clearRect(0,0,cv.width,cv.height);ctx.drawImage(cur,0,0,cur.naturalWidth*s,cur.naturalHeight*s);if(sel){ctx.strokeStyle='#2563eb';ctx.lineWidth=2;ctx.strokeRect(sel.x,sel.y,sel.w,sel.h)}}
function pos(e){let r=cv.getBoundingClientRect();let p=e.touches?e.touches[0]:e;return{x:(p.clientX-r.left)*(cv.width/r.width),y:(p.clientY-r.top)*(cv.height/r.height)}}
cv.addEventListener('pointerdown',e=>{start=pos(e);sel=null});cv.addEventListener('pointermove',e=>{if(!start)return;let p=pos(e);let w=p.x-start.x,h=p.y-start.y;let r=+document.getElementById('ratio').value;if(r)h=w/r;sel={x:start.x,y:start.y,w,h};draw()});cv.addEventListener('pointerup',()=>start=null);
function doCrop(){if(!cur||!sel){showErr('Draw a crop area on the image first.');return}let s=+cv.dataset.s;let c=document.createElement('canvas');c.width=Math.max(1,Math.round(Math.abs(sel.w/s)));c.height=Math.max(1,Math.round(Math.abs(sel.h/s)));c.getContext('2d').drawImage(cur,sel.x/s,sel.y/s,sel.w/s,sel.h/s,0,0,c.width,c.height);canvasTo(c,'image/png',undefined,b=>{document.getElementById('outPrev').src=URL.createObjectURL(b);document.getElementById('meta2').textContent=c.width+' x '+c.height+' px — '+fmt(b.size);let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(b,'pixelease-cropped.png')})}
</script>"""

checker_body=hero_tool("Image Dimensions Checker","Instant width, height, size, format and aspect ratio — no upload.")+r"""
<div class="drop" id="drop"><strong>Choose an Image</strong><br>Drag &amp; drop or click to browse.</div>
<img class="preview" id="prev" alt="Checked image preview"><div class="meta" id="meta">No image yet</div>
<p><button class="btn" id="dl" style="display:none">Download Original</button></p></div>
<script>setupDrop('drop',f=>loadFile(f,(img,url,file)=>{document.getElementById('prev').src=url;let g=gcd(img.naturalWidth,img.naturalHeight);document.getElementById('meta').textContent=`File: ${file.name}\nWidth: ${img.naturalWidth} px\nHeight: ${img.naturalHeight} px\nFile size: ${fmt(file.size)} (${file.size} bytes)\nFormat / MIME: ${file.type}\nAspect ratio: ${img.naturalWidth/g}:${img.naturalHeight/g} (${(img.naturalWidth/img.naturalHeight).toFixed(3)})`;let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(file,file.name)}))</script>"""

# write core assets
w("assets/style.css",CSS); w("assets/common.js",JS_COMMON)
w("favicon.svg",'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#2563eb"/><text x="32" y="42" font-size="28" font-family="Arial" font-weight="bold" fill="white" text-anchor="middle">P</text></svg>')
w("robots.txt",f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")

pages={}
pages["index.html"]=layout("Free Online Image Tools","Compress, resize, crop and convert your images in seconds. Free, privacy-friendly, no account required.","/",f"""
<section class="hero"><h1>Free Online Image Tools</h1><p>Compress, resize, crop and convert your images in seconds.</p><a class="btn" href="/image-compressor.html">Choose an Image</a><p>Simple, fast and privacy-friendly image tools. No account required.<br>All processing happens in your browser — your images are not uploaded.</p></section>
<div class="wrap"><h2>All tools</h2><div class="grid">{''.join(f'<div class="card"><h3><a href="/{p}">{t}</a></h3><p>{d}</p></div>' for p,t,d in TOOLS)}</div>
<h2>Why PixelEase?</h2><p>Most image sites upload your photos to their servers. PixelEase processes everything locally in your browser, works without sign-up, and puts no daily limit on the core tools. That means faster results and better privacy.</p>
<h2>Guides</h2><ul><li><a href="/blog/compress-image-without-losing-quality.html">How to Compress an Image Without Losing Quality</a></li><li><a href="/blog/compress-image-to-100kb.html">How to Compress an Image to 100KB</a></li><li><a href="/blog/jpg-vs-png.html">JPG vs PNG: What Is the Difference?</a></li><li><a href="/blog/what-is-webp.html">What Is WebP and Why Use It?</a></li><li><a href="/blog/resize-youtube-thumbnail.html">How to Resize a YouTube Thumbnail to 1280×720</a></li></ul></div>""")

banner_body=hero_tool("YouTube Banner Resizer","Resize to 2560 × 1440 and check the centre safe area before you download.")+r"""
<div class="drop" id="drop"><strong>Choose an Image</strong><br>Drag &amp; drop or click to browse.</div>
<label><input type="checkbox" id="showSafe" checked style="width:auto"> Show safe-area overlay on the preview (preview only — it is never part of the downloaded file)</label>
<div style="position:relative;max-width:900px;margin:14px 0;aspect-ratio:16/9;background:#f3f4f6">
<img class="preview" id="outPrev" alt="Banner preview with safe area overlay" style="width:100%;height:100%;object-fit:cover;display:block">
<div id="safeOverlay" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:60.3%;height:29.3%;border:3px dashed #dc2626;background:rgba(220,38,38,0.10);display:flex;flex-direction:column;gap:4px;align-items:center;justify-content:center;color:#dc2626;font-weight:700;font-size:15px;line-height:1.3;text-align:center;pointer-events:none;padding:6px">SAFE AREA<span style="font-weight:400;font-size:12px">Keep text, logos and faces inside this box</span></div>
</div>
<p><button class="btn" onclick="makeBanner()">Create 2560 × 1440 Banner</button> <button class="btn" id="dl" style="display:none">Download Clean Banner (no overlay)</button></p>
<div class="meta" id="meta2">No banner created yet</div>
<h2>Official sizes and honest limitations</h2>
<p>YouTube Help (checked 2 December 2026) recommends a banner of <strong>2560 × 1440 px</strong>, with a minimum upload size of 2048 × 1152 px, and states that at the minimum size the <strong>safe area for text and logos is 1235 × 338 px</strong>. The overlay above shows that same safe area scaled proportionally to a 2560 × 1440 banner (about 1544 × 423 px, centred). Source: <a href="https://support.google.com/youtube/answer/10456525" rel="noopener">YouTube Help — Manage your channel branding</a>.</p>
<p><strong>How resizing works here:</strong> your image is scaled to <em>cover</em> 2560 × 1440 and centre-cropped — it is never stretched or squashed. If your image is not 16:9, some of the top/bottom or sides will be cropped away; the safe-area overlay lets you check that nothing important sits in a cropped or unsafe zone before you download. The downloaded file is the clean banner only — the red overlay exists only on this preview.</p></div>
<script>let cur=null,outBlob=null;
setupDrop('drop',f=>loadFile(f,(img,url)=>{cur=img;document.getElementById('outPrev').src=url;document.getElementById('meta2').textContent='Original: '+img.naturalWidth+' x '+img.naturalHeight+' px. The overlay shows where the safe area will be once resized to 2560 x 1440.'}));
document.getElementById('showSafe').addEventListener('change',e=>{document.getElementById('safeOverlay').style.display=e.target.checked?'flex':'none'});
function makeBanner(){if(!cur){showErr('Choose an image first.');return}let W=2560,H=1440;let c=document.createElement('canvas');c.width=W;c.height=H;let scale=Math.max(W/cur.naturalWidth,H/cur.naturalHeight);let dw=cur.naturalWidth*scale,dh=cur.naturalHeight*scale;c.getContext('2d').drawImage(cur,(W-dw)/2,(H-dh)/2,dw,dh);canvasTo(c,'image/png',undefined,b=>{outBlob=b;document.getElementById('outPrev').src=URL.createObjectURL(b);document.getElementById('meta2').textContent='Banner ready: 2560 x 1440 px — '+fmt(b.size)+' (PNG). Overlay is preview-only and is NOT in this file.';let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(b,'pixelease-youtube-banner-2560x1440.png')})}
</script>"""
pages["image-compressor.html"]=layout("Image Compressor",TOOLS[0][2],"/image-compressor.html",compressor_body)
all_fmt='<option value="image/png">PNG</option><option value="image/jpeg">JPG</option><option value="image/webp">WebP</option>'
pages["image-converter.html"]=layout("Image Converter",TOOLS[1][2],"/image-converter.html",converter_body("Image Format Converter",all_fmt))
pages["jpg-to-png.html"]=layout("JPG to PNG",TOOLS[2][2],"/jpg-to-png.html",converter_body("JPG to PNG Converter",'<option value="image/png">PNG</option>'))
pages["png-to-jpg.html"]=layout("PNG to JPG",TOOLS[3][2],"/png-to-jpg.html",converter_body("PNG to JPG Converter",'<option value="image/jpeg">JPG</option>'))
pages["webp-converter.html"]=layout("WebP Converter",TOOLS[4][2],"/webp-converter.html",converter_body("WebP Converter",all_fmt))
pages["image-resizer.html"]=layout("Image Resizer",TOOLS[5][2],"/image-resizer.html",resizer_body("Image Resizer",1280,720,"Resize to custom sizes or presets — aspect ratio protected."))
pages["image-cropper.html"]=layout("Image Cropper",TOOLS[6][2],"/image-cropper.html",cropper_body)
pages["image-dimensions-checker.html"]=layout("Image Dimensions Checker",TOOLS[7][2],"/image-dimensions-checker.html",checker_body)
pages["youtube-thumbnail-resizer.html"]=layout("YouTube Thumbnail Resizer",TOOLS[9][2],"/youtube-thumbnail-resizer.html",resizer_body("YouTube Thumbnail Resizer",1280,720,"Resize to the exact YouTube thumbnail size: 1280 × 720. Aspect lock is OFF by default so the output is exactly 1280×720 — if your image is not already 16:9 that would stretch it, so crop it to 16:9 first with the free Cropper, or turn the lock on to keep proportions (output height will then differ).",""))
pages["youtube-banner-resizer.html"]=layout("YouTube Banner Resizer",TOOLS[10][2],"/youtube-banner-resizer.html",banner_body)
pages["social-media-resizer.html"]=layout("Social Media Image Resizer",TOOLS[11][2],"/social-media-resizer.html",resizer_body("Social Media Image Resizer",1080,1080,"Presets for Instagram, Facebook and more. Aspect lock is OFF by default so preset sizes come out exact — crop to the preset ratio first if your image has different proportions and you do not want stretching.",""))
# simple tools
def simple_page(fname,title,desc,body): pages[fname]=layout(title,desc,"/"+fname,hero_tool(title,desc)+body+"</div>")
simple_page("aspect-ratio-calculator.html","Aspect Ratio Calculator","Calculate aspect ratios and scaled dimensions instantly.",r"""
<label>Original width</label><input type="number" id="aw" value="1920"><label>Original height</label><input type="number" id="ah" value="1080"><label>New width (optional)</label><input type="number" id="nw" placeholder="e.g. 1280"><p><button class="btn" onclick="calc()">Calculate</button></p><div class="meta" id="out"></div>
<script>function calc(){let w=+aw.value,h=+ah.value;if(!w||!h){showErr('Enter width and height.');return}let g=gcd(w,h);let t=`Aspect ratio: ${w/g}:${h/g} (${(w/h).toFixed(3)})`;if(nw.value)t+=`\nAt width ${nw.value}, height should be ${Math.round(nw.value*h/w)}`;out.textContent=t}</script>""")
simple_page("metadata-viewer.html","Image Metadata Viewer","View image file details available to the browser.",r"""
<div class="drop" id="drop"><strong>Choose an Image</strong></div><div class="meta" id="meta">Browser-visible file data only. Note: browsers cannot read full EXIF (camera/GPS) without a library — we show only what the file API exposes, and we never upload it.</div>
<script>setupDrop('drop',f=>{document.getElementById('meta').textContent=`Name: ${f.name}\nType: ${f.type}\nSize: ${fmt(f.size)}\nLast modified: ${new Date(f.lastModified).toLocaleString()}`})</script>""")
simple_page("base64-converter.html","Image to Base64 Converter","Convert an image to a Base64 data URL in your browser.",r"""
<div class="drop" id="drop"><strong>Choose an Image</strong></div><label>Base64 data URL</label><input id="out" readonly onclick="this.select()"><p><button class="btn" onclick="navigator.clipboard.writeText(document.getElementById('out').value)">Copy</button></p>
<script>setupDrop('drop',f=>{let r=new FileReader();r.onload=()=>document.getElementById('out').value=r.result;r.readAsDataURL(f)})</script>""")
simple_page("favicon-generator.html","Favicon Generator","Generate favicon PNG sizes from any image.",r"""
<div class="drop" id="drop"><strong>Choose an Image</strong></div><p><button class="btn" onclick="gen()">Generate 16, 32, 48, 180, 192, 512 px</button></p><div id="links"></div>
<script>let cur=null;setupDrop('drop',f=>loadFile(f,img=>cur=img));function gen(){if(!cur){showErr('Choose an image first.');return}let d=document.getElementById('links');d.innerHTML='';[16,32,48,180,192,512].forEach(s=>{let c=document.createElement('canvas');c.width=c.height=s;c.getContext('2d').drawImage(cur,0,0,s,s);c.toBlob(b=>{let a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='favicon-'+s+'.png';a.textContent='Download '+s+'×'+s; d.appendChild(a);d.appendChild(document.createElement('br'))})})}</script>""")
simple_page("background-color.html","Background Color Changer","Replace transparent background with a chosen colour.",r"""
<div class="drop" id="drop"><strong>Choose a transparent PNG/WebP</strong></div><label>Background colour (click the bar to open the colour picker)</label><input type="color" id="col" value="#ffffff" style="height:48px;padding:2px;cursor:pointer"><p><button class="btn" onclick="chg()">Apply Colour</button> <button class="btn" id="dl" style="display:none">Download Result (PNG)</button></p><img class="preview" id="outPrev" alt="Result preview with new background colour"><div class="meta" id="meta2">Choose a transparent PNG or WebP, pick a colour, then Apply. Note: on a fully opaque photo there is no transparent area, so no visible change is expected.</div>
<script>let cur=null;setupDrop('drop',f=>loadFile(f,img=>cur=img));function chg(){if(!cur){showErr('Choose an image first.');return}let col=document.getElementById('col').value;let c=document.createElement('canvas');c.width=cur.naturalWidth;c.height=cur.naturalHeight;let x=c.getContext('2d');x.fillStyle=col;x.fillRect(0,0,c.width,c.height);x.drawImage(cur,0,0);document.getElementById('outPrev').src=c.toDataURL();canvasTo(c,'image/png',undefined,b=>{document.getElementById('meta2').textContent='Done: background colour '+col+' applied — '+c.width+' x '+c.height+' px, PNG, '+fmt(b.size)+'. Use the Download button to save it.';let dl=document.getElementById('dl');dl.style.display='inline-block';dl.onclick=()=>download(b,'pixelease-bg.png')})}</script>""")

pages["all-tools.html"]=layout("All Tools","All free PixelEase image tools in one place.","/all-tools.html",f'<section class="hero"><h1>All Tools</h1><p>Every tool is free and runs in your browser.</p></section><div class="wrap"><div class="grid">{"".join(f"<div class=card><h3><a href=/{p}>{t}</a></h3><p>{d}</p></div>" for p,t,d in TOOLS)}</div></div>')
pages["about.html"]=layout("About PixelEase","What PixelEase does, who it helps, and its mission.","/about.html",'<div class="wrap"><h1>About PixelEase</h1><p>PixelEase provides free, privacy-friendly image tools for creators, students, small businesses, bloggers and anyone who needs a smaller, resized, cropped or converted image quickly.</p><p>Our mission is simple: useful tools that work in the browser, without accounts, uploads or confusing limits. This page is a factual description of the service — we do not publish fake reviews, counters or testimonials.</p></div>')
pages["contact.html"]=layout("Contact","Contact PixelEase.","/contact.html",'<div class="wrap"><h1>Contact</h1><p>A public contact email has not been added yet by the site owner. Please do not use any other email claiming to be PixelEase unless it is listed here.</p><p><strong>Owner action needed:</strong> provide one real contact email and it will be published on this page.</p></div>')
legal_priv="""<div class="wrap"><h1>Privacy Policy</h1><p><em>Draft — last updated 2 December 2026. This accurately describes the current implementation and should be reviewed by a qualified professional before ad networks are activated.</em></p>
<h2>How image processing works</h2><p>All PixelEase tools process images locally in your web browser using standard browser APIs. Your images are <strong>not uploaded</strong> to PixelEase servers, and we have no server that receives them.</p>
<h2>Analytics</h2><p>No analytics script is installed in the current version. If privacy-conscious analytics are added later, this policy will be updated first and image data will never be sent to analytics.</p>
<h2>Cookies</h2><p>The current site sets no tracking cookies. A future advertising network, if approved and activated, may use cookies — that will be disclosed here before activation.</p>
<h2>Advertising</h2><p>No ads are active yet. Clearly marked advertisement areas may be used after network approval.</p>
<h2>Data retention</h2><p>We retain no copies of your images because we never receive them. Closing the tab removes the in-browser copy.</p>
<h2>Your rights</h2><p>Depending on your country you may have rights to access, correct or delete personal data. As we hold no image data, most requests will concern only any email you voluntarily send us.</p></div>"""
pages["privacy-policy.html"]=layout("Privacy Policy","How PixelEase handles your images and data.","/privacy-policy.html",legal_priv)
pages["terms.html"]=layout("Terms of Use","Terms for using PixelEase tools.","/terms.html",'<div class="wrap"><h1>Terms of Use</h1><p><em>Draft — professional legal review recommended.</em></p><p>You may use PixelEase for lawful personal and commercial image tasks. You are responsible for having the right to process images you use, and for checking outputs before publishing them. The service is provided "as is" without warranties; browser, format and device differences can affect results. Do not attempt to misuse the site, disrupt it, or use it to create unlawful or deceptive content.</p></div>')
pages["disclaimer.html"]=layout("Disclaimer","Important limitations of PixelEase outputs.","/disclaimer.html",'<div class="wrap"><h1>Disclaimer</h1><p>Output quality, exact file sizes and browser compatibility may vary by image, format and device. A target file size is a goal, not a guarantee. Always keep your original file and check the result before relying on it for print, legal or professional use.</p></div>')
for k,v in pages.items(): w(k,v)

# Blog articles (original, concise but complete)
articles={
"compress-image-without-losing-quality.html":("How to Compress an Image Without Losing Quality","Compress images without visible quality loss: the right quality setting, format and dimensions, explained with practical examples.",r"""
<p>Every image file is a trade-off between size and detail. The good news is that most photos contain far more data than a screen actually needs, so you can usually make a file much smaller before anyone can see a difference. This guide explains how, honestly — including where the limits are.</p>
<h2>Step by step</h2>
<ol><li>Open the free <a href="/image-compressor.html">PixelEase Image Compressor</a>.</li><li>Choose or drag in your image. Your original size and dimensions are shown.</li><li>Set quality to <strong>80</strong> and output format to JPG (photos) or WebP (smallest files).</li><li>Click Compress and compare the preview side by side with the original.</li><li>If fine text or faces look soft, raise quality to 88–92 and compress again. If the file is still too large, lower quality in small steps — or resize the dimensions first, which often saves more than quality changes.</li></ol>
<h2>Practical examples</h2>
<p><strong>Phone photo for a website:</strong> a 4000×3000 photo is far bigger than any web page shows it. Resizing to 1600 px wide plus quality 80 typically produces a file a fraction of the original size with no visible difference on screen.</p>
<p><strong>Logo or screenshot with sharp text:</strong> use PNG. JPG's lossy compression blurs sharp edges and text first, so a screenshot can look worse even at high quality settings.</p>
<h2>Common mistakes</h2>
<ul><li><strong>Compressing an already-compressed JPG again and again.</strong> Each lossy save removes a little more detail. Always start from the original file.</li><li><strong>Using maximum quality "to be safe".</strong> Quality 100 creates very large files; the difference from 85 is rarely visible in a photo.</li><li><strong>Expecting PNG photos to shrink like JPGs.</strong> PNG is lossless — a photo saved as PNG stays large. Convert to JPG or WebP instead.</li></ul>
<h2>Limitations to know</h2>
<p>"Without losing quality" really means "without losing quality you can see". Lossy compression always discards some data; at sensible settings the loss is invisible in normal viewing, but it is not mathematically lossless, and PixelEase will never claim otherwise. For archival copies, always keep your original file untouched.</p>
<h2>FAQ</h2><h3>What quality setting should I use?</h3><p>75–85 for most photos. Use 88–95 when the image will be viewed large or printed, and PNG for graphics with text.</p><h3>Is WebP better than JPG?</h3><p>Usually smaller at similar quality, and all current major browsers support it. Keep a JPG copy if older software must open the file.</p><h3>Are my images uploaded?</h3><p>No. PixelEase compresses in your browser; the file never leaves your device.</p>"""),
"compress-image-to-100kb.html":("How to Compress an Image to 100KB","Step-by-step: compress an image to 100KB for online forms and applications, what to do if 100KB is not reachable, and mistakes to avoid.",r"""
<p>Online forms — job applications, exam portals, visa and ID submissions — often demand an image under 100KB, and reject anything larger. Here is how to reach that target, and what to do when an image resists.</p>
<h2>Step by step</h2>
<ol><li>Open the <a href="/image-compressor.html">PixelEase Image Compressor</a>.</li><li>Choose your image.</li><li>In "Target size preset", select <strong>100 KB</strong>, and choose JPG or WebP output (PNG almost never reaches 100KB for a photo).</li><li>Click Compress. The tool automatically tries progressively lower quality settings to get under your target.</li><li>Check the result size shown on screen and download it.</li></ol>
<h2>If the result is still above 100KB</h2>
<p>This happens with very large or very detailed images (for example a 6000×4000 photo full of texture). The honest fix is dimensions, not just quality: open the <a href="/image-resizer.html">Image Resizer</a>, reduce the image to a sensible size for a form (often 1200–1600 px on the longest side is plenty), then compress again with the 100 KB target. PixelEase shows you the closest achievable result rather than promising an exact size that would destroy the image.</p>
<h2>Common mistakes</h2>
<ul><li><strong>Submitting a PNG screenshot.</strong> Convert to JPG first — the same image is usually several times smaller.</li><li><strong>Guessing and re-uploading repeatedly.</strong> Check the exact output size on the tool before you submit; "about 100KB" is not the same as under the limit.</li><li><strong>Cropping away required content.</strong> If the form needs a full document or face visible, resize — do not crop out required parts just to save space.</li></ul>
<h2>FAQ</h2><h3>Can every image reach exactly 100KB?</h3><p>No tool can honestly guarantee that for every image at usable quality. Most ordinary photos can; extreme cases need smaller dimensions as described above.</p><h3>Will the form accept WebP?</h3><p>Many portals only accept JPG. If the form does not say WebP is accepted, choose JPG output.</p><h3>Does quality suffer?</h3><p>At 100KB a normal web/form image still looks fine on screen. It is not a print-quality archival copy — keep your original.</p>"""),
"jpg-vs-png.html":("JPG vs PNG: What Is the Difference?","JPG vs PNG explained simply: quality, file size, transparency and which format to choose for photos, logos, screenshots and web use.",r"""
<p>JPG and PNG are the two most common image formats, and choosing the wrong one is the most common reason images are either huge or blurry. The difference comes down to one idea: how each format stores the picture.</p>
<h2>The core difference</h2>
<p><strong>JPG</strong> uses <em>lossy</em> compression: it permanently discards detail your eye is least likely to notice. That makes files small — ideal for photographs — but every re-save loses a little more, and sharp edges (text, logos) are the first thing to look fuzzy. JPG has <strong>no transparency</strong>.</p>
<p><strong>PNG</strong> uses <em>lossless</em> compression: every pixel is preserved exactly, so text and graphics stay perfectly sharp and transparency is supported. The price is file size — a photo in PNG can be many times larger than the same photo in JPG.</p>
<h2>Which should you choose?</h2>
<ul><li><strong>Photo → JPG</strong> (or WebP for the web). Small files, no visible loss at quality 80–90.</li><li><strong>Logo, icon, screenshot, anything with text or transparency → PNG.</strong></li><li><strong>Editing later → PNG or your original.</strong> Avoid repeated JPG saves.</li></ul>
<p>Try both in seconds with the free <a href="/image-converter.html">PixelEase Image Converter</a> — converting PNG to JPG warns you before transparency is filled with white, so nothing is removed silently.</p>
<h2>Common mistakes</h2>
<ul><li>Saving a logo as JPG and wondering why the edges look dirty — that is lossy compression around sharp edges.</li><li>Uploading PNG photos to a website — pages load slowly for no visible benefit.</li><li>Converting JPG to PNG expecting quality to improve. It cannot restore detail JPG already discarded; it only makes the file bigger.</li></ul>
<h2>FAQ</h2><h3>Is PNG always higher quality?</h3><p>PNG preserves exactly what it is given. A PNG made from a low-quality JPG is still low quality — just larger.</p><h3>Can JPG have a transparent background?</h3><p>No. Use PNG or WebP for transparency.</p><h3>What about WebP?</h3><p>WebP combines JPG-like small size with PNG-like transparency. See our guide: <a href="/blog/what-is-webp.html">What Is WebP and Why Use It?</a></p>"""),
"what-is-webp.html":("What Is WebP and Why Use It?","What WebP is, how it compares with JPG and PNG, where it works, where it does not, and how to convert images to and from WebP free.",r"""
<p>WebP is a modern image format, originally developed by Google, designed to make web images smaller without making them look worse. If you have ever downloaded an image from a website and found it would not open in an old program, it was probably a WebP file.</p>
<h2>Why use it?</h2>
<ul><li><strong>Smaller files:</strong> at similar visual quality, WebP photos are typically smaller than JPG, and WebP graphics with transparency are typically smaller than PNG. Exact savings vary by image — no honest tool can promise a fixed percentage.</li><li><strong>Transparency:</strong> unlike JPG, WebP supports transparent backgrounds.</li><li><strong>Browser support:</strong> all current major browsers (Chrome, Edge, Firefox, Safari) display WebP.</li></ul>
<h2>Where WebP can be a problem</h2>
<p>Some older desktop software, older office programs and a few upload portals still do not accept WebP. If you are sending a file to someone else or to a form, JPG is the safer choice. Converting back is easy with the free <a href="/webp-converter.html">PixelEase WebP Converter</a> (WebP to JPG or PNG).</p>
<h2>How to convert</h2>
<ol><li>Open the <a href="/webp-converter.html">WebP Converter</a>.</li><li>Choose your image (JPG, PNG or WebP).</li><li>Select the output format.</li><li>Convert and download. Processing happens in your browser — nothing is uploaded.</li></ol>
<h2>Common mistakes</h2>
<ul><li>Converting a whole photo library to WebP before checking that your editing software can open it.</li><li>Assuming WebP is always smaller — for tiny or already-optimised images the difference can be negligible.</li></ul>
<h2>FAQ</h2><h3>Is WebP lower quality than JPG?</h3><p>Not inherently. At the same file size WebP usually looks equal or better; at the same quality setting it usually produces a smaller file.</p><h3>Can I use WebP on Instagram or in Word?</h3><p>Support varies and changes; if an app rejects the file, convert to JPG first.</p>"""),
"resize-youtube-thumbnail.html":("How to Resize a YouTube Thumbnail to 1280×720","YouTube thumbnails must be 1280×720. Learn how to resize without stretching, what to do if your image is the wrong shape, and mistakes that hurt clicks.",r"""
<p>YouTube thumbnails have one standard size: <strong>1280 × 720 pixels</strong> (16:9). Upload a different shape and YouTube will crop or letterbox it for you — rarely in the way you wanted. Here is how to get it right yourself.</p>
<h2>Step by step</h2>
<ol><li>Open the free <a href="/youtube-thumbnail-resizer.html">PixelEase YouTube Thumbnail Resizer</a>.</li><li>Choose your thumbnail image.</li><li>The size is already set to 1280 × 720. Click Resize and download.</li></ol>
<h2>The stretching problem (read this first)</h2>
<p>If your image is not already 16:9 — for example a square Instagram graphic or a vertical phone photo — forcing it to 1280×720 will stretch faces and text. You have two honest options: <strong>crop first</strong> with the <a href="/image-cropper.html">Image Cropper</a> set to Landscape 16:9, then resize; or turn the aspect-ratio lock ON in the resizer so proportions are preserved (the output height will then not be exactly 720, and YouTube may crop it). Cropping first is the better result in almost every case.</p>
<h2>Common mistakes</h2>
<ul><li><strong>Important text at the very edges.</strong> On some screens YouTube overlays the video duration in the bottom-right corner — keep key text away from that corner.</li><li><strong>Designing at phone size.</strong> Thumbnails are judged tiny in search results but also large on TVs. Check your design zoomed out: if you cannot read it small, simplify it.</li><li><strong>Uploading a huge 4K image and letting YouTube handle it.</strong> Resizing yourself keeps text rendering under your control.</li></ul>
<h2>FAQ</h2><h3>What if my video is not 16:9?</h3><p>The thumbnail should still be 1280×720; design it as a standalone 16:9 graphic rather than a frame grab if your footage has a different shape.</p><h3>What format should the thumbnail be?</h3><p>JPG is the safe standard choice. Keep the file under YouTube's 2 MB thumbnail limit — run it through the <a href="/image-compressor.html">Image Compressor</a> if needed.</p><h3>Is the resizer free?</h3><p>Yes, with no account and no upload — processing happens in your browser.</p>"""),
}
for fn,(t,desc,body) in articles.items():
    w(f"blog/{fn}",layout(t,desc,f"/blog/{fn}",f'<div class="wrap"><h1>{t}</h1>{body}</div>'))

# sitemap
urls=["/"]+[f"/{p}" for p,_ ,_ in TOOLS]+["/all-tools.html","/about.html","/contact.html","/privacy-policy.html","/terms.html","/disclaimer.html"]+[f"/blog/{k}" for k in articles]
sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(f"<url><loc>{BASE}{u}</loc><changefreq>monthly</changefreq></url>" for u in urls)+"\n</urlset>"
w("sitemap.xml",sitemap)
print("pages",len(pages)+len(articles))
