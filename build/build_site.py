"""Build the site from build/template.html:  /index.html (English) and /es/index.html (Spanish).

Run from anywhere:   python build/build_site.py
Needs on this machine:
  - SRC: the club photo folder, sorted into the 01-05 subfolders
  - LOGO_SRC: the club logo PNG
  - COVER: the promo video cover frame
Everything else (partner logos, hall background, bracket art, promo video) is in build/src-logos.
"""
from PIL import Image, ImageOps
import os, re, shutil, hashlib, json, sys

HERE  = os.path.dirname(os.path.abspath(__file__))
OUT   = os.path.dirname(HERE)
LG    = os.path.join(HERE, 'src-logos')
SRC   = r'D:\Pictures\Kava Social Chess picture stuff\Website photo sort'   # moved off the Desktop 2026-09-09
LOGO_SRC = os.path.join(HERE, 'src-logos', 'club-logo.png')   # kept in the repo: the Desktop original is gone
COVER = r'D:\Desktop_Moved\Chess\Video Project kava Social Chess club\Kava Social Chess club night out!\Kava Social Chess club night out!-Cover.jpg'
DOMAIN = 'kavasocialchessclub.com'
URL = 'https://' + DOMAIN + '/'
sys.path.insert(0, HERE)
import i18n_es
import webp

for d in ['img', 'img/gallery', 'img/logos', 'media', 'es']:
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

sys.path.insert(0, os.path.join(OUT, 'tools'))
from grade import grade, sharpen   # the house look, shared with the recap photos (tools/grade.py)


def jpg(src, w, q, name):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im = sharpen(grade(im))
    im.save(os.path.join(OUT, 'img', name), 'JPEG', quality=q, optimize=True, progressive=True)
    webp.emit(im, os.path.join(OUT, 'img', name))
    return 'img/' + name, im.width / im.height

def png(src, w, name, square=False):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGBA')
    im = im.resize((w, w), Image.LANCZOS) if square else (im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im)
    im.save(os.path.join(OUT, 'img', name), 'PNG', optimize=True)
    webp.emit(im, os.path.join(OUT, 'img', name), lossless=True)   # flat logos stay pixel-exact
    return 'img/' + name

# ---------------- assets (written once, shared by both languages) ----------------
# while a holiday logo is up, img/logo.png is that logo and the regular one waits in img/logo-regular.png;
# the daily Tonight workflow puts it back after the holidays, so a build here must not overwrite either
_reg = 'logo-regular.png' if os.path.exists(os.path.join(OUT, 'img', 'logo-regular.png')) else 'logo.png'
png(LOGO_SRC, 224, _reg, square=True)
M = {'LOGO': 'img/logo.png'}
hero = [('HERO', os.path.join(LG, 'hero-crop.jpg'), 1000, 76, 'hero.jpg'), ('SOCIAL', 'Kava social chess girls.png', 1100, 80, 'social.jpg'), ('SOCIAL2', r'D:\Pictures\Kava\Battle for the Bay 2 (2026-11-15)\cropped\IMG_5554.jpg', 1100, 82, 'social2-bftb2.jpg'),
        ('STUDY', 'chrome_GRnR26LSto.png', 1100, 80, 'study.jpg'), ('COACH', 'chrome_q4UzvZj71T.png', 1100, 80, 'coach.jpg'),
        ('COACH2', 'Tournament Harold.jpg', 1100, 80, 'coach2.jpg'), ('SEASON', 'IMG_8373.jpg', 1200, 78, 'season.jpg'),
        ('SETUP', 'Kava social venue.png', 1400, 78, 'setup.jpg'), ('COACHGOOF', 'chrome_6xZgOTnRDj.png', 900, 82, 'coach-goof.jpg'), ('NIGHTPIC', r'D:\Pictures\Kava\Battle for the Bay 2 (2026-11-15)\cropped\IMG_5437-sunday-card.jpg', 1000, 82, 'sunday-bftb2.jpg')]   # Sunday card: the patio at Battle for the Bay 2, photo by Ava Grace
used = set()
for k, f, w, q, name in hero:
    M[k], _ = jpg(f if os.path.isabs(f) else os.path.join(SRC, f), w, q, name); used.add(f)
used.add('IMG_9978.jpg')
# desktop hero: the exact band the 1392x640 slot shows (aspect ~2.1), cut from the full-res crop so nothing upscales
_src = ImageOps.exif_transpose(Image.open(os.path.join(LG, 'hero-crop.jpg'))).convert('RGB')
_bh = int(_src.width / 2.11); _top = int((_src.height - _bh) * 0.62)
_band = _src.crop((0, _top, _src.width, _top + _bh)).resize((1600, round(1600 * _bh / _src.width)), Image.LANCZOS)
_band.save(os.path.join(OUT, 'img', 'hero-wide.jpg'), 'JPEG', quality=72, optimize=True, progressive=True)
webp.emit(_band, os.path.join(OUT, 'img', 'hero-wide.jpg')); M['HEROWIDE'] = 'img/hero-wide.jpg'
M['VENUE'], _ = jpg(os.path.join(LG, 'ksc-store.jpg'), 1400, 78, 'venue.jpg')
# the beginners page opens on a sharp, wide shot of the tiki tables (5967x3978 original).
# Called directly rather than through the hero list so the photo stays in the gallery too.
M['FIRSTNIGHT'], _ = jpg(os.path.join(SRC, 'IMG_1782.jpg'), 1800, 80, 'first-night.jpg')
M['NIGHTOUT'], _ = jpg(os.path.join(SRC, 'IMG_8373.jpg'), 1800, 78, 'night-out.jpg')
M['PARKYES'], _ = jpg(os.path.join(HERE, 'src-art', 'parking-yes.jpg'), 1200, 80, 'parking-yes.jpg')
M['PARKNO'], _ = jpg(os.path.join(HERE, 'src-art', 'parking-no.jpg'), 1200, 82, 'parking-no.jpg')
M['CROSS'] = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" '
              'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>')
M['CHECK'] = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
              'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>')
M['BG'], _ = jpg(os.path.join(LG, 'bg.jpg'), 1086, 66, 'bg.jpg')
M['VPOSTER'], _ = jpg(r'D:\Pictures\Kava\Battle for the Bay 2 (2026-11-15)\cropped\IMG_5584-square.jpg', 1080, 82, 'promo-poster-tiki.jpg')   # full tables under the tiki and the purple lights, photo by Ava Grace (5437 is the Sunday card)
for key, fn, out in [('L_MANASOTA', 'manasota.png', 'manasota.png'), ('L_TAMPA', 'tampa.png', 'tampa.png'), ('L_ORCA', 'orca.png', 'orca.png'),
                     ('L_ORLANDO', 'orlandocc.png', 'orlando.png'), ('L_STPETE', 'stpete.png', 'stpete.png'), ('L_OCA', 'orlandoassoc.png', 'orlando-assoc.png'), ('L_KSC', 'ksc1.png', 'kava-social-club.png'),
                     ('L_CLB', 'coachmate.png', 'coachmate.png'), ('L_BVILA', 'bvila.png', 'brandon-vila.png')]:
    M[key] = png(os.path.join(LG, fn), 400, 'logos/' + out)
for key, fn, out in [('TAB_ALL', 'all.png', 'bracket-all.png'), ('TAB_O1400', 'over-1400.png', 'bracket-over-1400.png'),
                     ('TAB_U1400', 'u1400.png', 'bracket-u1400.png'), ('TAB_U1000', 'u1000.png', 'bracket-u1000.png')]:
    M[key] = png(os.path.join(LG, fn), 900, out)
shutil.copy(os.path.join(LG, 'uschess.svg'), os.path.join(OUT, 'img', 'logos', 'uschess.svg')); M['L_USCHESS'] = 'img/logos/uschess.svg'
M['L_CHESSCOM'] = png(os.path.join(LG, 'chesscom.png'), 480, 'logos/chesscom.png')
M['L_HDLAN'] = 'img/logos/hd-lan.svg'   # HD Lan Gaming, kept as a drawing
M['L_VIBING'] = png(os.path.join(LG, 'vibing.png'), 480, 'logos/vibing.png')
shutil.copy(os.path.join(LG, 'c67-dark.svg'), os.path.join(OUT, 'img', 'logos', 'chess67.svg')); M['L_C67'] = 'img/logos/chess67.svg'
shutil.copy(os.path.join(LG, 'promo-web.mp4'), os.path.join(OUT, 'media', 'promo.mp4')); M['VIDEO'] = 'media/promo.mp4'
if os.path.exists(os.path.join(LG, 'promo-720.mp4')):
    shutil.copy(os.path.join(LG, 'promo-720.mp4'), os.path.join(OUT, 'media', 'promo-720.mp4')); M['VIDEO_SMALL'] = 'media/promo-720.mp4'
else:
    M['VIDEO_SMALL'] = 'media/promo.mp4'

# the 2026 year in review: a vertical video (media/recap-2026.mp4), announced at the top of the home page.
# Cover = its title card (build/src-art/recap-2026-cover.jpg), saved as is: it's designed art, not a photo to grade.
_rc = Image.open(os.path.join(HERE, 'src-art', 'recap-2026-cover.jpg')).convert('RGB')
for _w, _name, _q in ((720, 'recap-2026-poster.jpg', 82), (240, 'recap-2026-thumb.jpg', 84)):
    _im = _rc.resize((_w, round(_rc.height * _w / _rc.width)), Image.LANCZOS)
    _im.save(os.path.join(OUT, 'img', _name), 'JPEG', quality=_q, optimize=True, progressive=True)
    webp.emit(_im, os.path.join(OUT, 'img', _name))
M['RECAPPOSTER'], M['RECAPTHUMB'], M['RECAPVIDEO'] = 'img/recap-2026-poster.jpg', 'img/recap-2026-thumb.jpg', 'media/recap-2026.mp4'

# gallery: ordered by colour so neighbours sit together: Kava's purple and pink nights first, then warm tiki and gold rooms,
# then daylight tournaments, then the black-and-whites. Nothing is dropped; a reorder only changes the order.
LEAD = ['bodie.png', 'Kava social squad 2.png', 'kava chess night pic.png', 'Kava social night 1.jpg', 'IMG_1023.jpg', 'chrome_E9Ajt8XCgX.png', 'Group pictures.png', 'cade chess pic.png', 'stevo harold pics.png', 'Brian chess.jpg', 'that boi chess.png', 'IMG_1050.jpg', 'chess pic 2.png', 'chess kava cup.png', 'stevo wham.png', 'kava chess pic.png', 'kava winners.png', 'Kava social group 3.png', 'Kava social squad 1.png', 'Kava social group 2.png', 'IMG_1782.jpg', 'Kava social chess group 1.png', 'de584ff4-615b-411f-8875-7e090e25171d.jpg', 'IMG_3146.jpg', 'chrome_9G64Pix9uk.png', 'IMG_3826.jpg', 'Tournament Harold.jpg', 'Private chess lesson beginner.jpg', 'IMG_2081.jpg', 'kava social club.jpg', 'kava patio pic.png', 'Chess club night 2.jpg', 'IMG_9928.jpg', 'Chess club day 1.jpg', 'Chess club day 2.jpg', 'chrome_kBB8ZbYGYO.png', 'IMG_0777.jpg', 'IMG_0754.jpg', 'Kava social tourney 1.jpg', 'chrome_tZk5okpuL9.png', 'chrome_VrsoTxVSPa.png', 'IMG_5744.jpg', 'IMG_20250722_095938_329.jpg', 'IMG_0802.jpg', 'kava patio pics.png', 'IMG_5756_1.jpg', 'IMG_0759.jpg', 'chrome_UcVOKRsgRZ.png', 'chess girls.jpg', 'vegas 2025.png', 'benji smile chess.png', '30 bday.jpg', 'chess club orlando.png', 'IMG_9764.jpg', 'kava vs orlando 4.png', 'Taylor chess.jpg', '20250126_132650.jpg', '20250126_145627.jpg', '20250126_155238.jpg', '20250126_160635.jpg', 'maddie chess.webp', 'chrome_6DdiixDQtF.png', 'DSC03940.jpg', 'IMG_20250722_095938_496.jpg']
BLOCK = {'20250318_210927.jpg', 'IMG_4350.jpg', 'Kava social store front.webp'}  # storefront already leads chapter 09
alts = {'01 Club nights': ('A club night at Kava Social Chess Club in Bradenton', 'nights'),
        '02 Club events and group photos': ('Kava Social Chess Club members at a club event', 'events'),
        '03 Tournaments and travel': ('Kava Social Chess Club members at a tournament', 'travel'),
        '04 Venue': ('The club patio at Kava Social in downtown Bradenton', 'venue'),
        '05 Trophies and awards': ('Trophies won at Kava Social Chess Club events', 'trophies')}
used.discard('Tournament Harold.jpg')
def rank(f): return (LEAD.index(f), '') if f in LEAD else (len(LEAD), f.lower())
seen, tiles = set(), []
for folder in sorted(alts):
    for f in sorted(os.listdir(os.path.join(SRC, folder))):
        if f in used or f in BLOCK: continue
        p = os.path.join(SRC, folder, f); hsh = hashlib.md5(open(p, 'rb').read()).hexdigest()
        if hsh in seen: continue
        seen.add(hsh); tiles.append((f, p, alts[folder][0], alts[folder][1], hsh[:6]))
tiles.sort(key=lambda t: rank(t[0]))

# Battle for the Bay 2 joins the gallery right after the six photos shown first: the best of Ava Grace's, players and groups first.
# Numbers are the photo page's own (img/photos/bftb2/NN-*.jpg), already edited by her, so they are not graded again.
FEATURE = ['01', '69', '49', '57', '45', '32', '65', '21', '24', '30', '59', '37']   # open rows: both groups, then three game shots
_bay = next(g for g in json.load(open(os.path.join(OUT, 'galleries.json'), encoding='utf-8'))['galleries'] if g['id'] == 'battle-for-the-bay-2')
_bay = {os.path.basename(ph['img'])[:2]: ph for ph in _bay['photos']}
feature = []
for n in FEATURE:
    ph = _bay[n]; p = os.path.join(OUT, ph['img'])
    alt = 'Battle for the Bay 2: ' + ph['alt']
    i18n_es.RAW.append(('alt="%s"' % alt, 'alt="Battle for the Bay 2: %s"' % ph['alt_es']))
    feature.append((None, p, alt, 'events', hashlib.md5(open(p, 'rb').read()).hexdigest()[:6]))
tiles = tiles[:6] + feature + tiles[6:]   # the club's own photos keep the top; the new ones come first after them

def plain_jpg(src, w, q, name):
    im = Image.open(src).convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, 'img', name), 'JPEG', quality=q, optimize=True, progressive=True)
    webp.emit(im, os.path.join(OUT, 'img', name))
    return 'img/' + name, im.width / im.height

GALLERY_OPEN = 6       # photos shown before the show-all button; the rest are one tap away
gal = ''
made = set()
for i, (f, p, alt, cat, hsh) in enumerate(tiles):
    # position + content hash: a reorder changes the name, so no browser keeps showing the old photo
    path, ar = (plain_jpg if f is None else jpg)(p, 720, 80 if f is None else 74, 'gallery/%02d-%s.jpg' % (i + 1, hsh))
    made.add(os.path.basename(path)); made.add(os.path.basename(path)[:-4] + '.webp')
    lazy = '' if i < 10 else ' loading="lazy"'
    hide = ' hidden' if i >= GALLERY_OPEN else ''   # the rest appear behind the show-all button
    gal += '\n      <img src="%s" alt="%s" data-cat="%s" data-ar="%s"%s%s>' % (path, alt, cat, round(ar, 4), lazy, hide)
for _old in os.listdir(os.path.join(OUT, 'img', 'gallery')):
    if _old not in made: os.remove(os.path.join(OUT, 'img', 'gallery', _old))

# the clause art and the night photos are written by other hands, so catch them here
_swept = webp.convert_dir(os.path.join(OUT, 'img'))

# favicon: cream knight on scarlet, built by hand for legibility at 16px (img/favicon*.png)

# ---------------- page assembly ----------------
def build_nights_newsletter():
    # one definition of the signup, shared with the recap pages
    import build_nights
    return build_nights.NEWSLETTER


def hall(es):
    """The hall of fame page, written from champions.json in the page's own language."""
    doc = json.load(open(os.path.join(OUT, 'champions.json'), encoding='utf-8'))
    t = (lambda en, sp: sp) if es else (lambda en, sp: en)
    def bracket(b):
        if not es:
            return b[0].upper() + b[1:]
        return re.sub(r'(?i)^over ', 'Más de ', b).replace('U', 'Sub-', 1) if b[0] in 'oOU' else b
    rows = []
    for s in doc['seasons']:
        champs = ''.join('<li><span class="m">%s</span><b class="d">%s</b></li>' % (bracket(b), n) for b, n in s['champions'])
        rows.append('<li><div><a class="d hs" href="https://ladder.kavasocialchessclub.com/season-%d.html" target="_blank" rel="noopener">%s %d</a>'
                    '<div class="m hy">%s</div></div><ul class="hc">%s</ul></li>'
                    % (s['no'], t('Season', 'Temporada'), s['no'], s['years'], champs))
    battles = ''
    if doc.get('battles'):
        battles = ('<h2 class="d sub">%s</h2><ul class="hof">%s</ul>' % (t('Club battles', 'Batallas de clubes'), ''.join(
            '<li><div><div class="d hs">%s</div><div class="m hy">%s</div></div><p class="body">%s</p></li>'
            % (b['title'], b['date'], b[t('result', 'result_es')] if es and b.get('result_es') else b['result']) for b in doc['battles'])))
    return ('<main class="wrap page">\n  <div class="phead">\n    <div class="m lbl">%s</div>\n    <h1 class="d">%s</h1>\n'
            '    <p class="body lead">%s</p>\n  </div>\n  <ul class="hof">%s</ul>\n  %s\n'
            '  <p class="body sm" style="margin-top:28px;color:var(--ink-3)">%s</p>\n'
            '  <div class="pfoot">\n    <p class="body">%s</p>\n'
            '    <div class="cta"><a class="btn btn-p" href="https://ladder.kavasocialchessclub.com/" target="_blank" rel="noopener">%s<i class="disc">{{ARROW}}</i></a>'
            '<a class="btn btn-s" href="{{HOME}}#events">%s<i class="disc">{{ARROW}}</i></a></div>\n  </div>\n</main>\n'
            % (t('Chess league in Bradenton', 'Liga de ajedrez en Bradenton'),
               t('Hall of fame', 'Salón de la fama'),
               t('Every season ends with a champion in each bracket. These are their names.',
                 'Cada temporada termina con un campeón en cada bracket. Estos son sus nombres.'),
               ''.join(rows), battles,
               t('Seasons 1 to 7 are reconstructed from the club\'s game records. Tap a season for its final standings.',
                 'Las temporadas 1 a 7 se reconstruyeron a partir de los registros de partidas del club. Toca una temporada para ver su tabla final.'),
               # the season after the last one crowned: counted, so it cannot go stale
               t('Season %d is being played now. Your name could be next.', 'La temporada %d se está jugando ahora. Tu nombre puede ser el próximo.')
                 % (max(x['no'] for x in doc['seasons']) + 1),
               t('See this season\'s standings', 'Ver la tabla de esta temporada'),
               t('See the next league night', 'Ver la próxima noche de liga')))


GAL_SCRIPT = r'''<script>
(function(){
  document.querySelectorAll(".evgal").forEach(function(sec){
  var gal=sec.querySelector(".gal"), imgs=[].slice.call(gal.querySelectorAll("img")), more=sec.querySelector(".galmore");
  function shown(){ return imgs.filter(function(im){ return !im.hidden && !im.dataset.trim; }); }
  // justified rows like the home page, but every row is sized to fit its photos exactly, so none is stretched or cut
  function layout(){
    var W=gal.clientWidth, G=4, rowIdx=0;
    function tgt(i){ return W<600?(i?200:240):(W<900?(i?240:320):(i?300:430)); }   // taller than the home page: these photos are the point of the page
    if(!W) return;
    var row=[], sum=0;
    function flush(h,last){
      var used=0;
      row.forEach(function(im,i){
        var ar=parseFloat(im.getAttribute("data-ar"))||1.5;
        var w=(i===row.length-1&&!last)?(W-G*(row.length-1)-used):Math.floor(ar*h);
        used+=w; im.style.width=w+"px"; im.style.height=Math.round(h)+"px";
      });
      row=[]; sum=0; rowIdx++;
    }
    imgs.forEach(function(im){ delete im.dataset.trim; im.style.display=""; });
    var vis=shown(), trimming=more&&!more.hidden;
    vis.forEach(function(im,idx){
      var ar=parseFloat(im.getAttribute("data-ar"))||1.5;
      row.push(im); sum+=ar;
      var target=tgt(rowIdx), h=(W-G*(row.length-1))/sum;
      if(W<600 && idx<2){ flush(h,false); return; }   // phones: the opening pair each get a full-width row
      if(rowIdx===0){ if(row.length===2){ flush(h,false); } else if(idx===vis.length-1){ flush(Math.min(h,target),true); } return; }
      if(h<=target){ flush(h,false); }
      else if(idx===vis.length-1){
        if(trimming && row.length<3){ row.forEach(function(r){ r.dataset.trim="1"; r.style.display="none"; }); row=[]; sum=0; }
        else flush(Math.min(h,target*1.15),true);
      }
    });
  }
  var raf=null;
  function relayout(){ cancelAnimationFrame(raf); raf=requestAnimationFrame(layout); }
  window.addEventListener("resize",relayout); window.addEventListener("load",relayout);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(relayout);
  if(window.ResizeObserver) new ResizeObserver(relayout).observe(gal);
  layout();
  if(more){ if(!imgs.some(function(im){return im.hidden;})) more.hidden=true;
    more.addEventListener("click",function(){ imgs.forEach(function(im){ im.hidden=false; delete im.dataset.trim; im.style.display=""; }); more.hidden=true; relayout(); }); }
  [60,250,800,2000].forEach(function(t){ setTimeout(relayout,t); });
  // the viewer shows the full-size copy, not the grid thumbnail
  var lb=sec.querySelector(".lb"), lbImg=lb.querySelector("img"), lbCount=lb.querySelector(".lbc"), lbCap=lb.querySelector(".lbt"), at=0;
  function show(i){ at=(i+imgs.length)%imgs.length; lbImg.src=imgs[at].getAttribute("data-full")||imgs[at].currentSrc||imgs[at].src; lbImg.alt=imgs[at].alt; lbCap.textContent=imgs[at].alt; lbCount.textContent=(at+1)+" / "+imgs.length; }
  function open(i){ show(i); lb.classList.add("open"); document.body.style.overflow="hidden"; }
  function close(){ lb.classList.remove("open"); document.body.style.overflow=""; }
  gal.addEventListener("click",function(e){ var im=e.target.closest("img"); if(im) open(imgs.indexOf(im)); });
  lb.querySelector(".close").addEventListener("click",close);
  lb.querySelector(".prev").addEventListener("click",function(){show(at-1);});
  lb.querySelector(".next").addEventListener("click",function(){show(at+1);});
  lb.addEventListener("click",function(e){ if(e.target===lb) close(); });
  document.addEventListener("keydown",function(e){ if(!lb.classList.contains("open")) return; if(e.key==="Escape") close(); else if(e.key==="ArrowLeft") show(at-1); else if(e.key==="ArrowRight") show(at+1); });
  var tx=null;
  lb.addEventListener("touchstart",function(e){tx=e.touches[0].clientX;},{passive:true});
  lb.addEventListener("touchend",function(e){ if(tx===null) return; var dx=e.changedTouches[0].clientX-tx; tx=null; if(Math.abs(dx)>40) show(dx<0?at+1:at-1); },{passive:true});
  });
})();
</script>'''
GAL_OPEN = 10 ** 6   # every photo shows at once; no show-all button (Harold, 2026-11-18)


def photos(es):
    """The event photo galleries, from galleries.json, laid out like the home page's photos."""
    import html as _h
    e = lambda s: _h.escape(s or '', quote=True)
    t = (lambda en, sp: sp) if es else (lambda en, sp: en)
    doc = json.load(open(os.path.join(OUT, 'galleries.json'), encoding='utf-8'))
    MON = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    MON_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    arrow = ('<i class="disc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
             'stroke-linejoin="round"><path d="M5 12h14M13 5l7 7-7 7"/></svg></i>')
    secs = []
    for g in doc['galleries']:
        y, m, d = (int(x) for x in g['date'].split('-'))
        when = ('%d de %s de %d' % (d, MON[m - 1], y)) if es else ('%d %s %d' % (d, MON_EN[m - 1], y))
        # the opening pair is shown large, so it loads the full-size copies; the rest are thumbnails
        tiles = ''.join(
            '\n      <img src="%s" data-full="/%s" alt="%s" data-ar="%s" width="%d" height="%d"%s%s>'
            % (p['img'] if i < 2 else p['thumb'], p['img'], e(p['alt_es'] if es else p['alt']), round(p['tw'] / p['th'], 4), p['tw'], p['th'],
               '' if i < 8 else ' loading="lazy"', ' hidden' if i >= GAL_OPEN else '')
            for i, p in enumerate(g['photos']))
        recap = '/%s/%s/' % ('es/noches' if es else 'nights', g['date'])
        has_recap = os.path.exists(os.path.join(OUT, 'nights', g['date'], 'index.html'))
        secs.append(
            '<section class="evgal" id="%s">'
            '<figure class="evcover"><img src="%s" alt="%s" width="2000" height="1125" decoding="async" fetchpriority="high">'
            '<figcaption class="evover"><h2 class="d">%s</h2><div class="m evdate">%s</div>'
            '<a class="evmark m" href="%s" target="_blank" rel="noopener">%s%s %s</a></figcaption></figure>'
            '<div class="evhead"><p class="body lead">%s</p>'
            '<p class="evcredit m">%s <a href="%s" target="_blank" rel="noopener">%s</a></p>%s</div>'
            '<div class="gal">%s\n    </div>'
            '<div class="galfoot"><p class="cap">%s</p><button type="button" class="btn btn-s galmore">%s%s</button></div>'
            '<div class="lb" role="dialog" aria-modal="true" aria-label="%s">'
            '<button type="button" class="close" aria-label="%s">&#10005;</button>'
            '<button type="button" class="prev" aria-label="%s">&#8249;</button><img alt="">'
            '<button type="button" class="next" aria-label="%s">&#8250;</button><div class="cap evlbcap"><span class="lbt"></span><b class="lbc"></b></div></div>'
            '</section>'
            % (e(g['id']), g['cover'], e(g['cover_alt_es'] if es else g['cover_alt']),
               e(g['title_es'] if es else g['title']), when, e(g['credit_url']),
               ('<img class="evav" src="%s" alt="" width="88" height="88">' % g['credit_logo']) if g.get('credit_logo') else '',
               t('Photos by', 'Fotos de'), e(g['credit']),
               e(g['dek_es'] if es else g['dek']), t('📸 Photos by', '📸 Fotos de'), e(g['credit_url']), e(g['credit']),
               ('<p class="evrecap"><a class="btn btn-s" href="%s">%s%s</a></p>' % (recap, t('Read the recap', 'Leer la crónica'), arrow)) if has_recap else '',
               tiles, t('Tap any photo to see it full size, then swipe or use the arrows.', 'Toca cualquier foto para verla en grande y desliza o usa las flechas.'),
               t('Show all %d photos', 'Ver las %d fotos') % len(g['photos']), arrow,
               t('Photo viewer', 'Visor de fotos'), t('Close', 'Cerrar'), t('Previous', 'Anterior'), t('Next', 'Siguiente')))
    style = ('<style>.photos .evgal{margin-top:56px}.photos .evgal+.evgal{margin-top:96px;padding-top:48px;border-top:1px solid var(--rule-2)}'
             '.evcover{margin:0;position:relative}.evcover::after{content:"";position:absolute;inset:0;border-radius:4px;background:radial-gradient(ellipse at center,rgba(8,8,9,.5),rgba(8,8,9,.25) 60%,rgba(8,8,9,.55));pointer-events:none}.evover{position:absolute;inset:0;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px;color:#fff;text-shadow:0 2px 18px rgba(0,0,0,.5)}.evover h2{font-size:clamp(30px,5.4vw,78px);color:#fff;margin:0}.evdate{margin-top:14px;color:#fff;letter-spacing:.24em}.evmark{position:absolute;left:0;right:0;bottom:clamp(14px,3vw,34px);display:flex;flex-direction:column;align-items:center;gap:12px;color:#fff;letter-spacing:.22em;font-size:12px}.evmark:hover{color:var(--cream)}.evcover .evav{width:clamp(36px,3.6vw,52px);height:clamp(36px,3.6vw,52px);aspect-ratio:1;max-width:none;border-radius:22%;object-fit:cover;display:block;box-shadow:0 0 0 1px rgba(255,255,255,.35),0 4px 14px rgba(0,0,0,.35)}.evcover img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:4px}'
             '.evhead{margin-top:28px;max-width:52rem}.evhead h2{font-size:clamp(34px,4.4vw,60px);margin-top:14px}'
             '.evhead .lead{margin-top:18px;font-size:21px;color:var(--ink);line-height:1.55}'
             '.evcredit{margin-top:18px;color:var(--ink-2)}.evcredit a{color:var(--cream);border-bottom:2px solid var(--scarlet)}'
             '.evcredit a:hover{color:var(--scarlet)}.evrecap{margin-top:22px}.evlbcap{display:flex;flex-direction:column;gap:6px;padding:0 70px}.evlbcap .lbt{font-family:var(--fs);font-size:17px;letter-spacing:0;color:var(--cream)}.evgal .gal img[hidden]{display:none}.evgal .galmore[hidden]{display:none}'
             '.evgal .gal img{height:170px;width:auto}'
             # phones: a portrait cover, so the title, the date and the credit each have their own room (last, so it wins)
             '@media (max-width:600px){.evcover img{aspect-ratio:4/5}.evover{justify-content:flex-start;padding-top:22%}'
             '.evover h2{font-size:clamp(30px,10vw,46px);line-height:1}.evdate{margin-top:12px;font-size:11px;letter-spacing:.2em}'
             '.evmark{font-size:10px;letter-spacing:.2em;bottom:22px;gap:10px}.evcover .evav{width:44px;height:44px}'
             '.evlbcap{padding:0 16px}}'
             '</style>')
    return ('<main class="wrap page photos">%s<div class="phead"><div class="m lbl">%s</div><h1 class="d">%s</h1>'
            '<p class="body lead">%s</p></div>%s</main>%s'
            % (style, t('Photos', 'Fotos'), t('Event photos', 'Fotos de eventos'),
               t('Club battles, tournaments and big nights, shot by the photographers who were there. Every photo stays credited to them.',
                 'Batallas entre clubes, torneos y noches grandes, fotografiadas por quienes estuvieron ahí. Cada foto lleva el crédito de su fotógrafo.'),
               ''.join(secs), GAL_SCRIPT))


TEMPLATE =open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
# the 2026 year in review comes off the home page on 1 January 2027 (the page also hides it in the browser from midnight,
# and the Tonight workflow strips it from the built pages on its first run that day)
import datetime as _dt, zoneinfo as _zi
if _dt.datetime.now(_zi.ZoneInfo('America/New_York')).date() >= _dt.date(2027, 1, 1):
    TEMPLATE = re.sub(r'<!--recap-->.*?<!--/recap--><script>.*?</script>', '', TEMPLATE, flags=re.S)
# the sub-pages: English slug -> (Spanish slug, body file)
PAGES = {
    'code-of-conduct': ('es/codigo-de-conducta', 'conduct.html'),
    'beginners': ('es/principiantes', 'beginners.html'),
    'lessons': ('es/clases', 'lessons.html'),
    'calendar': ('es/calendario', None),   # assembled from the home page's calendar chapter
    'merch': ('es/merch', 'merch.html'),
    'alcohol-free-night-out': ('es/noche-sin-alcohol', 'nightout.html'),
    'parking': ('es/estacionamiento', 'parking.html'),
    'hall-of-fame': ('es/salon-de-la-fama', None),   # written by hall() from champions.json
    'photos': ('es/fotos', None),   # written by photos() from galleries.json
}
# /nights/ and /es/noches/ come from build_nights.py; they are listed here so the language switch and sitemap know them
PAGES_ALL = dict(PAGES, nights='es/noches')


def es_links(html):
    """Point the page links at their Spanish twins."""
    for en, es in PAGES_ALL.items():
        es = es[0] if isinstance(es, tuple) else es
        html = html.replace('href="/%s/"' % en, 'href="/%s/"' % es)
    return html


DISCORD = 'https://discord.gg/sYCb7RnTgZ'
GOATCOUNTER = 'kavasocialchessclub'      # the site's code at goatcounter.com, e.g. 'kavachess'; empty = no counter
COUNTER = ('<script data-goatcounter="https://%s.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' % GOATCOUNTER) if GOATCOUNTER else ''
TEMPLATE = TEMPLATE.replace('{{COUNTER}}', COUNTER)   # before the shared blocks are cut out of it
TEMPLATE = TEMPLATE.replace('{{NEWSLETTER}}', build_nights_newsletter())
_head_end = TEMPLATE.index('</style>') + len('</style>')
STYLE = TEMPLATE[:_head_end]
MAST = TEMPLATE[TEMPLATE.index('<!-- ============ MASTHEAD ============ -->'):TEMPLATE.index('<!-- ============ HERO ============ -->')]
FOOT = TEMPLATE[TEMPLATE.index('<!-- ============ FOOTER ============ -->'):]
CAL = TEMPLATE[TEMPLATE.index('<!-- ============ 03 WHAT\'S ON'):TEMPLATE.index('<!-- ============ 04 WATCH')]
CAL = re.sub(r'<div class="chhead">.*?</div>\s*', '', CAL, count=1, flags=re.S)
CAL = CAL.replace('class="ch" id="events"', 'class="ch cal" id="events"').replace('<h2 class="d h2 rv">This month at the club</h2>', '<h1 class="d h2 rv">This month at the club</h1>')
CAL = '<main class="wrap page">' + CAL + '</main>'
BOOKED = json.load(open(os.path.join(OUT, 'events.json'), encoding='utf-8')).get('events', [])
addr = {"@type": "PostalAddress", "streetAddress": "540 13th St W", "addressLocality": "Bradenton", "addressRegion": "FL", "postalCode": "34205", "addressCountry": "US"}
place = {"@type": "Place", "name": "Kava Social Club", "address": "540 13th St W, Bradenton, FL 34205"}
FREE = {"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock", "url": "https://kavasocialchessclub.com/beginners/", "description": "No dues; order one item from the bar"}
adobe = {"@type": "Place", "name": "Adobe Kava", "address": {"@type": "PostalAddress", "streetAddress": "1302 13th Ave W", "addressLocality": "Bradenton", "addressRegion": "FL", "postalCode": "34205", "addressCountry": "US"}}

def build_page(lang):
    es = (lang == 'es')
    prefix = '../' if es else ''
    page_url = URL + ('es/' if es else '')
    h = TEMPLATE.replace('{{GALLERY}}', gal)
    # the month grid, the phone list, the legend and the day drawer live on /calendar/ only
    h = re.sub(r'\s*<div class="calhead">.*?<aside class="side" id="calSide".*?</aside>', '', h, count=1, flags=re.S)
    h = h.replace('{{GALLERY_MORE}}', ('Ver las %d fotos' if es else 'Show all %d photos') % len(tiles))
    h = h.replace('{{NIGHTS_URL}}', '../nights.json' if es else 'nights.json').replace('{{DEPTH}}', '../' if es else '')
    for k, v in M.items(): h = h.replace('{{%s}}' % k, v)
    assert '{{' not in h, 'unreplaced placeholder'
    h = webp.picturize(h, OUT)
    if es:
        h = es_links(i18n_es.localize(h))
        # asset paths relative to /es/
        h = re.sub(r'(src|srcset|href|poster)="(img/|media/)', lambda m: '%s="%s%s' % (m.group(1), prefix, m.group(2)), h)
        h = h.replace('url(img/', 'url(../img/')
    # placeholders still pending from Harold: Google place ID (review link), Yelp URL
    if es:
        # language switch: mark ES active, load booked events from the site root
        h = h.replace('<a class="on" href="/">EN</a><a href="/es/">ES</a>', '<a href="/">EN</a><a class="on" href="/es/">ES</a>')
        h = h.replace('var EVENTS_URL="events.json";', 'var EVENTS_URL="../events.json";')
        h = h.replace('var REVIEWS_URL="reviews.json", MANUAL_URL="reviews-manual.json";', 'var REVIEWS_URL="../reviews.json", MANUAL_URL="../reviews-manual.json";')

    title = i18n_es.META['title'] if es else 'Kava Social Chess Club — Bradenton, FL'
    desc = i18n_es.META['desc'] if es else ("Bradenton's social chess club. Sundays and Tuesdays 8PM–midnight at Kava Social Club, 540 13th St W. "
                                            "Every level welcome, 21+, US Chess affiliate. Se habla español.")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": URL + "#site", "url": URL, "name": "Kava Social Chess Club", "alternateName": "Kava Social Chess", "inLanguage": ["en", "es"]},
        {"@type": "SportsClub", "@id": URL + "#club", "name": "Kava Social Chess Club", "url": page_url, "logo": URL + "img/logo.png", "image": URL + "img/hero.jpg",
         "description": desc, "foundingDate": "2021", "telephone": "+1-786-250-8993", "email": "kavasocialchess@gmail.com", "address": addr,
         "geo": {"@type": "GeoCoordinates", "latitude": 27.4958, "longitude": -82.5720},
         "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Sunday", "Tuesday"], "opens": "20:00", "closes": "23:59"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Thursday", "opens": "20:00", "closes": "23:00"}],
         "sameAs": ["https://www.instagram.com/kavasocialchessclub/", "https://www.facebook.com/KavaSocialChessClub", "https://www.meetup.com/kava-social-chess-club-bradenton/",
                    "https://chess67.com/club/kava-social-chess-club", "https://new.uschess.org/user/132555/affiliates/3151294",
                    "https://ladder.kavasocialchessclub.com/", "https://www.yelp.com/biz/kava-social-chess-club-bradenton"],
         "location": {"@type": "Place", "name": "Kava Social Club", "url": "https://www.thekavasocialclub.com/", "address": addr},
         "knowsLanguage": ["en", "es"]},
        {"@type": "Event", "name": ("Kava Social Chess Club — noche de domingo" if es else "Kava Social Chess Club — Sunday night"),
         "description": ("Cada domingo de 8PM a medianoche: un domingo es social y el siguiente es noche de liga. Todos los niveles, 21+." if es
                         else "Every Sunday 8PM to midnight: one Sunday is social free play, the next is league night. Every level welcome, 21+."),
         "startDate": "2026-08-30T20:00:00-04:00", "endDate": "2026-08-30T23:59:00-04:00",
         "eventSchedule": {"@type": "Schedule", "byDay": "https://schema.org/Sunday", "startTime": "20:00", "endTime": "23:59", "repeatFrequency": "P1W", "startDate": "2026-08-30"},
         "eventStatus": "https://schema.org/EventScheduled", "image": URL + "img/sunday.jpg", "offers": FREE,
         "location": place, "organizer": {"@id": URL + "#club"}, "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "typicalAgeRange": "21-"},
        {"@type": "Event", "name": ("Kava Social Chess Club — noche de estudio (martes)" if es else "Kava Social Chess Club — Tuesday study night"),
         "description": ("Cada martes de 8PM a medianoche: la sala trabaja libros, problemas y partidas de grandes maestros en conjunto. 21+." if es
                         else "Every Tuesday 8PM to midnight: the room works through books, puzzles and grandmaster games together. 21+."),
         "startDate": "2026-09-01T20:00:00-04:00", "endDate": "2026-09-01T23:59:00-04:00",
         "eventSchedule": {"@type": "Schedule", "byDay": "https://schema.org/Tuesday", "startTime": "20:00", "endTime": "23:59", "repeatFrequency": "P1W", "startDate": "2026-09-01"},
         "eventStatus": "https://schema.org/EventScheduled", "image": URL + "img/study.jpg", "offers": FREE,
         "location": place, "organizer": {"@id": URL + "#club"}, "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "typicalAgeRange": "21-"},
        {"@type": "Event", "name": ("Kava Social Chess Club — noche de estudio intermedio+ (jueves)" if es else "Kava Social Chess Club — Intermediate+ study night (Thursday)"),
         "description": ("Jueves de 8 a 11PM en Adobe Kava, para jugadores intermedios en adelante. No es una noche abierta: escríbele a Harold primero. 21+." if es
                         else "Thursdays 8 to 11PM at Adobe Kava, for intermediate players and up. Not a drop-in night: message Harold first. 21+."),
         "startDate": "2026-09-10T20:00:00-04:00", "endDate": "2026-09-10T23:00:00-04:00",
         "eventSchedule": {"@type": "Schedule", "byDay": "https://schema.org/Thursday", "startTime": "20:00", "endTime": "23:00", "repeatFrequency": "P1W", "startDate": "2026-09-10"},
         "eventStatus": "https://schema.org/EventScheduled", "image": URL + "img/study.jpg", "offers": FREE,
         "location": adobe, "organizer": {"@id": URL + "#club"}, "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "typicalAgeRange": "21-"}]}
    for ev in booked_ld(es):
        ld['@graph'].append(ev)
    q = lambda s: s.replace('"', '&quot;')
    head = ('<!doctype html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n' % lang +
            '<title>' + title + '</title>\n<meta name="description" content="' + q(desc) + '">\n'
            '<link rel="canonical" href="' + page_url + '">\n'
            '<link rel="alternate" hreflang="en" href="' + URL + '">\n<link rel="alternate" hreflang="es" href="' + URL + 'es/">\n<link rel="alternate" hreflang="x-default" href="' + URL + '">\n'
            '<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" href="' + prefix + 'img/favicon-v4-32.png" sizes="32x32" type="image/png">\n<link rel="icon" href="' + prefix + 'img/favicon-v4-192.png" sizes="192x192" type="image/png">\n<link rel="apple-touch-icon" href="' + prefix + 'img/favicon-v4-180.png">\n'
            '<meta property="og:site_name" content="Kava Social Chess Club">\n<meta property="og:type" content="website">\n<meta property="og:title" content="' + title + '">\n<meta property="og:description" content="' + q(desc) + '">\n'
            '<meta property="og:url" content="' + page_url + '">\n<meta property="og:image" content="' + URL + 'img/hero.jpg">\n<meta property="og:locale" content="' + ('es_US' if es else 'en_US') + '">\n'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="theme-color" content="#0C0D0E">\n<link rel="preload" as="image" href="' + prefix + 'img/hero-wide.webp" type="image/webp" media="(min-width:1101px)">\n<link rel="preload" as="image" href="' + prefix + 'img/hero.webp" type="image/webp" media="(max-width:1100px)">\n'
            '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n')
    body = re.sub(r'^<title>[^<]*</title>\n', '', h)
    cut = body.index('</style>') + len('</style>')
    doc = head + body[:cut] + '\n</head>\n<body>' + body[cut:] + '\n</body>\n</html>\n'
    out = os.path.join(OUT, 'es', 'index.html') if es else os.path.join(OUT, 'index.html')
    open(out, 'w', encoding='utf-8').write(doc)
    return os.path.getsize(out) // 1024

ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
         'stroke-linejoin="round"><path d="M5 12h14M13 5l7 7-7 7"/></svg>')


def booked_ld(es):
    """Event entities for the booked one-offs that are still ahead."""
    import datetime
    today = datetime.date.today().isoformat()
    out = []
    for e in BOOKED:
        if e.get('date', '') < today or e.get('type') == 'closed':
            continue
        name = (e.get('title_es') if es else None) or e.get('title', '')
        note = (e.get('note_es') if es else None) or e.get('note', '')
        loc = ({"@type": "Place", "name": e['venue'], "address": e.get('addr', e['venue'])} if e.get('venue') else place)
        ev = {"@type": "Event", "name": "Kava Social Chess Club: " + name, "startDate": e['date'], "endDate": e['date'], "description": note,
              "image": URL + "img/hero-wide.jpg",
              "location": loc, "organizer": {"@id": URL + "#club"},
              "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled"}
        if e.get('url'):
            ev['url'] = e['url']
        if e.get('age'):
            ev['typicalAgeRange'] = e['age'].replace('+', '-')
        out.append(ev)
    return out


def build_subpage(lang, slug_en, meta):
    """One sub-page and its Spanish twin, sharing the site's masthead, styles and footer."""
    es = (lang == 'es')
    slug_es, body_file = PAGES[slug_en]
    slug = slug_es if es else slug_en
    depth = '../../' if es else '../'
    page_url = URL + slug + '/'
    home = '/es/' if es else '/'
    page = (hall(es) if slug_en == 'hall-of-fame' else photos(es) if slug_en == 'photos' else
            open(os.path.join(HERE, body_file), encoding='utf-8').read() if body_file else CAL)

    body = MAST + page + FOOT
    btn = ('<a class="btn btn-p" href="%s" target="_blank" rel="noopener">Join the Discord<i class="disc">%s</i></a>'
           % (DISCORD, ARROW)) if DISCORD else ''
    body = body.replace('{{DISCORD_BTN}}', btn).replace('{{HOME}}', home).replace('{{ARROW}}', ARROW)
    body = body.replace('var EVENTS_URL="events.json";', 'var EVENTS_URL="%sevents.json";' % depth)
    for k, v in M.items():
        body = body.replace('{{%s}}' % k, v)
    assert '{{' not in body, 'unreplaced placeholder on ' + slug
    switch = '<a class="on" href="/">EN</a><a href="/es/">ES</a>'
    if es:
        body = es_links(i18n_es.localize(body))
        body = body.replace(switch, '<a href="/%s/">EN</a><a class="on" href="/%s/">ES</a>' % (slug_en, slug_es))
    else:
        body = body.replace(switch, '<a class="on" href="/%s/">EN</a><a href="/%s/">ES</a>' % (slug_en, slug_es))
    # the masthead's in-page anchors have to point back at the home page from here
    body = re.sub(r'href="#([a-z0-9]+)"', lambda m: 'href="%s#%s"' % (home, m.group(1)), body)
    # away from the home page, the Calendar link is the calendar page
    body = body.replace('href="%s#events"' % home, 'href="/%s/"' % ('es/calendario' if es else 'calendar'))
    body = webp.picturize(body, OUT)
    body = re.sub(r'(src|srcset|href|poster)="(img/|media/)', lambda m: '%s="%s%s' % (m.group(1), depth, m.group(2)), body)
    body = body.replace('url(img/', 'url(%simg/' % depth)

    title = meta['title_es' if es else 'title']
    desc = meta['desc_es' if es else 'desc']
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": page_url, "description": desc,
         "isPartOf": {"@type": "WebSite", "url": URL}, "publisher": {"@id": URL + "#club"}, "inLanguage": lang}]}
    for ev in booked_ld(es):
        ld['@graph'].append(ev)
    faq = re.findall(r'<details><summary>(.*?)</summary><p class="body">(.*?)</p></details>', body)
    if faq:
        import html as _html
        plain = lambda t: _html.unescape(re.sub(r'<[^>]+>', '', t))
        ld["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in faq]})
    q = lambda t: t.replace('"', '&quot;')
    head = ('<!doctype html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n' % lang +
            '<title>' + title + '</title>\n<meta name="description" content="' + q(desc) + '">\n'
            '<link rel="canonical" href="' + page_url + '">\n'
            '<link rel="alternate" hreflang="en" href="' + URL + slug_en + '/">\n'
            '<link rel="alternate" hreflang="es" href="' + URL + slug_es + '/">\n'
            '<link rel="alternate" hreflang="x-default" href="' + URL + slug_en + '/">\n'
            '<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" href="' + depth + 'img/favicon-v4-32.png" sizes="32x32" type="image/png">\n'
            '<link rel="icon" href="' + depth + 'img/favicon-v4-192.png" sizes="192x192" type="image/png">\n'
            '<link rel="apple-touch-icon" href="' + depth + 'img/favicon-v4-180.png">\n'
            '<meta property="og:site_name" content="Kava Social Chess Club">\n<meta property="og:type" content="article">\n<meta property="og:title" content="' + title + '">\n'
            '<meta property="og:description" content="' + q(desc) + '">\n'
            '<meta property="og:url" content="' + page_url + '">\n'
            '<meta property="og:image" content="' + URL + meta.get('image', 'img/hero-wide.jpg') + '">\n'
            '<meta name="theme-color" content="#0C0D0E">\n'
            '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n')
    style = re.sub(r'^<title>[^<]*</title>\n', '', STYLE)
    doc = head + style + '\n</head>\n<body>' + body + '\n</body>\n</html>\n'
    out_dir = os.path.join(OUT, *slug.split('/'))
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(doc)
    return os.path.getsize(os.path.join(out_dir, 'index.html')) // 1024


SUBPAGES = {
    'alcohol-free-night-out': {
        'title': 'Things to do in Bradenton at night — an alcohol-free night out | Kava Social Chess Club',
        'title_es': 'Qué hacer en Bradenton de noche — una salida sin alcohol | Kava Social Chess Club',
        'desc': ('Looking for things to do in Bradenton at night that are not a bar? Social chess on the patio of an '
                 'alcohol-free kava bar, Sundays and Tuesdays 8PM to midnight. No cover, every level, 21+.'),
        'desc_es': ('¿Buscas qué hacer en Bradenton de noche que no sea un bar? Ajedrez social en el patio de un kava bar '
                    'sin alcohol, domingos y martes de 8PM a medianoche. Sin cover, todos los niveles, 21+.'),
        'image': 'img/night-out.jpg',
    },
    'parking': {
        'title': 'Parking at Kava Social Chess Club — where to park in downtown Bradenton',
        'title_es': 'Estacionamiento en Kava Social Chess Club — dónde estacionar en el centro de Bradenton',
        'desc': ('Where to park for chess night at Kava Social Club, 540 13th St W, Bradenton: the big lot off S Tamiami '
                 'Trail or street parking on 13th St W. The lot behind Jess Jewelers is a tow-away zone.'),
        'desc_es': ('Dónde estacionar para la noche de ajedrez en Kava Social Club, 540 13th St W, Bradenton: el lote grande '
                    'de S Tamiami Trail o la calle 13th St W. El lote detrás de Jess Jewelers es zona de grúa.'),
        'image': 'img/parking-yes.jpg',
    },
    'hall-of-fame': {
        'title': 'Hall of fame — chess league champions in Bradenton | Kava Social Chess Club',
        'title_es': 'Salón de la fama — campeones de la liga de ajedrez en Bradenton | Kava Social Chess Club',
        'desc': ('Every champion of the Kava Social Chess Club league in Bradenton, season by season and bracket by '
                 'bracket, with links to each season\'s final standings.'),
        'desc_es': ('Todos los campeones de la liga del Kava Social Chess Club en Bradenton, temporada por temporada y '
                    'bracket por bracket, con enlaces a la tabla final de cada temporada.'),
        'image': 'img/season.jpg',
    },
    'merch': {
        'title': 'Club merch — tournament polos and jackets — Kava Social Chess Club',
        'title_es': 'Merch del club — polos y chaquetas de torneo — Kava Social Chess Club',
        'desc': 'Custom tournament polos and jackets for Kava Social Chess Club, embroidered with the club mark and your name on the collar. Put your name down and we reach out with the price and timing.',
        'desc_es': 'Polos y chaquetas de torneo a medida del Kava Social Chess Club, bordadas con el emblema y tu nombre en el cuello. Deja tu nombre y te contactamos con el precio y los tiempos.',
        'image': 'img/merch.jpg',
    },
    'calendar': {
        'title': 'Calendar — Kava Social Chess Club, Bradenton',
        'title_es': 'Calendario — Kava Social Chess Club, Bradenton',
        'desc': ('What\'s on at Bradenton\'s social chess club: Sundays alternate social and league, Tuesdays are study '
                 'night, plus tournaments, lectures and simuls as they are booked. Add the club to your calendar.'),
        'desc_es': ('Qué hay en el club de ajedrez social de Bradenton: los domingos alternan social y liga, los martes son '
                    'noche de estudio, más torneos, charlas y simultáneas según se programan. Agrega el club a tu calendario.'),
    },
    'code-of-conduct': {
        'title': 'Code of conduct — Kava Social Chess Club',
        'title_es': 'Código de conducta — Kava Social Chess Club',
        'desc': ('The rules at Kava Social Chess Club: every level welcome, no chess bullying, and US Chess '
                 'Safe Play and fair play rules respected at club nights and rated events.'),
        'desc_es': ('Las reglas del Kava Social Chess Club: todos los niveles son bienvenidos, nada de bullying '
                    'ajedrecístico, y las reglas Safe Play de US Chess aplican en nuestras noches de club.'),
    },
    'beginners': {
        'title': 'Learn chess in Bradenton — your first night at Kava Social Chess Club',
        'title_es': 'Aprende ajedrez en Bradenton — tu primera noche en Kava Social Chess Club',
        'desc': ('Learn chess in Bradenton with adults who teach. Never played, or not since school? Walk in any Sunday or '
                 'Tuesday after 8, order one drink, say it\'s your first night. Free, every level, nothing to bring.'),
        'desc_es': ('Aprende ajedrez en Bradenton con adultos que enseñan. ¿Nunca has jugado, o no desde la escuela? Ven cualquier '
                    'domingo o martes después de las 8, pide una bebida y di que es tu primera noche. Gratis, todos los niveles.'),
        'image': 'img/first-night.jpg',
    },
    'photos': {
        'title': 'Event photos — Battle for the Bay 2 and more | Kava Social Chess Club',
        'title_es': 'Fotos de eventos — Battle for the Bay 2 y más | Kava Social Chess Club',
        'desc': ('Photo galleries from Kava Social Chess Club events in Bradenton. Battle for the Bay 2: Tampa Knights on our patio, '
                 'and Kava took the win. Photos by Ava Grace.'),
        'desc_es': ('Galerías de fotos de los eventos del Kava Social Chess Club en Bradenton. Battle for the Bay 2: los Tampa Knights en '
                    'nuestro patio, y Kava se llevó la victoria. Fotos de Ava Grace.'),
        'image': 'img/photos/bftb2/cover-1b5c63.jpg',
    },
    'lessons': {
        'title': 'Private chess lessons in Bradenton & Sarasota — Kava Social Chess Club',
        'title_es': 'Clases privadas de ajedrez en Bradenton y Sarasota — Kava Social Chess Club',
        'desc': ('One-on-one chess coaching with club director Harold Gonzalez. Beginner lessons from $40/hr, tournament '
                 'training from $55/hr. Over the board in Bradenton and Sarasota, online anywhere, in English or Spanish.'),
        'desc_es': ('Clases de ajedrez uno a uno con el director del club, Harold Gonzalez. Nivel principiante desde $40/hr, '
                    'entrenamiento de torneo desde $55/hr. Presencial en Bradenton y Sarasota, en línea en cualquier parte, '
                    'en inglés o español.'),
        'image': 'img/coach.jpg',
    },
}


en_kb = build_page('en'); es_kb = build_page('es')
sub_kb = {slug: (build_subpage('en', slug, SUBPAGES[slug]), build_subpage('es', slug, SUBPAGES[slug])) for slug in PAGES}
open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: ' + URL + 'sitemap.xml\n')
import build_nights
build_nights.main()
open(os.path.join(OUT, '.nojekyll'), 'w').write('')


def ics():
    """calendar.ics: every club night as a repeating event, plus the booked one-offs."""
    def esc(t):
        return t.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
    VENUE = 'Kava Social Club, 540 13th St W, Bradenton, FL 34205'
    ADOBE = 'Adobe Kava, 1302 13th Ave W, Bradenton, FL 34205'
    L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Kava Social Chess Club//kavasocialchessclub.com//EN', 'CALSCALE:GREGORIAN',
         'METHOD:PUBLISH', 'X-WR-CALNAME:Kava Social Chess Club', 'X-WR-TIMEZONE:America/New_York', 'REFRESH-INTERVAL;VALUE=DURATION:P1D',
         'BEGIN:VTIMEZONE', 'TZID:America/New_York',
         'BEGIN:DAYLIGHT', 'TZOFFSETFROM:-0500', 'TZOFFSETTO:-0400', 'TZNAME:EDT', 'DTSTART:19700308T020000', 'RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU', 'END:DAYLIGHT',
         'BEGIN:STANDARD', 'TZOFFSETFROM:-0400', 'TZOFFSETTO:-0500', 'TZNAME:EST', 'DTSTART:19701101T020000', 'RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU', 'END:STANDARD',
         'END:VTIMEZONE']
    def moved(kind):
        # a booked entry of a regular night's own kind stands in for it that day,
        # so the repeating event has to skip that date
        return [e['date'].replace('-', '') + 'T200000' for e in BOOKED if e.get('type') == kind or e.get('replaces') == kind]

    def vevent(uid, summary, start, end, where, desc, rrule=None, skip=()):
        L.extend(['BEGIN:VEVENT', 'UID:' + uid + '@kavasocialchessclub.com', 'DTSTAMP:20260910T000000Z',
                  'DTSTART;TZID=America/New_York:' + start, 'DTEND;TZID=America/New_York:' + end,
                  'SUMMARY:' + esc(summary), 'LOCATION:' + esc(where), 'DESCRIPTION:' + esc(desc), 'URL:' + URL + 'calendar/'])
        if rrule:
            L.append('RRULE:' + rrule)
        for x in skip:
            L.append('EXDATE;TZID=America/New_York:' + x)
        L.append('END:VEVENT')
    vevent('league', 'League night - Kava Social Chess Club', '20260830T200000', '20260830T235900', VENUE,
           'Every other Sunday. Season games in your bracket. In-house ratings, only at the club, for fun. 21+.', 'FREQ=WEEKLY;INTERVAL=2;BYDAY=SU', moved('league'))
    vevent('social', 'Social Sunday - Kava Social Chess Club', '20260906T200000', '20260906T235900', VENUE,
           'Every other Sunday. Free play: come and play, hang out, talk. 21+.', 'FREQ=WEEKLY;INTERVAL=2;BYDAY=SU', moved('social'))
    vevent('study', 'Study night - Kava Social Chess Club', '20260901T200000', '20260901T235900', VENUE,
           'Every Tuesday. The room works through books, puzzles and grandmaster games together. 21+.', 'FREQ=WEEKLY;BYDAY=TU', moved('study'))
    # Thursday is not in the feed on purpose: it is not a drop-in night, people contact Harold first
    for e in BOOKED:
        if e.get('type') == 'closed':
            continue
        d = e['date'].replace('-', '')
        m = re.match(r'(\d{1,2}):(\d{2}) ?(AM|PM)', e.get('time', '') or '')
        hh, mm = 20, 0
        if m:
            hh, mm = int(m.group(1)) % 12 + (12 if m.group(3) == 'PM' else 0), int(m.group(2))
        vevent('booked-' + e['date'] + '-' + re.sub(r'[^a-z0-9]+', '-', e.get('title', '').lower())[:40],
               e.get('title', 'Club event') + ' - Kava Social Chess Club', '%sT%02d%02d00' % (d, hh, mm), '%sT%02d%02d00' % ((d, hh + 3, mm) if hh + 3 < 24 else (d, 23, 59)),
               e.get('addr') or e.get('venue') or VENUE, e.get('note', ''))
    L.append('END:VCALENDAR')
    open(os.path.join(OUT, 'calendar.ics'), 'w', encoding='utf-8', newline='').write('\r\n'.join(L) + '\r\n')


ics()
print('built index.html (%d KB), es/index.html (%d KB), %s, %d gallery photos'
      % (en_kb, es_kb, ', '.join('%s (%d/%d KB)' % (k, v[0], v[1]) for k, v in sub_kb.items()), len(tiles)))
