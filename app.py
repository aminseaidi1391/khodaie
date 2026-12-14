# -*- coding: utf-8 -*-
"""
وب‌سایت رزومه محمد خدایی
اجرا:
    pip install -r requirements.txt
    python app.py

برای Render از دستور start تعریف‌شده در render.yaml استفاده می‌شود.
"""
import os
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, request, redirect, url_for, flash, render_template_string, g

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-production")
DATABASE = Path(os.environ.get("DATABASE_PATH", "mohammad_khodaei.db"))

PROFILE = {
    "name": "محمد خدایی",
    "initial": "م",
    "headline": "یک دوست کوچک با کلی آرزو و علاقه",
    "intro": "من محمد خدایی هستم و کلاس دوم دبستان درس می‌خوانم. خوشحالم که به وب‌سایت من سر زدی!",
    "about": "من یک دانش‌آموز کلاس دومی هستم. دوست دارم چیزهای تازه یاد بگیرم، بازی کنم، نقاشی بکشم و با دوستانم وقت بگذرانم. اینجا صفحه کوچولوی من است؛ خوش آمدی!",
    "email": "",
    "skills": ["بازی کردن", "نقاشی", "کتاب خواندن", "یادگیری چیزهای تازه", "وقت‌گذرانی با دوستان"],
    "projects": [
        {"title": "بازی و سرگرمی", "desc": "از بازی‌های شاد و سرگرم‌کننده لذت می‌برم.", "tags": ["سرگرمی", "خوشحالی"], "symbol": "🎮"},
        {"title": "نقاشی و رنگ‌ها", "desc": "دوست دارم با رنگ‌های قشنگ نقاشی بکشم.", "tags": ["هنر", "رنگ"], "symbol": "🎨"},
        {"title": "یادگیری", "desc": "هر روز دوست دارم یک چیز تازه یاد بگیرم.", "tags": ["مدرسه", "کتاب"], "symbol": "📚"},
    ],
}

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DATABASE) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.commit()

PAGE = r"""<!doctype html>
<html lang="fa" dir="rtl" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{{ profile.intro }}">
  <meta name="theme-color" content="#090b14">
  <title>{{ profile.name }} | وب‌سایت شخصی</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    :root{--bg:#090b14;--panel:#111526;--panel2:#151b2e;--text:#f3f4fa;--muted:#a1a8bd;--line:#ffffff13;--a:#8b5cf6;--b:#22d3ee;--shadow:0 24px 70px #0005}
    [data-theme="light"]{--bg:#f5f6fc;--panel:#fff;--panel2:#edf0fa;--text:#17182a;--muted:#626b82;--line:#15182a18;--shadow:0 24px 70px #29345a16}
    *{box-sizing:border-box;margin:0;padding:0}
    html{scroll-behavior:smooth;scroll-padding-top:90px}
    body{font-family:Vazirmatn,system-ui,sans-serif;background:var(--bg);color:var(--text);line-height:1.9;overflow-x:hidden;transition:.3s}
    a{color:inherit;text-decoration:none}
    .bg-glow{position:fixed;inset:-20%;z-index:-1;pointer-events:none;background:radial-gradient(ellipse at 20% 20%,#7c3aed20,transparent 35%),radial-gradient(ellipse at 80% 55%,#06b6d420,transparent 35%)}
    .nav{position:sticky;top:12px;z-index:20;width:min(1100px,calc(100% - 28px));margin:12px auto 0;padding:10px 14px;display:flex;align-items:center;justify-content:space-between;gap:14px;border:1px solid var(--line);border-radius:18px;background:color-mix(in srgb,var(--panel) 82%,transparent);backdrop-filter:blur(18px);box-shadow:var(--shadow)}
    .brand{font-weight:900;font-size:18px}.brand span{color:var(--b)}
    .nav-links{display:flex;gap:20px;align-items:center;color:var(--muted);font-size:13px}
    .nav-links a:hover{color:var(--b)}
    .theme{border:1px solid var(--line);background:var(--panel2);color:var(--text);width:38px;height:38px;border-radius:12px;cursor:pointer;font-size:17px}
    .wrap{width:min(1060px,calc(100% - 36px));margin:auto}
    .hero{min-height:82vh;display:grid;place-items:center;text-align:center;padding:90px 0 70px}
    .avatar{width:112px;height:112px;border-radius:32px;margin:0 auto 24px;display:grid;place-items:center;font-size:48px;font-weight:900;color:white;background:linear-gradient(135deg,var(--a),var(--b));box-shadow:0 18px 60px #6d4aff55;transform:rotate(-5deg);animation:float 4s ease-in-out infinite}
    @keyframes float{50%{transform:translateY(-10px) rotate(3deg)}}
    .eyebrow{display:inline-flex;gap:9px;align-items:center;border:1px solid var(--line);background:var(--panel);padding:6px 14px;border-radius:99px;color:var(--muted);font-size:12px}
    .dot{width:7px;height:7px;background:#34d399;border-radius:50%;box-shadow:0 0 12px #34d399}
    h1{font-size:clamp(36px,7vw,68px);line-height:1.35;margin:18px 0 8px;font-weight:900;letter-spacing:-2px}
    .gradient{background:linear-gradient(100deg,var(--b),#a78bfa,var(--a));-webkit-background-clip:text;background-clip:text;color:transparent}
    .lead{max-width:650px;color:var(--muted);font-size:17px;margin:12px auto 26px}
    .actions{display:flex;justify-content:center;gap:12px;flex-wrap:wrap}
    .btn{padding:11px 22px;border-radius:12px;font-weight:700;font-size:14px;display:inline-flex;align-items:center;gap:8px;transition:.25s;border:1px solid var(--line)}
    .btn:hover{transform:translateY(-3px)}
    .primary{background:linear-gradient(120deg,var(--a),#5b7cfa);color:#fff;border:0;box-shadow:0 12px 30px #7356e544}
    .secondary{background:var(--panel);color:var(--text)}
    section{padding:64px 0}
    .section-head{margin-bottom:28px}
    .kicker{color:var(--b);font-size:12px;font-weight:800;letter-spacing:1px}
    h2{font-size:clamp(25px,4vw,36px);font-weight:900;margin-top:5px}
    .section-desc{color:var(--muted);font-size:14px;margin-top:5px}
    .about-grid{display:grid;grid-template-columns:1.3fr .7fr;gap:18px}
    .card{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:26px;box-shadow:var(--shadow)}
    .about-copy{color:var(--muted);font-size:15px}
    .mini-card{display:flex;flex-direction:column;justify-content:center;gap:8px}
    .mini-card strong{font-size:18px}.mini-card span{color:var(--muted);font-size:13px}
    .skills{display:flex;flex-wrap:wrap;gap:12px}
    .skill{padding:10px 17px;border-radius:12px;border:1px solid var(--line);background:var(--panel);font-size:14px;font-weight:600;transition:.2s}
    .skill:hover{border-color:var(--a);transform:translateY(-3px)}
    .projects{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
    .project{position:relative;overflow:hidden;transition:.25s}
    .project:hover{transform:translateY(-6px);border-color:#8b5cf677}
    .project-icon{width:48px;height:48px;border-radius:15px;display:grid;place-items:center;background:linear-gradient(135deg,#8b5cf633,#22d3ee22);font-size:23px;margin-bottom:16px}
    .project h3{font-size:17px;margin-bottom:7px}.project p{font-size:13px;color:var(--muted);min-height:76px}
    .tags{display:flex;flex-wrap:wrap;gap:7px;margin-top:14px}
    .tag{font-size:10px;padding:3px 9px;border-radius:99px;color:var(--b);background:#22d3ee12;border:1px solid #22d3ee25}
    .contact-grid{display:grid;grid-template-columns:.8fr 1.2fr;gap:18px}
    .contact-note{color:var(--muted);font-size:14px;margin:10px 0 18px}
    .email{direction:ltr;text-align:right;color:var(--b);font-size:14px;overflow-wrap:anywhere}
    form{display:grid;gap:12px}
    input,textarea{width:100%;padding:13px 15px;border:1px solid var(--line);border-radius:12px;background:var(--bg);color:var(--text);font:inherit;font-size:13px;outline:none}
    input:focus,textarea:focus{border-color:var(--a);box-shadow:0 0 0 3px #8b5cf622}
    textarea{min-height:230px;resize:vertical;line-height:2}
    button[type=submit]{font-family:inherit;cursor:pointer;justify-content:center}
    .flash{margin-bottom:12px;padding:10px 14px;border-radius:10px;background:#10b98118;color:#34d399;font-size:13px}
    footer{text-align:center;padding:32px 0 42px;border-top:1px solid var(--line);color:var(--muted);font-size:12px;margin-top:35px}
    .reveal{opacity:0;transform:translateY(18px);transition:.7s}.reveal.visible{opacity:1;transform:none}
    @media(max-width:760px){.nav-links{gap:10px;font-size:11px}.about-grid,.contact-grid{grid-template-columns:1fr}.projects{grid-template-columns:1fr 1fr}.hero{min-height:75vh}}
    @media(max-width:480px){.nav{padding:8px 10px}.nav-links{gap:8px}.nav-links a:nth-child(2){display:none}.projects{grid-template-columns:1fr}.card{padding:21px}.lead{font-size:15px}}
    @media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;animation:none!important;transition:none!important}.reveal{opacity:1;transform:none}}

    .bg-glow:after{content:"";position:absolute;inset:0;opacity:.28;background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:48px 48px;mask-image:linear-gradient(to bottom,#000,transparent 75%)}
    .nav{border-radius:20px}
    .brand{letter-spacing:-1px}
    .hero{position:relative}
    .hero:before,.hero:after{content:"";position:absolute;width:190px;height:190px;border:1px solid #8b5cf622;border-radius:50%;pointer-events:none;animation:orbit 18s linear infinite}
    .hero:before{top:18%;right:2%;box-shadow:0 0 70px #8b5cf611}
    .hero:after{bottom:12%;left:3%;width:130px;height:130px;border-color:#22d3ee22;animation-direction:reverse}
    @keyframes orbit{to{transform:rotate(360deg) scale(1.08)}}
    .avatar{position:relative}
    .avatar:after{content:"";position:absolute;inset:-9px;border:1px solid #22d3ee55;border-radius:39px;transform:rotate(12deg)}
    .btn{box-shadow:0 8px 24px #0002}
    .card{position:relative;overflow:hidden;transition:transform .28s,border-color .28s,box-shadow .28s}
    .card:hover{box-shadow:0 25px 75px #0003}
    .project:before{content:"";position:absolute;width:130px;height:130px;left:-60px;top:-65px;border-radius:50%;background:#8b5cf622;filter:blur(25px);pointer-events:none}
    .project-icon{box-shadow:inset 0 0 0 1px #ffffff12}
    .skill{position:relative;overflow:hidden}
    .skill:after{content:"";position:absolute;right:0;bottom:0;height:2px;width:100%;background:linear-gradient(90deg,var(--a),var(--b));transform:scaleX(.7);transform-origin:right;transition:transform .3s}
    .skill:hover:after{transform:scaleX(1)}
    input,textarea{transition:border-color .2s,box-shadow .2s,background .2s}
    .to-top{position:fixed;bottom:22px;left:22px;z-index:25;width:43px;height:43px;border:1px solid var(--line);border-radius:14px;background:var(--panel);color:var(--text);font-size:20px;cursor:pointer;opacity:0;pointer-events:none;transform:translateY(10px);transition:.25s;box-shadow:var(--shadow)}
    .to-top.show{opacity:1;pointer-events:auto;transform:none}
    .nav-links a.active{color:var(--b)}
    @media(max-width:760px){.hero:before{width:100px;height:100px;right:-25px}.hero:after{width:80px;height:80px;left:-15px}}
    @media(prefers-reduced-motion:reduce){.hero:before,.hero:after{animation:none}}

    .stats{display:grid;grid-template-columns:repeat(3,1fr);gap:13px;margin-top:16px}
    .stat{padding:15px;border:1px solid var(--line);border-radius:16px;background:var(--panel);text-align:center}
    .stat strong{display:block;font-size:22px;font-weight:900;color:var(--b)}
    .stat span{font-size:11px;color:var(--muted)}

  </style>
</head>
<body>
<div class="bg-glow"></div>
<header class="nav">
  <a class="brand" href="#home">MK<span>.</span></a>
  <nav class="nav-links" aria-label="ناوبری">
    <a href="#about">درباره من</a><a href="#skills">علاقه‌مندی‌ها</a><a href="#projects">سرگرمی‌ها</a><a href="#contact">تماس</a>
  </nav>
  <button class="theme" id="themeToggle" aria-label="تغییر پوسته">☼</button>
</header>
<main class="wrap">
  <section class="hero" id="home">
    <div>
      <div class="avatar">{{ profile.initial }}</div>
      <div class="eyebrow"><span class="dot"></span> خوش آمدید به وب‌سایت شخصی من</div>
      <h1>سلام، من <span class="gradient">{{ profile.name }}</span> هستم</h1>
      <div class="gradient" style="font-size:clamp(18px,3vw,25px);font-weight:800">{{ profile.headline }}</div>
      <p class="lead">{{ profile.intro }}</p>
      <div class="actions"><a class="btn primary" href="#projects">مشاهده پروژه‌ها ↙</a><a class="btn secondary" href="#contact">ارتباط با من</a></div>
    </div>
  </section>

  <section id="about" class="reveal">
    <div class="section-head"><div class="kicker">01 / ABOUT ME</div><h2>درباره من</h2><p class="section-desc">کمی بیشتر با من آشنا شو</p></div>
    <div class="about-grid">
      <article class="card about-copy">{{ profile.about }}</article>
      <aside class="card mini-card"><strong>محمد خدایی</strong><span>علاقه‌مند به یادگیری، ساختن و پیشرفت مداوم.</span></aside>
    </div>
    <div class="stats">
      <div class="stat"><strong>01+</strong><span>اشتیاق به یادگیری</span></div>
      <div class="stat"><strong>24/7</strong><span>ایده‌پردازی</span></div>
      <div class="stat"><strong>100%</strong><span>تمرکز بر کیفیت</span></div>
    </div>
  </section>

  <section id="skills" class="reveal">
    <div class="section-head"><div class="kicker">02 / MY FAVORITES</div><h2>چیزهایی که دوست دارم</h2><p class="section-desc">چند تا از علاقه‌مندی‌های من</p></div>
    <div class="skills">{% for skill in profile.skills %}<span class="skill">{{ skill }}</span>{% endfor %}</div>
  </section>

  <section id="projects" class="reveal">
    <div class="section-head"><div class="kicker">03 / MY HOBBIES</div><h2>سرگرمی‌های من</h2><p class="section-desc">کارهایی که از انجام دادنشان خوشحال می‌شوم</p></div>
    <div class="projects">{% for project in profile.projects %}
      <article class="card project"><div class="project-icon">{{ project.symbol }}</div><h3>{{ project.title }}</h3><p>{{ project.desc }}</p><div class="tags">{% for tag in project.tags %}<span class="tag">{{ tag }}</span>{% endfor %}</div></article>
    {% endfor %}</div>
  </section>

  <section id="contact" class="reveal">
    <div class="section-head"><div class="kicker">04 / SAY HELLO</div><h2>در تماس باشیم</h2><p class="section-desc">برای محمد پیام بفرست</p></div>
    <div class="contact-grid">
      <div class="card"><h3>سلام دوست من! 👋</h3><p class="contact-note">اگر دوست داری چیزی به محمد بگویی، پیامت را در کادر روبه‌رو بنویس. پیامت اینجا برای محمد نگهداری می‌شود.</p><div class="contact-note">✉️ منتظر پیام قشنگت هستم!</div></div>
      <div class="card">
        {% with messages = get_flashed_messages() %}{% for message in messages %}<div class="flash">{{ message }}</div>{% endfor %}{% endwith %}
        <form method="post" action="{{ url_for('contact') }}">
          <input name="name" placeholder="نام شما" maxlength="80" required>
          <textarea name="message" placeholder="پیام شما..." maxlength="4000" rows="8" required></textarea>
          <button class="btn primary" type="submit">فرستادن پیام برای محمد 💌</button>
        </form>
      </div>
    </div>
  </section>
</main>
<footer>© {{ year }} — طراحی و توسعه با ❤️ توسط {{ profile.name }}</footer>
<button class="to-top" id="toTop" aria-label="بازگشت به بالا">↑</button>
<script>
  const root=document.documentElement, toggle=document.getElementById('themeToggle'), topBtn=document.getElementById('toTop');
  const saved=localStorage.getItem('mk-theme'); if(saved) root.dataset.theme=saved;
  toggle.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';localStorage.setItem('mk-theme',root.dataset.theme)});
  const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('visible');observer.unobserve(e.target)}}),{threshold:.12});
  document.querySelectorAll('.reveal').forEach(el=>observer.observe(el));
  const sections=[...document.querySelectorAll('main section[id]')], links=[...document.querySelectorAll('.nav-links a')];
  const updateScroll=()=>{topBtn.classList.toggle('show',window.scrollY>450);let current='';sections.forEach(s=>{if(window.scrollY>=s.offsetTop-150)current=s.id});links.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+current))};
  window.addEventListener('scroll',updateScroll,{passive:true});updateScroll();
  topBtn.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));
</script>
</body></html>"""

@app.get("/")
def home():
    return render_template_string(PAGE, profile=PROFILE, year=datetime.now().year)

@app.post("/contact")
def contact():
    name = request.form.get("name", "").strip()
    message = request.form.get("message", "").strip()
    if not name or not message or len(name) > 80 or len(message) > 4000:
        flash("لطفاً اطلاعات را کامل و معتبر وارد کنید.")
        return redirect(url_for("home") + "#contact")
    db = get_db()
    db.execute(
        "INSERT INTO messages(name,email,message,created_at) VALUES(?,?,?,?)",
        (name, "", message, datetime.now().isoformat(timespec="seconds"))
    )
    db.commit()
    flash("پیامت با موفقیت برای محمد ثبت شد. ممنون از پیام قشنگت!")
    return redirect(url_for("home") + "#contact")

@app.get("/healthz")
def health():
    return {"ok": True, "app": "Mohammad Khodaei Portfolio"}

with app.app_context():
    init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
