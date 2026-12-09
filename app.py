import re
from flask import Flask, request, render_template_string, jsonify

app = Flask(__name__)


donors = []
blood_requests = []
GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
URGENCY = ["Normal", "Urgent", "Critical"]
CAN_GIVE_TO = {
    "O-": GROUPS, "O+": ["O+", "A+", "B+", "AB+"],
    "A-": ["A-", "A+", "AB-", "AB+"], "A+": ["A+", "AB+"],
    "B-": ["B-", "B+", "AB-", "AB+"], "B+": ["B+", "AB+"],
    "AB-": ["AB-", "AB+"], "AB+": ["AB+"],
}
CAN_RECEIVE_FROM = {g: [d for d, t in CAN_GIVE_TO.items() if g in t] for g in GROUPS}


PAGE = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BloodBridge — Every Drop Brings Hope</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
/* ===================== CSS PART A: YOUR ORIGINAL STYLES ===================== */
:root{--red:#e82950;--red-dark:#bd163b;--navy:#172541;--ink:#26334b;--muted:#748096;--pink:#fff0f4;--line:#f4dbe2;--white:#fff;--shadow:0 18px 55px rgba(38,26,49,.10)}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:92px}
body{margin:0;background:#fff;color:var(--ink);font-family:"DM Sans",Arial,sans-serif}
a{color:inherit;text-decoration:none}button,input,select,textarea{font:inherit}button,.btn{cursor:pointer}
.container{width:min(1200px,92%);margin:auto}
.nav-wrap{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.94);backdrop-filter:blur(16px);border-bottom:1px solid #f7e9ed}
nav{height:78px;display:flex;align-items:center;justify-content:space-between;gap:24px}
.brand{display:flex;align-items:center;gap:10px;font-family:Manrope,sans-serif;font-weight:800;font-size:24px;letter-spacing:-1px;white-space:nowrap}
.brand-icon{width:44px;height:44px;display:grid;place-items:center;border-radius:15px;background:linear-gradient(145deg,#ff5677,#d91442);color:white;font-size:23px;box-shadow:0 9px 22px #e8295038}
.brand-name{color:var(--navy)}.brand-name span{color:var(--red)}
.brand small{display:block;font:600 9px "DM Sans",sans-serif;letter-spacing:.5px;color:#8892a5;margin-top:-2px}
.nav-links{display:flex;align-items:center;gap:clamp(12px,1.7vw,24px);font-size:13px;font-weight:700;color:#4c5870}
.nav-links a{transition:color .2s}.nav-links a:hover{color:var(--red)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;border:0;border-radius:12px;padding:14px 20px;background:linear-gradient(115deg,#f43d62,#d91643);color:white;font-weight:800;font-size:13px;box-shadow:0 9px 24px #e829502c;transition:transform .2s,box-shadow .2s}
.btn:hover{transform:translateY(-2px);box-shadow:0 13px 28px #e8295040}
.btn-outline{background:#fff;color:var(--red);border:1px solid #f2b7c5;box-shadow:none}.btn-outline:hover{background:#fff5f7;box-shadow:none}
.btn-small{padding:11px 15px;font-size:12px}
.hero{position:relative;overflow:hidden;background:radial-gradient(ellipse at 70% 45%,#ffe1e9 0,transparent 40%),linear-gradient(115deg,#fff 22%,#fff5f7 100%);padding:48px 0 56px}
.hero:before{content:"";position:absolute;width:340px;height:340px;right:-180px;top:-150px;border:60px solid #ffe1e8;border-radius:50%;opacity:.5}
.hero-grid{position:relative;display:grid;grid-template-columns:1fr 1.08fr;align-items:center;gap:54px}
.kicker{display:inline-flex;align-items:center;gap:8px;background:#ffe4eb;color:var(--red-dark);padding:8px 13px;border-radius:30px;font-size:10px;font-weight:800;letter-spacing:1.3px;text-transform:uppercase}
h1,h2,h3{font-family:Manrope,"DM Sans",sans-serif}
h1{font-size:clamp(42px,5.1vw,68px);line-height:1.03;letter-spacing:-3.3px;margin:19px 0 17px;color:var(--navy);max-width:610px}
h1 span{color:var(--red)}
.hero-copy>p{max-width:480px;color:#65718a;line-height:1.8;font-size:15px;margin:0}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin:27px 0}
.community{display:flex;align-items:center;gap:12px;margin-top:27px;font-size:12px;color:#7b8599;line-height:1.6}
.avatars{display:flex;padding-left:4px}.avatar{width:33px;height:33px;border-radius:50%;display:grid;place-items:center;background:#ffe1e9;border:2px solid white;margin-left:-5px;font-size:17px}
.community b{color:var(--navy)}
.hero-visual{position:relative;min-height:450px;display:grid;place-items:center}
.hero-photo{position:absolute;inset:15px 15px 15px 35px;border-radius:38% 38% 26px 26px;overflow:hidden;box-shadow:0 25px 60px #d32b4b22;background:#f8cbd5}
.hero-photo img{width:100%;height:100%;object-fit:cover;object-position:center;display:block}
.hero-photo:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(25,28,48,.02) 35%,rgba(35,17,34,.24))}
.photo-label{position:absolute;bottom:28px;left:28px;right:28px;color:white;z-index:1}
.photo-label strong{font:800 23px Manrope,sans-serif;display:block}.photo-label span{font-size:12px;opacity:.92}
.floating{position:absolute;z-index:2;background:#fff;border:1px solid #fff;border-radius:17px;padding:15px 17px;box-shadow:var(--shadow);font-size:11px;line-height:1.55}
.floating strong{display:block;color:var(--navy);font-size:13px;margin-top:2px}
.floating.one{top:32px;right:-8px}.floating.two{bottom:37px;left:-6px}
.floating .green{color:#11956c;font-weight:800}
.floating .bubble-icon{display:inline-grid;place-items:center;width:31px;height:31px;border-radius:10px;background:#ffebf0;color:var(--red);font-size:17px;margin-right:7px;vertical-align:middle}
.trust-strip{position:relative;margin-top:-1px;background:#fff;padding:20px 0}
.stats{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid #f5e1e7;border-radius:20px;background:linear-gradient(110deg,#fff4f7,#fffafb);padding:20px 15px;box-shadow:0 10px 30px #6a23400a}
.stat{display:flex;justify-content:center;align-items:center;gap:13px;padding:4px 10px;border-right:1px solid #f3c8d3}.stat:last-child{border:0}
.stat-icon{width:43px;height:43px;border-radius:14px;display:grid;place-items:center;background:#ffe3ea;color:var(--red);font-size:22px}
.stat strong{display:block;font:800 22px Manrope,sans-serif;color:var(--navy);margin-bottom:2px}.stat small{font-size:10px;color:#7c879b}
.flash{margin:16px auto;padding:13px 17px;border-radius:12px;background:#e9fff5;color:#126849;font-size:13px;border:1px solid #bcebd7}
.section-head{text-align:center;max-width:650px;margin:42px auto 25px}.section-head .eyebrow{font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--red);font-weight:900}.section-head h2{font-size:clamp(27px,3vw,38px);letter-spacing:-1.4px;color:var(--navy);margin:9px 0}.section-head p{font-size:13px;line-height:1.7;color:#7b8599;margin:0}
.forms-grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;margin:25px auto 55px}
.panel{position:relative;overflow:hidden;border:1px solid #f0dce2;border-radius:21px;padding:24px 22px;background:#fff;box-shadow:0 9px 30px #47223808}
.panel:before{content:"";position:absolute;right:-43px;top:-53px;width:130px;height:130px;border-radius:50%;background:#fff1f5}
.panel>*{position:relative;z-index:1}
.panel-heading{display:flex;align-items:center;gap:12px;margin-bottom:18px}
.panel-icon{width:47px;height:47px;border-radius:15px;background:#ffe7ed;color:var(--red);display:grid;place-items:center;font-size:23px;flex-shrink:0}
.panel h2{font-size:18px;letter-spacing:-.4px;margin:0 0 4px;color:var(--navy)}.panel .sub{font-size:11px;line-height:1.5;color:#8791a4}
label{display:block;font-size:11px;font-weight:800;color:#4b5870;margin:13px 0 6px}
input,select,textarea{width:100%;border:1px solid #e5e8ef;border-radius:10px;background:#fff;padding:12px 13px;color:var(--ink);outline:none;font-size:12px;transition:border .2s,box-shadow .2s}
input:focus,select:focus,textarea:focus{border-color:#ee829b;box-shadow:0 0 0 3px #ffedf2}textarea{resize:vertical;min-height:70px}
.panel .btn{width:100%;margin-top:17px;padding:13px;font-size:12px;border-radius:10px}
.search-result{font-size:12px;line-height:1.8;padding:12px;background:#fff1f5;border-radius:10px;margin-top:12px;overflow-wrap:anywhere}
.how-section{padding:14px 0 58px;background:#fff}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:30px}
.step{position:relative;text-align:center;padding:22px 17px;border:1px solid #f4e3e8;border-radius:18px;background:#fff;box-shadow:0 8px 25px #47223806}
.step-icon{width:56px;height:56px;border-radius:18px;display:grid;place-items:center;margin:0 auto 14px;background:#ffe5ec;color:var(--red);font-size:24px}
.step b{display:block;font-size:14px;color:var(--navy);margin-bottom:8px}.step p{font-size:11px;line-height:1.7;color:#7c879b;margin:0}
.stories-section{padding:54px 0;background:#fff5f7}
.stories-grid{display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:17px;margin-top:25px}
.story-feature{border-radius:22px;overflow:hidden;min-height:250px;position:relative;background:#c92549}
.story-feature img{width:100%;height:100%;position:absolute;inset:0;object-fit:cover}
.story-feature:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 20%,rgba(25,25,44,.8))}
.story-feature div{position:absolute;z-index:1;bottom:22px;left:22px;right:22px;color:white}
.story-feature strong{font:800 21px Manrope,sans-serif;display:block;margin-bottom:7px}.story-feature p{font-size:11px;line-height:1.7;margin:0;opacity:.94}
.story{background:#fff;border:1px solid #f4e0e6;border-radius:19px;padding:22px;box-shadow:0 8px 25px #47223806}
.quote-mark{font:800 40px Manrope;color:#f4a5b7;line-height:1}.story p{font-size:12px;line-height:1.8;color:#66738a;margin:8px 0 18px}.story-person{display:flex;align-items:center;gap:10px;font-size:11px;font-weight:800;color:var(--navy)}.story-person span:first-child{width:38px;height:38px;border-radius:50%;background:#ffe1e9;display:grid;place-items:center;font-size:19px}.story-person small{display:block;font-weight:500;color:#8992a4;margin-top:3px}
.cta-band{margin:55px auto;background:linear-gradient(110deg,#e92850,#b9153b);border-radius:25px;padding:33px 38px;color:white;display:flex;align-items:center;justify-content:space-between;gap:25px;box-shadow:0 20px 40px #d31b4428}
.cta-band h2{font-size:26px;letter-spacing:-.8px;margin:0 0 8px}.cta-band p{font-size:12px;line-height:1.7;margin:0;color:#ffe4eb}.cta-band .btn{background:white;color:var(--red-dark);box-shadow:none;white-space:nowrap}
footer{background:#15233e;color:#fff;padding:42px 0 20px}
.footer-grid{display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:35px;align-items:start}
footer .brand{font-size:22px}footer .brand-icon{width:39px;height:39px;font-size:20px}
footer p{font-size:11px;color:#c1cada;line-height:1.8;margin-top:13px}
.footer-title{font:800 13px Manrope,sans-serif;margin:3px 0 15px;color:#fff}
.footer-links{display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:11px;color:#c1cada}.footer-links a:hover{color:#ff9ab0}
.subscribe label{color:#fff;margin-top:0}.subscribe-row{display:flex;gap:7px}.subscribe-row input{min-width:0}.subscribe-row .btn{padding:11px;font-size:11px;box-shadow:none}
.copyright{border-top:1px solid #ffffff20;margin-top:30px;padding-top:17px;display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap;color:#aebbd0;font-size:10px}

/* ===================== CSS PART B: NEW MODULE STYLES ===================== */
.toast{position:fixed;top:92px;left:50%;transform:translateX(-50%);z-index:40;max-width:min(560px,92%);padding:14px 20px;border-radius:14px;background:#0f6e50;color:#fff;font-weight:600;font-size:13px;box-shadow:0 14px 36px #0f6e5059;transition:opacity .4s,transform .4s}
.toast.hide{opacity:0;transform:translate(-50%,-20px);pointer-events:none}
.shortcuts{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:-34px;position:relative;z-index:3}
.shortcut{display:flex;align-items:center;gap:15px;background:#fff;border:1px solid var(--line);border-radius:18px;padding:17px 20px;box-shadow:var(--shadow);transition:transform .2s,border-color .2s}
.shortcut:hover{transform:translateY(-4px);border-color:#f2a9bb}
.shortcut .panel-icon{background:linear-gradient(145deg,#ff5677,#d91442);color:#fff}
.shortcut strong{display:block;font:800 15px Manrope,sans-serif;color:var(--navy)}.shortcut small{font-size:11px;color:var(--muted)}
.module{padding:58px 0}.module.tint{background:linear-gradient(180deg,#fff3f6,#fff9fa)}
.module-tag{display:inline-block;background:var(--navy);color:#fff;padding:4px 12px;border-radius:30px;font-size:10px;font-weight:700;letter-spacing:.6px;margin-bottom:10px}
.board{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.item{display:grid;grid-template-columns:auto 1fr auto;gap:14px;align-items:center;background:#fff;border:1px solid #f0dce2;border-left:5px solid var(--red);border-radius:16px;padding:15px 17px;box-shadow:0 9px 30px #47223808}
.item.normal{border-left-color:#1a8f8d}.item.urgent{border-left-color:#e9a23b}.item.donor{border-left-color:#1a8f8d}
.item strong{display:block;color:var(--navy);font-size:14px}.item small{color:var(--muted);font-size:12px}
.gb{display:grid;place-items:center;width:50px;height:50px;border-radius:50%;background:#ffe5ec;color:var(--red);font:800 15px Manrope,sans-serif}
.pill{display:inline-block;padding:3px 10px;border-radius:20px;font-size:10px;font-weight:800;background:#ffe3ea;color:var(--red-dark)}
.pill.normal{background:#dff5f3;color:#0e6e6c}.pill.urgent{background:#fff0d6;color:#9a5b00}
.empty{padding:20px;background:#fff;border:1.5px dashed #efc4d0;border-radius:14px;color:var(--muted);font-size:13px}
.checker{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.result-box{font-size:13px;line-height:1.9;padding:14px;background:#fff1f5;border-radius:12px;margin-top:14px;min-height:56px}
.result-box.ok{background:#e9fff5;color:#126849}.result-box.no{background:#fff0d6;color:#8a5200}
.chart{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.gcard{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px;box-shadow:0 8px 24px #4722380a}
.gbig{display:inline-grid;place-items:center;width:56px;height:56px;border-radius:16px;background:linear-gradient(145deg,#ff5677,#d91442);color:#fff;font:800 20px Manrope,sans-serif;margin-bottom:10px}
.gcard p{font-size:11px;color:var(--muted);margin:6px 0 0;line-height:1.6}.gcard b{display:block;color:var(--navy);font-size:11px}
.faq{max-width:780px;margin:0 auto;display:grid;gap:10px}
.faq details{background:#fff;border:1px solid var(--line);border-radius:14px;padding:15px 18px}
.faq summary{font:700 14px Manrope,sans-serif;color:var(--navy);cursor:pointer}
.faq details[open]{border-color:#f2a9bb}.faq details p{font-size:13px;line-height:1.8;color:#66738a;margin:10px 0 0}
.helpline{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-top:20px}
.helpline span{background:#fff;border:1px solid var(--line);border-radius:30px;padding:9px 16px;font-size:12px;font-weight:700;color:var(--navy)}

/* ===================== CSS PART B2: SEPARATE MODULE SECTIONS ===================== */
.mod{padding:88px 0;position:relative}
.mod.pink{background:linear-gradient(180deg,#fff3f6,#ffe8ee)}
.mod.dark{background:radial-gradient(circle at 88% 12%,#d1174259,transparent 45%),linear-gradient(135deg,#13203a,#203461);color:#fff}
.mod-grid{display:grid;grid-template-columns:.9fr 1.1fr;gap:60px;align-items:center}
.mod-grid.flip .mod-info{order:2}
.mod-ico{width:70px;height:70px;border-radius:22px;display:grid;place-items:center;background:linear-gradient(145deg,#ff5677,#d91442);color:#fff;font-size:32px;box-shadow:0 16px 34px #e8295044;margin-bottom:22px}
.mod-info h2{font-size:clamp(32px,4vw,48px);letter-spacing:-1.8px;line-height:1.08;color:var(--navy);margin:14px 0 16px}
.mod-info>p{color:#65718a;font-size:16px;line-height:1.8;max-width:46ch;margin:0}
.dark .mod-info h2{color:#fff}.dark .mod-info>p{color:#c9d2e6}.dark .module-tag{background:var(--red)}
.ticks{list-style:none;padding:0;margin:24px 0 0;display:grid;gap:12px}
.ticks li{display:flex;align-items:center;gap:12px;font-weight:600;font-size:14px}
.ticks li:before{content:"✓";display:grid;place-items:center;flex:none;width:26px;height:26px;border-radius:50%;background:#dff5ec;color:#0f6e50;font-size:13px;font-weight:800}
.fcard{background:#fff;color:var(--ink);border:1px solid #f4dbe2;border-radius:28px;padding:38px;box-shadow:0 30px 70px rgba(23,37,65,.16)}
.fcard h3{font-size:23px;color:var(--navy);margin:0 0 4px}.fcard .sub{font-size:13px;color:#8791a4;margin-bottom:8px}
.fcard label{font-size:12.5px;margin:17px 0 7px}
.fcard input,.fcard select,.fcard textarea{padding:14px 15px;font-size:14px;border:1.5px solid #e5e8ef;border-radius:12px;background:#fafbfd}
.fcard input:focus,.fcard select:focus,.fcard textarea:focus{background:#fff;border-color:#ee829b}
.fcard .btn{width:100%;margin-top:24px;padding:16px;font-size:15px;border-radius:14px}
.frow{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.res{margin-top:50px}.res h3{font-size:21px;color:var(--navy);margin:28px 0 14px}
@media(max-width:950px){.mod{padding:58px 0}.mod-grid{grid-template-columns:1fr;gap:32px}.mod-grid.flip .mod-info{order:0}.fcard{padding:26px}}
@media(max-width:560px){.frow{grid-template-columns:1fr}}

/* ===================== CSS PART B3: NEW WELCOME PAGE ===================== */
.hero2{position:relative;overflow:hidden;color:#fff;padding:70px 0 0;background:radial-gradient(circle at 82% 25%,#e0214a66,transparent 42%),radial-gradient(circle at 10% 90%,#7a0f3a88,transparent 45%),linear-gradient(135deg,#190a17 0%,#47102a 50%,#8d1235 100%)}
.hero2:before{content:"";position:absolute;inset:0;background:radial-gradient(#ffffff14 1.2px,transparent 1.4px) 0 0/28px 28px;opacity:.5}
.h2-grid{position:relative;display:grid;grid-template-columns:1.05fr .95fr;gap:50px;align-items:center;padding-bottom:70px}
.h2-pill{display:inline-flex;align-items:center;gap:9px;background:#ffffff1a;border:1px solid #ffffff33;padding:8px 16px;border-radius:30px;font-size:12px;font-weight:700;letter-spacing:.3px}
.h2-pill i{width:9px;height:9px;border-radius:50%;background:#52e0a1;box-shadow:0 0 0 0 #52e0a1aa;animation:blink 1.8s infinite}
@keyframes blink{70%{box-shadow:0 0 0 10px #52e0a100}100%{box-shadow:0 0 0 0 #52e0a100}}
.hero2 h1{color:#fff;font-size:clamp(44px,5.6vw,76px);line-height:1.02;letter-spacing:-3.4px;margin:22px 0 18px;max-width:620px}
.h2-copy>p{max-width:520px;font-size:17px;line-height:1.8;color:#f3d3dc;margin:0 0 28px}
.quick{max-width:580px;background:#ffffff17;border:1px solid #ffffff33;border-radius:24px;padding:24px;backdrop-filter:blur(14px);box-shadow:0 24px 60px #0000004d}
.quick-title{font:800 15px Manrope,sans-serif;margin-bottom:14px}
.chips{display:grid;grid-template-columns:repeat(8,1fr);gap:8px}
.chip{display:block;margin:0;position:relative}
.chip input{position:absolute;opacity:0;width:0;height:0;padding:0;border:0}
.chip span{display:grid;place-items:center;height:46px;border-radius:12px;background:#ffffff1a;border:1.5px solid #ffffff38;color:#fff;font:800 14px Manrope,sans-serif;cursor:pointer;transition:background .2s,transform .15s}
.chip:hover span{background:#ffffff33;transform:translateY(-2px)}
.chip input:checked+span{background:#fff;color:var(--red-dark);border-color:#fff;box-shadow:0 10px 24px #00000040}
.chip input:focus-visible+span{outline:3px solid #7ee0dc;outline-offset:2px}
.quick-row{display:flex;gap:10px;margin-top:14px}
.quick-row input{flex:1;min-width:0;padding:15px 16px;font-size:14px;border:0;border-radius:12px;background:#fff}
.quick-row .btn{background:linear-gradient(115deg,#ff4d72,#e0183f);padding:15px 22px;font-size:14px;white-space:nowrap}
.h2-foot{display:flex;flex-wrap:wrap;align-items:center;gap:12px 22px;margin-top:26px}
.h2-link{font-weight:700;font-size:14px;border-bottom:2px solid #ffffff55;padding-bottom:2px;transition:border-color .2s}
.h2-link:hover{border-color:#fff}
.h2-proof{font-size:13px;color:#f3d3dc}.h2-proof b{color:#fff;font-size:16px}
.h2-visual{position:relative;min-height:540px}
.ring{position:absolute;inset:-14px -4px -14px 16px;border:2px dashed #ffffff40;border-radius:220px 220px 36px 36px}
.arch{position:absolute;inset:0 10px 0 30px;border-radius:210px 210px 30px 30px;overflow:hidden;border:6px solid #ffffff2e;box-shadow:0 40px 80px #00000066;background:#8d1235}
.arch img{width:100%;height:100%;object-fit:cover;display:block}
.arch:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,#2a0c1e99)}
.fl{position:absolute;z-index:2;display:flex;align-items:center;gap:12px;background:#fff;color:var(--ink);border-radius:18px;padding:13px 17px;box-shadow:0 18px 44px #00000040}
.fl strong{display:block;font:800 14px Manrope,sans-serif;color:var(--navy)}.fl small{font-size:11px;color:var(--muted)}
.fl-a{top:60px;left:-10px}.fl-b{top:46%;right:-16px}.fl-c{bottom:36px;left:6px}
.fl-ico{display:grid;place-items:center;width:40px;height:40px;border-radius:12px;background:#ffe5ec;color:var(--red);font-size:20px}
.fl-badge{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:linear-gradient(145deg,#ff5677,#d91442);color:#fff;font:800 15px Manrope,sans-serif}
.ecg{fill:none;stroke:var(--red);stroke-width:3;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:170;animation:ecg 2.2s linear infinite}
@keyframes ecg{from{stroke-dashoffset:170}to{stroke-dashoffset:-170}}
.wave{display:block;width:100%;height:64px;position:absolute;bottom:-1px;left:0}
.shortcuts{margin-top:-4px}
@media(max-width:950px){.hero2{padding-top:44px}.h2-grid{grid-template-columns:1fr;gap:34px;padding-bottom:60px}.h2-visual{min-height:400px;max-width:420px;margin:0 auto;width:100%}.fl-a{left:0}.fl-b{right:0}}
@media(max-width:560px){.chips{grid-template-columns:repeat(4,1fr)}.quick-row{flex-direction:column}.quick{padding:18px}.hero2 h1{letter-spacing:-2px}.h2-visual{min-height:340px}.fl{padding:10px 13px}.fl-b{top:42%}}

/* ===================== CSS PART B4: COLOUR THEME FOR THE WHOLE PAGE ===================== */
body{background:#fff7f9}
main{padding-bottom:30px}
.mod,.module,.how-section,.stories-section{position:relative;overflow:hidden}
.mod>.container,.module>.container,.how-section>.container,.stories-section>.container{position:relative;z-index:1}
.mod:before,.module:before,.how-section:before,.stories-section:before{content:"";position:absolute;width:420px;height:420px;border-radius:50%;right:-140px;top:-170px;background:var(--blob,#ffd3de);opacity:.6}
.mod:after,.module:after,.how-section:after,.stories-section:after{content:"";position:absolute;width:300px;height:300px;border-radius:50%;left:-110px;bottom:-130px;background:var(--blob2,#d4f1ed);opacity:.55}

/* each section gets its own colour */
#find{background:linear-gradient(180deg,#e4f6f3,#f4fffd);--blob:#bfeae4;--blob2:#ffd9e3}
#donate{--blob:#e0214a55;--blob2:#3d63b466}
#request{background:linear-gradient(180deg,#ffeaf0,#ffd5e0);--blob:#ffbfd0;--blob2:#fff0c9}
#board{background:linear-gradient(180deg,#fff7ec,#ffeed6);--blob:#ffdfae;--blob2:#ffd3de}
#directory{background:linear-gradient(180deg,#e6f7f4,#dbf2ee);--blob:#bfe9e2;--blob2:#ffd9e3}
#compat{background:linear-gradient(135deg,#2a0c1f,#561030 60%,#8c1236);--blob:#e0214a44;--blob2:#ffffff12}
#compat .section-head h2{color:#fff}#compat .section-head p{color:#f0cfd9}#compat .module-tag{background:var(--red)}
#eligibility{background:linear-gradient(180deg,#eaf1ff,#dce8ff);--blob:#c5d8ff;--blob2:#ffd9e3}
.how-section{background:linear-gradient(180deg,#fff7f9,#ffeef2);--blob:#ffd3de;--blob2:#e0f4f1}
.stories-section{background:linear-gradient(180deg,#ffe9ef,#ffdbe5);--blob:#ffc2d1;--blob2:#fff0c9}
#faq{background:linear-gradient(180deg,#fff8ee,#fff0dc);--blob:#ffe2b8;--blob2:#ffd3de}

/* colourful stats band */
.trust-strip{background:transparent;padding:22px 0 8px}
.stats{background:linear-gradient(110deg,#e92850,#9d1238);border:0;box-shadow:0 20px 44px #d31b4440}
.stat{border-right-color:#ffffff33}.stat strong{color:#fff}.stat small{color:#ffd9e2;font-size:11px}
.stat-icon{background:#ffffff26;color:#fff}

/* colourful shortcut cards */
.shortcut:nth-child(1){background:#e9faf7;border-color:#bfeae4}
.shortcut:nth-child(1) .panel-icon{background:linear-gradient(145deg,#2bb3ae,#0e7c7b)}
.shortcut:nth-child(2){background:#eaf0ff;border-color:#c7d6fb}
.shortcut:nth-child(2) .panel-icon{background:linear-gradient(145deg,#4a74d6,#1d3a8a)}
.shortcut:nth-child(3){background:#fff0f4;border-color:#f6c3d1}

/* colourful step cards */
.step{border-top:5px solid var(--red)}
.step:nth-child(1){border-top-color:#1a8f8d}.step:nth-child(1) .step-icon{background:#dff5f2;color:#0e7c7b}
.step:nth-child(2){border-top-color:#e9a23b}.step:nth-child(2) .step-icon{background:#fff0d6;color:#9a5b00}
.step:nth-child(4){border-top-color:#2f56b8}.step:nth-child(4) .step-icon{background:#e3ebff;color:#1d3a8a}

/* donate / request / footer polish */
.fcard{border-top:6px solid var(--red)}
#find .fcard{border-top-color:#1a8f8d}#eligibility .panel{border-top:5px solid #2f56b8}
footer{background:linear-gradient(135deg,#15233e,#3a0f2b)}

/* ===================== CSS PART B5: CHATBOT (BloodBot) ===================== */
.bot-fab{position:fixed;right:24px;bottom:24px;z-index:60;display:flex;align-items:center;gap:12px;border:0;background:none;padding:0;cursor:pointer}
.bot-hint{background:#fff;color:var(--navy);font:700 13px "DM Sans",sans-serif;padding:11px 17px;border-radius:16px 16px 4px 16px;box-shadow:0 12px 32px #2a0c1e33;border:1px solid #f4dbe2;animation:hintIn .6s .8s both}
.bot-fab.opened .bot-hint{display:none}
.orb{position:relative;display:grid;place-items:center;width:66px;height:66px;border-radius:50%;background:linear-gradient(145deg,#ff5677,#c8103a);color:#fff;font-size:29px;box-shadow:0 16px 38px #e829506e;transition:transform .2s}
.bot-fab:hover .orb{transform:scale(1.08) rotate(-6deg)}
.orb:before{content:"";position:absolute;inset:0;border-radius:50%;border:3px solid #ff5677;animation:ringPulse 2.2s infinite}
@keyframes ringPulse{0%{transform:scale(1);opacity:.8}100%{transform:scale(1.6);opacity:0}}
@keyframes hintIn{from{opacity:0;transform:translateX(14px)}to{opacity:1;transform:none}}
.bot-win{position:fixed;right:24px;bottom:104px;z-index:60;width:390px;max-width:calc(100vw - 28px);height:590px;max-height:calc(100vh - 130px);display:none;flex-direction:column;background:#fff;border-radius:26px;overflow:hidden;border:1px solid #f4dbe2;box-shadow:0 34px 90px #1a0a2a66}
.bot-win.open{display:flex;animation:botPop .3s cubic-bezier(.2,.9,.3,1.2)}
@keyframes botPop{from{opacity:0;transform:translateY(24px) scale(.94)}to{opacity:1;transform:none}}
.bot-head{display:flex;align-items:center;gap:13px;padding:18px 20px;color:#fff;background:radial-gradient(circle at 90% 0,#e0214a77,transparent 50%),linear-gradient(135deg,#2a0c1f,#6b1236)}
.bot-head strong{display:block;font:800 17px Manrope,sans-serif}.bot-head small{font-size:12px;color:#f3d3dc}
.bot-av{position:relative;display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:linear-gradient(145deg,#ff5677,#d91442);font-size:22px;flex:none}
.bot-av i{position:absolute;right:0;bottom:1px;width:12px;height:12px;border-radius:50%;background:#52e0a1;border:2px solid #4a0f2a}
.bot-x{margin-left:auto;width:34px;height:34px;border:0;border-radius:50%;background:#ffffff22;color:#fff;font-size:15px;cursor:pointer;transition:background .2s}
.bot-x:hover{background:#ffffff44}
.bot-msgs{flex:1;overflow-y:auto;padding:18px;display:flex;flex-direction:column;gap:11px;background:linear-gradient(180deg,#fff6f8,#fff);scroll-behavior:smooth}
.msg{max-width:86%;padding:12px 15px;border-radius:18px;font-size:13.5px;line-height:1.65;white-space:pre-line;overflow-wrap:anywhere;animation:msgIn .25s ease}
@keyframes msgIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.msg.bot{align-self:flex-start;background:#fff;color:var(--ink);border:1px solid #f4dbe2;border-bottom-left-radius:5px;box-shadow:0 6px 18px #4722380d}
.msg.user{align-self:flex-end;background:linear-gradient(115deg,#f43d62,#d91643);color:#fff;border-bottom-right-radius:5px;box-shadow:0 8px 20px #e829504a}
.typing{display:flex;gap:5px;padding:15px 17px}
.typing span{width:8px;height:8px;border-radius:50%;background:#e9a0b3;animation:dot 1.1s infinite}
.typing span:nth-child(2){animation-delay:.18s}.typing span:nth-child(3){animation-delay:.36s}
@keyframes dot{0%,60%,100%{transform:translateY(0);opacity:.5}30%{transform:translateY(-6px);opacity:1}}
.bot-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:2px}
.bot-chips button{border:1.5px solid #f2b7c5;background:#fff;color:var(--red-dark);padding:8px 14px;border-radius:30px;font:700 12.5px "DM Sans",sans-serif;cursor:pointer;transition:all .2s}
.bot-chips button:hover{background:var(--red);border-color:var(--red);color:#fff;transform:translateY(-2px)}
.bot-link{align-self:flex-start;background:var(--navy);color:#fff;padding:9px 16px;border-radius:30px;font-size:12.5px;font-weight:700;transition:background .2s}
.bot-link:hover{background:var(--red)}
.bot-form{display:flex;gap:9px;padding:13px;border-top:1px solid #f4dbe2;background:#fff}
.bot-form input{flex:1;min-width:0;padding:13px 18px;border:1.5px solid #ecd5dc;border-radius:30px;background:#fff8fa;font-size:14px}
.bot-form input:focus{border-color:#ee829b;background:#fff}
.bot-form button{flex:none;width:46px;height:46px;border:0;border-radius:50%;background:linear-gradient(145deg,#ff5677,#d91442);color:#fff;font-size:17px;cursor:pointer;box-shadow:0 8px 20px #e829504d;transition:transform .2s}
.bot-form button:hover{transform:scale(1.08)}
@media(max-width:600px){.bot-fab{right:14px;bottom:14px}.bot-hint{display:none}.orb{width:60px;height:60px}.bot-win{right:8px;left:8px;bottom:84px;width:auto;max-width:none;height:calc(100vh - 110px);border-radius:22px}}

/* ===================== CSS PART C: RESPONSIVE ===================== */
@media(max-width:950px){.hero-grid{gap:25px}.hero-visual{min-height:370px}.forms-grid{grid-template-columns:1fr 1fr}.stories-grid{grid-template-columns:1fr 1fr}.story-feature{grid-column:1/-1;min-height:230px}.footer-grid{grid-template-columns:1fr 1fr}.subscribe{grid-column:1/-1}.nav-links{gap:13px}.board,.checker{grid-template-columns:1fr}.chart{grid-template-columns:1fr 1fr}.shortcuts{grid-template-columns:1fr}}
@media(max-width:680px){nav{height:auto;min-height:70px;flex-wrap:wrap;padding:12px 0}.brand{font-size:21px}.nav-links{order:3;width:100%;overflow:auto;gap:20px;font-size:12px;padding-bottom:4px}.nav-links a{white-space:nowrap}.nav-wrap nav>.btn{margin-left:auto;padding:10px 12px;font-size:10px}.hero{padding:32px 0 40px}.hero-grid{grid-template-columns:1fr;gap:10px}.hero-visual{min-height:350px;margin:0 4px}.hero-photo{inset:8px 12px 8px 20px}.floating.one{right:0;top:20px}.floating.two{left:0;bottom:20px}h1{font-size:48px;letter-spacing:-2.4px}.hero-copy>p{font-size:13px}.stats{grid-template-columns:1fr 1fr;gap:10px;padding:14px 8px}.stat{justify-content:flex-start;border:0;padding:8px}.stat-icon{width:37px;height:37px;font-size:19px}.stat strong{font-size:19px}.stat small{font-size:9px}.forms-grid,.stories-grid,.steps,.chart{grid-template-columns:1fr}.story-feature{grid-column:auto}.section-head{margin-top:32px}.cta-band{padding:26px 23px;align-items:flex-start;flex-direction:column}.cta-band h2{font-size:23px}.footer-grid{grid-template-columns:1fr;gap:25px}.subscribe{grid-column:auto}.copyright{justify-content:center;text-align:center}.item{grid-template-columns:auto 1fr}.item .btn{grid-column:1/-1}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;scroll-behavior:auto!important;transition:none!important}}
</style>
</head>
<body>

<!-- ================= HTML 1: NAVIGATION ================= -->
<div class="nav-wrap"><nav class="container">
<a class="brand" href="#home"><span class="brand-icon">♥</span><span class="brand-name">Blood<span>Bridge</span><small>CONNECT • DONATE • SAVE LIVES</small></span></a>
<div class="nav-links"><a href="#home">Home</a><a href="#find">Find Donors</a><a href="#request">Request Blood</a><a href="#donate">Become a Donor</a><a href="#board">Requests</a><a href="#eligibility">Eligibility</a><a href="#faq">FAQ</a></div>
<a class="btn btn-small" href="#donate">♙ Join the community</a>
</nav></div>
{% if message %}<div class="toast" id="toast">✓ {{ message }}</div>{% endif %}

<!-- ================= HTML 2: WELCOME PAGE (HERO) ================= -->
<header class="hero2" id="home">
<div class="container h2-grid">

  <div class="h2-copy">
    <span class="h2-pill"><i></i> Donors needed every day</span>
    <h1>Every drop can save a life.</h1>
    <p>BloodBridge connects people who need blood with donors who are ready to give. Search by blood group, register as a donor, or post a request in minutes.</p>

    <form class="quick" action="/search" method="get">
      <div class="quick-title">Find a donor in seconds</div>
      <div class="chips">{% for g in groups %}<label class="chip"><input type="radio" name="blood_group" value="{{g}}" required><span>{{g}}</span></label>{% endfor %}</div>
      <div class="quick-row"><input name="city" placeholder="Enter your city, e.g. Lahore" required aria-label="City"><button class="btn" type="submit">Search donors →</button></div>
    </form>

    <div class="h2-foot">
      <a class="h2-link" href="#donate">♙ Become a donor</a>
      <a class="h2-link" href="#request">✚ Request blood</a>
      <span class="h2-proof"><b>{{ donor_count }}</b> donors · <b>{{ request_count }}</b> requests</span>
    </div>
  </div>

  <div class="h2-visual" aria-hidden="true">
    <div class="ring"></div>
    <div class="arch"><img src="https://images.unsplash.com/photo-1615461066841-6116e61058f4?auto=format&fit=crop&w=1200&q=85" alt=""></div>
    <div class="fl fl-a"><span class="fl-ico">♥</span><div><strong>Up to 3 lives</strong><small>can be helped by one donation</small></div></div>
    <div class="fl fl-b"><svg viewBox="0 0 120 40" width="96" height="32"><polyline class="ecg" points="0,22 28,22 38,8 50,34 62,4 72,22 120,22"/></svg><div><strong>Live community</strong><small>Donors are ready to help</small></div></div>
    <div class="fl fl-c"><span class="fl-badge">O−</span><div><strong>Universal donor</strong><small>can give to every group</small></div></div>
  </div>

</div>
<svg class="wave" viewBox="0 0 1440 70" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40C240 80 480 0 720 30s480 50 720 0V70H0z" fill="#fff7f9"/></svg>
</header>

<main class="container">

<!-- ================= HTML 3: QUICK SHORTCUTS (NEW) ================= -->
<section class="shortcuts" aria-label="Choose what you need">
<a class="shortcut" href="#find"><span class="panel-icon">⌕</span><div><strong>Find a Donor</strong><small>Search by group and city</small></div></a>
<a class="shortcut" href="#donate"><span class="panel-icon">♙</span><div><strong>Become a Donor</strong><small>Register in one minute</small></div></a>
<a class="shortcut" href="#request"><span class="panel-icon">✚</span><div><strong>Request Blood</strong><small>Tell donors what you need</small></div></a>
</section>

<!-- ================= HTML 4: LIVE STATS ================= -->
<section class="trust-strip" aria-label="BloodBridge impact"><div class="stats">
<div class="stat"><span class="stat-icon">♙</span><div><strong>{{ donor_count }}+</strong><small>Registered Donors</small></div></div>
<div class="stat"><span class="stat-icon">♥</span><div><strong>{{ request_count }}+</strong><small>Blood Requests Submitted</small></div></div>
<div class="stat"><span class="stat-icon">⚠</span><div><strong>{{ urgent_count }}</strong><small>Urgent / Critical Requests</small></div></div>
<div class="stat"><span class="stat-icon">♡</span><div><strong>More Hope</strong><small>For a healthier tomorrow</small></div></div>
</div></section>
{% if message %}<div class="flash">{{ message }}</div>{% endif %}

</main>

<!-- ================= HTML 5A: MODULE 1 — FIND A DONOR ================= -->
<section class="mod" id="find"><div class="container">
<div class="mod-grid">
  <div class="mod-info">
    <div class="mod-ico">⌕</div><span class="module-tag">Module 1 · Find a Donor</span>
    <h2>Find the right donor, fast.</h2>
    <p>Choose the blood group you need and the city. You see exact matches first, then donors whose blood is also safe for the patient.</p>
    <ul class="ticks"><li>Exact blood group matches</li><li>Compatible donors in the same city</li><li>One-tap call button on every result</li></ul>
  </div>
  <div class="fcard">
    <h3>Search donors</h3><div class="sub">Both fields are required.</div>
    <form action="/search" method="get">
      <div class="frow">
        <div><label for="search-group">Blood group</label><select id="search-group" name="blood_group" required><option value="">Choose</option>{% for g in groups %}<option value="{{g}}" {% if selected_group==g %}selected{% endif %}>{{g}}</option>{% endfor %}</select></div>
        <div><label for="search-city">City</label><input id="search-city" name="city" placeholder="e.g. Lahore" value="{{ selected_city }}" required></div>
      </div>
      <button class="btn" type="submit">⌕ &nbsp; Search donors</button>
    </form>
  </div>
</div>
{% if searched %}<div class="res">
  <h3>Exact matches for {{ selected_group }} in {{ selected_city }}</h3>
  {% if found %}<div class="board">{% for d in found %}<article class="item donor"><span class="gb">{{ d.blood_group }}</span><div><strong>{{ d.name }}</strong><small>{{ d.city }}</small></div><a class="btn btn-small" href="tel:{{ d.contact }}">Call {{ d.contact }}</a></article>{% endfor %}</div>
  {% else %}<p class="empty">No exact matches yet. Check the compatible donors below or try another city.</p>{% endif %}
  {% if compatible %}<h3>Also compatible with {{ selected_group }}</h3><div class="board">{% for d in compatible %}<article class="item urgent"><span class="gb">{{ d.blood_group }}</span><div><strong>{{ d.name }}</strong><small>{{ d.city }}</small></div><a class="btn btn-small btn-outline" href="tel:{{ d.contact }}">Call {{ d.contact }}</a></article>{% endfor %}</div>{% endif %}
</div>{% endif %}
</div></section>

<!-- ================= HTML 5B: MODULE 2 — BECOME A DONOR ================= -->
<section class="mod dark" id="donate"><div class="container"><div class="mod-grid flip">
  <div class="mod-info">
    <div class="mod-ico">♙</div><span class="module-tag">Module 2 · Become a Donor</span>
    <h2>Your blood group could be someone's hope.</h2>
    <p>Register once and appear in searches from people who need your group. It takes less than a minute.</p>
    <ul class="ticks"><li>Free and quick to register</li><li>Only name, group and city are shown publicly</li><li>Medical staff confirm your eligibility</li></ul>
  </div>
  <div class="fcard">
    <h3>Register as a donor</h3><div class="sub">Join the BloodBridge community.</div>
    <form action="/donor" method="post">
      <label for="donor-name">Full name</label><input id="donor-name" name="name" placeholder="Enter your full name" required maxlength="100">
      <div class="frow">
        <div><label for="donor-group">Blood group</label><select id="donor-group" name="blood_group" required><option value="">Choose</option>{% for g in groups %}<option value="{{g}}">{{g}}</option>{% endfor %}</select></div>
        <div><label for="donor-city">City</label><input id="donor-city" name="city" placeholder="Your city" required maxlength="100"></div>
      </div>
      <label for="donor-contact">Contact number</label><input id="donor-contact" name="contact" type="tel" placeholder="03xx xxxxxxx" required maxlength="30">
      <button class="btn" type="submit">♥ &nbsp; Register as donor</button>
    </form>
  </div>
</div></div></section>

<!-- ================= HTML 5C: MODULE 3 — REQUEST BLOOD ================= -->
<section class="mod pink" id="request"><div class="container"><div class="mod-grid">
  <div class="mod-info">
    <div class="mod-ico">✚</div><span class="module-tag">Module 3 · Request Blood</span>
    <h2>Need blood? Tell donors clearly.</h2>
    <p>Share the patient's details and how urgent it is. Critical requests appear first on the Requests Board.</p>
    <ul class="ticks"><li>Choose Normal, Urgent or Critical</li><li>Add hospital, city and units needed</li><li>For real emergencies, call the hospital directly</li></ul>
  </div>
  <div class="fcard">
    <h3>Submit a blood request</h3><div class="sub">Donors can call you directly.</div>
    <form action="/request" method="post">
      <label for="patient-name">Patient name</label><input id="patient-name" name="patient" placeholder="Enter patient name" required maxlength="100">
      <div class="frow">
        <div><label for="request-group">Blood group</label><select id="request-group" name="blood_group" required><option value="">Choose</option>{% for g in groups %}<option value="{{g}}">{{g}}</option>{% endfor %}</select></div>
        <div><label for="request-urgency">Urgency</label><select id="request-urgency" name="urgency">{% for u in urgency %}<option>{{u}}</option>{% endfor %}</select></div>
      </div>
      <label for="hospital-city">Hospital / city</label><input id="hospital-city" name="city" placeholder="Hospital name and city" required maxlength="150">
      <label for="request-contact">Contact number</label><input id="request-contact" name="contact" type="tel" placeholder="03xx xxxxxxx" required maxlength="30">
      <label for="details">Additional details</label><textarea id="details" name="details" placeholder="Units needed, ward, etc." maxlength="1000"></textarea>
      <button class="btn" type="submit">➤ &nbsp; Submit request</button>
    </form>
  </div>
</div></div></section>

<!-- ================= HTML 6: URGENT REQUESTS BOARD (NEW MODULE) ================= -->
<section class="module tint" id="board"><div class="container">
<div class="section-head" style="margin-top:0"><span class="module-tag">Module: Requests Board</span><h2>Who needs blood right now</h2><p>Critical and urgent requests are shown first. Tap Call to help directly.</p></div>
{% if board %}<div class="board">{% for r in board %}
<article class="item {{ r.urgency|lower }}"><span class="gb">{{ r.blood_group }}</span><div><strong>{{ r.patient }} <span class="pill {{ r.urgency|lower }}">{{ r.urgency }}</span></strong><small>{{ r.city }}{% if r.details %} · {{ r.details[:70] }}{% endif %}</small></div><a class="btn btn-small" href="tel:{{ r.contact }}">Call</a></article>{% endfor %}</div>
{% else %}<p class="empty">No requests yet. Submitted requests will appear here, with the most urgent first.</p>{% endif %}
</div></section>

<!-- ================= HTML 7: DONOR DIRECTORY (NEW MODULE) ================= -->
<section class="module" id="directory"><div class="container">
<div class="section-head" style="margin-top:0"><span class="module-tag">Module: Donor Directory</span><h2>Our newest donors</h2><p>Thank you to everyone who registered. Use Find a Donor to see contact details.</p></div>
{% if recent_donors %}<div class="board">{% for d in recent_donors %}
<article class="item donor"><span class="gb">{{ d.blood_group }}</span><div><strong>{{ d.name }}</strong><small>{{ d.city }}</small></div><span class="pill normal">Ready to donate</span></article>{% endfor %}</div>
{% else %}<p class="empty">No donors registered yet. Be the first one!</p>{% endif %}
</div></section>

<!-- ================= HTML 8: BLOOD COMPATIBILITY CHECKER (NEW MODULE) ================= -->
<section class="module tint" id="compat"><div class="container">
<div class="section-head" style="margin-top:0"><span class="module-tag">Module: Compatibility</span><h2>Who can give to whom</h2><p>Pick a blood group to see who it can help, and who can help it.</p></div>
<div class="checker">
<div class="panel"><div class="panel-heading"><div class="panel-icon">⇄</div><div><h2>Compatibility checker</h2><div class="sub">Instant answer for any blood group.</div></div></div>
<label for="cc-group">Blood Group</label><select id="cc-group" onchange="showCompat()"><option value="">Choose blood group</option>{% for g in groups %}<option>{{g}}</option>{% endfor %}</select>
<div class="result-box" id="cc-out">Choose a blood group to see the result.</div></div>
<div class="chart" style="grid-template-columns:1fr 1fr">{% for g in ["O-","O+","AB+","AB-"] %}<div class="gcard"><span class="gbig">{{ g }}</span><p><b>Gives to</b>{{ give[g]|join(', ') }}</p><p><b>Receives from</b>{{ take[g]|join(', ') }}</p></div>{% endfor %}</div>
</div></div></section>

<!-- ================= HTML 9: ELIGIBILITY CHECKER (NEW MODULE) ================= -->
<section class="module" id="eligibility"><div class="container">
<div class="section-head" style="margin-top:0"><span class="module-tag">Module: Eligibility</span><h2>Can I donate blood?</h2><p>A quick self-check. Final eligibility is always decided by medical staff.</p></div>
<div class="checker">
<div class="panel"><div class="panel-heading"><div class="panel-icon">✓</div><div><h2>Eligibility check</h2><div class="sub">Answer four quick questions.</div></div></div>
<label for="el-age">Age (years)</label><input id="el-age" type="number" min="1" max="100" placeholder="e.g. 25">
<label for="el-weight">Weight (kg)</label><input id="el-weight" type="number" min="1" max="250" placeholder="e.g. 60">
<label for="el-last">Months since last donation</label><input id="el-last" type="number" min="0" max="240" placeholder="0 if never donated: enter 12">
<label for="el-health">Do you feel healthy today (no fever, cold or infection)?</label><select id="el-health"><option value="yes">Yes</option><option value="no">No</option></select>
<button class="btn" type="button" onclick="checkElig()">Check eligibility</button>
<div class="result-box" id="el-out">Fill the form and press the button.</div></div>
<div class="panel"><div class="panel-heading"><div class="panel-icon">♡</div><div><h2>Before you donate</h2><div class="sub">Simple tips for a smooth donation.</div></div></div>
<div class="faq" style="gap:8px;margin:0"><details open><summary>Eat well and drink water</summary><p>Have a healthy meal and drink plenty of water before donating.</p></details><details><summary>Get enough sleep</summary><p>Rest well the night before so you feel strong on the day.</p></details><details><summary>Rest after donating</summary><p>Sit for a few minutes, have a snack and avoid heavy exercise for the day.</p></details></div></div>
</div></div></section>

<!-- ================= HTML 10: HOW IT WORKS ================= -->
<section class="how-section"><div class="container"><div class="section-head"><span class="eyebrow">Simple steps. Big impact.</span><h2>How BloodBridge works</h2><p>Four simple steps to turn a little kindness into meaningful support.</p></div><div class="steps">
<div class="step"><div class="step-icon">⌕</div><b>01. Search</b><p>Look for a registered donor by blood group and city.</p></div>
<div class="step"><div class="step-icon">♡</div><b>02. Connect</b><p>Use the available contact details to reach out.</p></div>
<div class="step"><div class="step-icon">♥</div><b>03. Give</b><p>Eligible donors can coordinate with the patient or hospital.</p></div>
<div class="step"><div class="step-icon">✦</div><b>04. Share Hope</b><p>Help grow a caring community that looks out for others.</p></div>
</div></div></section>

<!-- ================= HTML 11: STORIES ================= -->
<section class="stories-section"><div class="container"><div class="section-head"><span class="eyebrow">Compassion in action</span><h2>Real kindness changes everything.</h2><p>Every donor has the power to make a difference. Every request represents someone who needs support.</p></div>
<div class="stories-grid"><div class="story-feature"><img src="https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=1000&q=85" alt="Healthcare team working together"><div><strong>Care connects us all.</strong><p>Bringing people together around one simple mission: helping one another.</p></div></div>
<article class="story"><div class="quote-mark">“</div><p>Knowing there is a place to start looking for a donor can make a stressful moment feel a little less lonely.</p><div class="story-person"><span>👩🏻</span><div>Community member<small>BloodBridge story</small></div></div></article>
<article class="story"><div class="quote-mark">“</div><p>Donating blood is a small act for one person, but it can mean the world to someone else.</p><div class="story-person"><span>👨🏽</span><div>Volunteer donor<small>Community voice</small></div></div></article>
</div><p style="font-size:10px;color:#8a93a5;text-align:center;margin-top:15px">Sample stories for this student project demo; replace with verified testimonials when available.</p></div></section>

<!-- ================= HTML 12: FAQ (NEW MODULE) ================= -->
<section class="module" id="faq"><div class="container">
<div class="section-head" style="margin-top:0"><span class="module-tag">Module: FAQ</span><h2>Frequently asked questions</h2></div>
<div class="faq">
<details><summary>How does BloodBridge find a donor for me?</summary><p>You choose a blood group and city. We list exact matches first, then donors in the same city whose blood is also compatible.</p></details>
<details><summary>Is my phone number safe?</summary><p>Contact numbers are shown only in search results. The directory shows just name, group and city.</p></details>
<details><summary>How often can I donate?</summary><p>Most guidelines suggest waiting about three months between whole-blood donations. Always follow your local blood bank's advice.</p></details>
<details><summary>Is this a real emergency service?</summary><p>No. This is a student demo, so data is cleared when the server restarts. In an emergency, contact a hospital directly.</p></details>
</div>
<div class="helpline"><span>🏥 Call your nearest hospital</span><span>🚑 Ambulance: 1122 (Pakistan)</span></div>
</div></section>

<div class="container"><section class="cta-band"><div><h2>Your kindness could be someone's turning point.</h2><p>Join BloodBridge and help make donor connections easier in your community.</p></div><a class="btn" href="#donate">Become a Donor &nbsp; →</a></section></div>

<!-- ================= HTML 13: FOOTER ================= -->
<footer><div class="container"><div class="footer-grid">
<div><a class="brand" href="#home"><span class="brand-icon">♥</span><span class="brand-name" style="color:#fff">Blood<span>Bridge</span><small style="color:#c2ccdc">CONNECT • DONATE • SAVE LIVES</small></span></a><p>Connecting hearts. Bringing hope.<br>Every drop counts.</p></div>
<div><div class="footer-title">Explore BloodBridge</div><div class="footer-links"><a href="#home">Home</a><a href="#find">Find Donors</a><a href="#request">Request Blood</a><a href="#donate">Become a Donor</a><a href="#board">Requests Board</a><a href="#eligibility">Eligibility</a><a href="#compat">Compatibility</a><a href="#faq">FAQ</a></div></div>
<form class="subscribe" action="/subscribe" method="post"><div class="footer-title">Stay connected</div><label for="subscribe-email">Get BloodBridge updates</label><div class="subscribe-row"><input id="subscribe-email" type="email" name="email" placeholder="Your email address" required><button class="btn" type="submit">Subscribe</button></div><p>Demo subscription only — no emails are sent.</p></form>
</div><div class="copyright"><span>© 2026 BloodBridge. Student project demo.</span><span>Always confirm donor eligibility with medical professionals.</span></div></div></footer>

<!-- ================= HTML 14: CHATBOT (BloodBot) ================= -->
<button class="bot-fab" id="botFab" aria-label="Open BloodBot chat"><span class="bot-hint">Need help? Ask BloodBot</span><span class="orb">♥</span></button>
<section class="bot-win" id="botWin" role="dialog" aria-label="BloodBot chat">
  <div class="bot-head">
    <span class="bot-av">♥<i></i></span>
    <div><strong>BloodBot</strong><small>Online · replies instantly</small></div>
    <button class="bot-x" id="botClose" type="button" aria-label="Close chat">✕</button>
  </div>
  <div class="bot-msgs" id="botMsgs" aria-live="polite"></div>
  <form class="bot-form" id="botForm">
    <input id="botInput" placeholder="Type your question…" autocomplete="off" maxlength="200" aria-label="Message">
    <button type="submit" aria-label="Send">➤</button>
  </form>
</section>

<script>
/* ===== CHATBOT JAVASCRIPT ===== */
(function(){
  const fab=document.getElementById("botFab"), win=document.getElementById("botWin"), msgs=document.getElementById("botMsgs"),
        form=document.getElementById("botForm"), input=document.getElementById("botInput");
  let started=false;
  const scroll=()=>{msgs.scrollTop=msgs.scrollHeight};
  function add(text,who){const d=document.createElement("div");d.className="msg "+who;d.textContent=text;msgs.appendChild(d);scroll();return d}
  function chips(list){
    if(!list||!list.length)return;
    const w=document.createElement("div");w.className="bot-chips";
    list.forEach(c=>{const b=document.createElement("button");b.type="button";b.textContent=c;b.onclick=()=>send(c);w.appendChild(b)});
    msgs.appendChild(w);scroll();
  }
  function linkBtn(l){
    if(!l)return;
    const a=document.createElement("a");a.className="bot-link";a.href=l.href;a.textContent=l.label+" →";
    a.onclick=()=>{if(window.innerWidth<600)closeChat()};msgs.appendChild(a);scroll();
  }
  function typing(){const d=document.createElement("div");d.className="msg bot typing";d.innerHTML="<span></span><span></span><span></span>";msgs.appendChild(d);scroll();return d}
  async function send(text){
    text=text.trim();if(!text)return;
    document.querySelectorAll(".bot-chips").forEach(x=>x.remove());
    add(text,"user");input.value="";
    const t=typing();
    try{
      const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text})});
      const d=await r.json();
      await new Promise(ok=>setTimeout(ok,450));
      t.remove();add(d.reply,"bot");linkBtn(d.link);chips(d.chips);
    }catch(e){t.remove();add("Sorry, I could not reach the server. Please try again.","bot")}
  }
  function openChat(){
    win.classList.add("open");fab.classList.add("opened");
    if(!started){started=true;
      add("Assalam o Alaikum! 👋 I'm BloodBot, your BloodBridge helper. I can find donors, check blood compatibility and guide you step by step.","bot");
      chips(["Find a donor","Can I donate?","Who can give to A+?","Request blood","Emergency help"]);}
    setTimeout(()=>input.focus(),200);
  }
  function closeChat(){win.classList.remove("open");fab.classList.remove("opened")}
  fab.onclick=()=>win.classList.contains("open")?closeChat():openChat();
  document.getElementById("botClose").onclick=closeChat;
  form.addEventListener("submit",e=>{e.preventDefault();send(input.value)});
  document.addEventListener("keydown",e=>{if(e.key==="Escape")closeChat()});
})();
</script>

<!-- ================= JAVASCRIPT (small helpers) ================= -->
<script>
const GIVE = {{ give|tojson }}, TAKE = {{ take|tojson }};
function showCompat(){
  const g = document.getElementById("cc-group").value, o = document.getElementById("cc-out");
  o.innerHTML = g ? "<b>"+g+"</b> can give to: "+GIVE[g].join(", ")+"<br><b>"+g+"</b> can receive from: "+TAKE[g].join(", ") : "Choose a blood group to see the result.";
}
function checkElig(){
  const age = +document.getElementById("el-age").value, kg = +document.getElementById("el-weight").value,
        last = +document.getElementById("el-last").value, well = document.getElementById("el-health").value === "yes",
        o = document.getElementById("el-out"), why = [];
  if(!age || !kg){ o.className="result-box"; o.textContent="Please enter your age and weight."; return; }
  if(age < 18 || age > 65) why.push("age should be between 18 and 65");
  if(kg < 50) why.push("weight should be at least 50 kg");
  if(last < 3) why.push("wait at least 3 months since your last donation");
  if(!well) why.push("you should feel healthy on the day");
  if(why.length){ o.className="result-box no"; o.innerHTML="<b>Not eligible right now:</b> "+why.join("; ")+"."; }
  else { o.className="result-box ok"; o.innerHTML="<b>You look eligible!</b> Please register as a donor and confirm with medical staff."; }
}
{% if jump %}document.getElementById("{{ jump }}").scrollIntoView();{% endif %}
{% if message %}setTimeout(()=>{const t=document.getElementById("toast");if(t)t.classList.add("hide")},5000);{% endif %}
</script>
</body></html>
"""

# =====================================================================
#  SECTION 4: PYTHON ROUTES
# =====================================================================
def render_page(found=None, compatible=None, searched=False, selected_group="",
                selected_city="", message="", jump=""):
    rank = {"Critical": 0, "Urgent": 1, "Normal": 2}
    board = sorted(blood_requests, key=lambda r: rank.get(r["urgency"], 2))[:8]
    return render_template_string(PAGE, groups=GROUPS, urgency=URGENCY,
        give=CAN_GIVE_TO, take=CAN_RECEIVE_FROM,
        found=found, compatible=compatible, searched=searched,
        selected_group=selected_group, selected_city=selected_city,
        message=message, jump=jump, board=board, recent_donors=donors[::-1][:6],
        donor_count=len(donors), request_count=len(blood_requests),
        urgent_count=sum(1 for r in blood_requests if r["urgency"] != "Normal"))

@app.route("/")
def home():
    return render_page()

@app.route("/donor", methods=["POST"])
def register_donor():
    donors.append({
        "name": request.form.get("name", "").strip(),
        "blood_group": request.form.get("blood_group", "").strip(),
        "city": request.form.get("city", "").strip(),
        "contact": request.form.get("contact", "").strip(),
    })
    return render_page(message="Thank you! Your demo donor registration was submitted.", jump="donate")

@app.route("/request", methods=["POST"])
def request_blood():
    urgency = request.form.get("urgency", "Normal")
    blood_requests.append({
        "patient": request.form.get("patient", "").strip(),
        "blood_group": request.form.get("blood_group", "").strip(),
        "city": request.form.get("city", "").strip(),
        "contact": request.form.get("contact", "").strip(),
        "details": request.form.get("details", "").strip(),
        "urgency": urgency if urgency in URGENCY else "Normal",
    })
    return render_page(message="Your demo blood request was submitted. For real emergencies, contact a hospital directly.", jump="board")

@app.route("/search")
def search():
    group = request.args.get("blood_group", "").strip()
    city = request.args.get("city", "").strip()
    same_city = [d for d in donors if d["city"].casefold() == city.casefold()]
    found = [d for d in same_city if d["blood_group"] == group]
    compatible = [d for d in same_city if d["blood_group"] != group
                  and d["blood_group"] in CAN_RECEIVE_FROM.get(group, [])]
    return render_page(found=found, compatible=compatible, searched=True,
                       selected_group=group, selected_city=city, jump="find")

@app.route("/subscribe", methods=["POST"])
def subscribe():
    email = request.form.get("email", "").strip()
    return render_page(message=f"Thanks for your interest! Subscription is a demo feature ({email}).")


# =====================================================================
#  SECTION 5: CHATBOT BRAIN (BloodBot) – answers using the site's data
# =====================================================================
GROUP_RE = re.compile(r"(?<![a-z])(ab|a|b|o)\s*(\+|-|−|plus|minus|positive|negative|pos|neg)(?![a-z])", re.I)
FILLER = {"find", "search", "need", "needed", "looking", "for", "a", "an", "the", "donor", "donors", "blood",
          "group", "in", "at", "near", "from", "me", "please", "i", "want", "to", "is", "available", "any",
          "show", "get", "urgent", "urgently", "who", "can", "there", "are", "give", "donate", "of", "my",
          "city", "ok", "with", "and", "now", "hospital"}
MAIN_CHIPS = ["Find a donor", "Can I donate?", "Who can give to A+?", "Request blood", "Emergency help"]


def find_groups(text):
    found = []
    for m in GROUP_RE.finditer(text):
        sign = "+" if m.group(2).lower() in ("+", "plus", "positive", "pos") else "-"
        g = m.group(1).upper() + sign
        if g in GROUPS and g not in found:
            found.append(g)
    return found


def find_city(text):
    m = re.search(r"\b(?:in|at|near|from)\s+([a-z][a-z .]{1,40})$", text)
    part = m.group(1) if m else GROUP_RE.sub(" ", text)
    return " ".join(w for w in re.findall(r"[a-z]+", part) if w not in FILLER)


def donor_lines(items, with_group):
    return "\n".join(f"• {d['name']}" + (f" ({d['blood_group']})" if with_group else "") +
                     f" — {d['contact']}" for d in items[:5])


def bot_reply(text):
    t = text.lower().strip()
    groups = find_groups(t)
    R = lambda reply, chips=None, link=None: {"reply": reply, "chips": chips or [], "link": link}
    go = lambda label, href: {"label": label, "href": href}

    if not t:
        return R("Please type a message, or tap one of the options below.", MAIN_CHIPS)
    if re.search(r"\b(hi|hello|hey|salam|assalam|aoa)\b", t) and len(t.split()) <= 4:
        return R("Assalam o Alaikum! 👋 I'm BloodBot. I can find donors, check blood compatibility, "
                 "see if you can donate and guide you through requests. What do you need?", MAIN_CHIPS)
    if re.search(r"\b(thanks|thank|shukriya|bye|goodbye)\b", t):
        return R("You're welcome! ❤️ Thank you for caring. Every donor and every request matters.", ["Find a donor"])

    # blood compatibility
    in_city = re.search(r"\b(?:in|at|near)\s+[a-z]", t)
    if groups and re.search(r"give|receive|compatib|who can|can donate|donate to|universal|match", t) and not in_city:
        if len(groups) >= 2:
            d, r = groups[0], groups[1]
            ok = r in CAN_GIVE_TO[d]
            return R(f"{'✅ Yes' if ok else '❌ No'}, {d} blood {'can' if ok else 'cannot'} be given to a {r} patient.\n\n"
                     f"{r} can receive from: {', '.join(CAN_RECEIVE_FROM[r])}", ["Find a donor"],
                     go("See the blood chart", "#compat"))
        g = groups[0]
        return R(f"🩸 {g} can give to: {', '.join(CAN_GIVE_TO[g])}\n\n🩸 {g} can receive from: {', '.join(CAN_RECEIVE_FROM[g])}",
                 [f"Find {g} donors", "Can I donate?"], go("Open compatibility chart", "#compat"))

    # donor search (group given)
    if groups:
        g, city = groups[0], find_city(t)
        if not city:
            return R(f"Got it, {g}. Which city? Type it like this: {g} Lahore")
        same = [d for d in donors if city and (city in d["city"].lower() or d["city"].lower() in city)]
        exact = [d for d in same if d["blood_group"] == g]
        compat = [d for d in same if d["blood_group"] != g and d["blood_group"] in CAN_RECEIVE_FROM[g]]
        if not exact and not compat:
            return R(f"😔 No {g} donors are registered in {city.title()} yet.\nYou can post a request so donors see it, "
                     "or try a nearby city.", ["Request blood", "Emergency help"], go("Open Request Blood", "#request"))
        out = f"🔎 Results for {g} in {city.title()}:\n"
        if exact:
            out += f"\n✅ Exact matches:\n{donor_lines(exact, False)}\n"
        if compat:
            out += f"\n🟡 Also compatible:\n{donor_lines(compat, True)}\n"
        return R(out.strip(), ["Request blood", "Can I donate?"], go("Open Find a Donor", "#find"))

    if re.search(r"eligib|can i donate|am i (?:able|allowed)|\bage\b|weight|allowed to donate", t):
        return R("✅ You can usually donate if you:\n• are 18–65 years old\n• weigh at least 50 kg\n• feel healthy (no fever, cold or infection)\n"
                 "• waited 3+ months since your last donation\n\nA medical professional makes the final decision.",
                 ["How do I register?", "Donation tips"], go("Try the eligibility checker", "#eligibility"))
    if re.search(r"register|become a donor|sign up|join|want to donate|be a donor", t):
        return R("♥ Becoming a donor takes under a minute:\n1. Open Become a Donor\n2. Enter name, blood group, city and phone\n3. Press Register\n\n"
                 "You then appear in searches for your blood group.", ["Can I donate?"], go("Open Become a Donor", "#donate"))
    if re.search(r"request|post a|need blood|i need|patient|looking for blood", t):
        return R("✚ To request blood:\n1. Open Request Blood\n2. Add patient name, blood group, hospital/city and phone\n"
                 "3. Choose Normal, Urgent or Critical\n\nCritical requests show first on the Requests Board.",
                 ["Find a donor", "Emergency help"], go("Open Request Blood", "#request"))
    if re.search(r"emergency|urgent|ambulance|accident|critical|asap", t):
        return R("🚨 In an emergency, call your nearest hospital or ambulance first (Pakistan: 1122).\n"
                 "Then post a Critical request here so donors can reach you quickly.",
                 ["Request blood", "Find a donor"], go("Post a Critical request", "#request"))
    if re.search(r"how often|again|last donation|gap|months", t):
        return R("🕒 Most guidelines suggest waiting about 3 months between whole-blood donations. "
                 "Follow your local blood bank's advice.", ["Can I donate?"])
    if re.search(r"tip|before|after|prepare|eat|drink|rest", t):
        return R("💡 Donation tips:\n• Eat a healthy meal and drink plenty of water first\n• Sleep well the night before\n"
                 "• Afterwards, rest, have a snack and avoid heavy exercise today", ["Can I donate?"])
    if re.search(r"how many|stats|count|total", t):
        urgent = sum(1 for r in blood_requests if r["urgency"] != "Normal")
        return R(f"📊 Right now: {len(donors)} registered donors, {len(blood_requests)} requests ({urgent} urgent or critical).",
                 ["Find a donor"], go("Open Requests Board", "#board"))
    if re.search(r"find|search|donor", t):
        return R("Sure! Tell me the blood group and city, for example:\n\nA+ Lahore\nor: find O- donors in Karachi")

    return R("I'm not sure I understood 🤔. I can help with finding donors, blood compatibility, eligibility, "
             "registering and requests. Try one of these:", MAIN_CHIPS)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    return jsonify(bot_reply(str(data.get("message", ""))[:200]))


# =====================================================================
#  SECTION 6: BLOODBOT PRO + WELCOME PAGE DONOR POPUP
#  Smarter health answers + donor results that pop up on the welcome page
# =====================================================================

# ---------- 6A: HEALTH KNOWLEDGE BASE ----------
# (key, pattern, status, English answer, Roman Urdu answer, waiting days)
# status: yes = can usually donate, wait = not yet, check = ask a doctor, no = cannot
HEALTH_TOPICS = [
    ("smoking", r"smok|cigar|cigret|cigrette|sigret|vap(e|ing)\b|sheesha|shisha|hookah|huqq?a|tobacco|naswar|gutka|\bpaan\b", "yes",
     "Smoking or tobacco does not stop you from donating. Avoid it for at least 2-3 hours before and after, as it can raise blood pressure or make you dizzy.",
     "Smoking ya tobacco ki wajah se aap donate karne se nahi rukte. Donation se kam az kam 2-3 ghante pehle aur baad mein smoke na karein, warna BP barh sakta hai ya chakkar aa sakte hain.", 0),
    ("alcohol", r"alcohol|sharab|sharaab|\bwine\b|\bbeer\b|drunk", "wait",
     "Do not donate while under the influence. Avoid alcohol for at least 24 hours before donating.",
     "Nashe ki halat mein donate nahi kar sakte. Donation se kam az kam 24 ghante pehle alcohol na lein.", 1),
    ("cannabis", r"charas|cannabis|weed\b|marijuana|\bbhang\b", "check",
     "You cannot donate while under the influence. Tell the medical staff honestly about your use.",
     "Nashe ki halat mein donate nahi kar sakte. Medical staff ko sach batayein.", 0),
    ("injected_drugs", r"inject\w* drug|drug\w* inject|heroin|nashe? k[ae] (injection|teek[ae])", "no",
     "Anyone who has injected non-prescribed drugs should not donate, because of infection risk.",
     "Jis ne bina doctor ke nashe ke injection liye hon, wo infection ke khatre ki wajah se donate na kare.", 0),
    ("diabetes", r"diabet|\bsugar\b|insulin", "check",
     "Diabetes controlled by diet or tablets is often acceptable if you feel well. With insulin, rules differ between blood banks, so ask first.",
     "Agar sugar diet ya goliyon se control mein hai aur tabiyat theek hai to aksar donate ho sakta hai. Insulin lete hain to har blood bank ka rule alag hai, pehle pooch lein.", 0),
    ("blood_pressure", r"blood pressure|\bbp\b|hypertension", "check",
     "Controlled blood pressure is usually fine, even with medicine. It is checked on the day; very high or very low readings mean waiting.",
     "Control mein BP ho to aksar theek hai, dawai ke saath bhi. Us din BP check hota hai; bohat high ya bohat low ho to intezar karna parta hai.", 0),
    ("heart", r"heart|\bdil k[aiey]\b|angina|bypass|stent", "check",
     "With any heart disease you need a doctor's clearance before donating. Many blood banks will not accept it.",
     "Dil ki kisi bhi bimari mein pehle doctor ki ijazat zaroori hai. Bohat se blood bank accept nahi karte.", 0),
    ("cancer", r"cancer|leuk[a]?emia|lymphoma|chemo", "check",
     "Blood cancers rule out donation. For other cancers it depends on type and treatment, so ask your doctor.",
     "Blood cancer wale donate nahi kar sakte. Baqi cancer mein type aur ilaaj par depend karta hai, doctor se poochein.", 0),
    ("hep_hiv", r"hepatitis ?[bc]\b|\bhiv\b|\baids\b|kala (yarqan|yarkan)", "no",
     "People with Hepatitis B, Hepatitis C or HIV must not donate blood.",
     "Hepatitis B, Hepatitis C ya HIV wale blood donate nahi kar sakte.", 0),
    ("jaundice", r"jaundice|yarqan|yarkan|peelia|hepatitis(?! ?[bc]\b)", "check",
     "It depends on the cause of the jaundice or hepatitis. Get tested and show your reports to the blood bank.",
     "Yarqan ya hepatitis ki wajah par depend karta hai. Test karwa kar reports blood bank ko dikhayein.", 0),
    ("thalassemia", r"thal[a]?ss?[a]?emia", "check",
     "Thalassemia major patients cannot donate. With thalassemia minor it depends on your haemoglobin level.",
     "Thalassemia major wale donate nahi kar sakte. Minor mein aap ke haemoglobin (HB) par depend karta hai.", 0),
    ("anemia", r"an[a]?emi|khoon ki kami|low (hb|h[a]?emoglobin|iron)|hb (kam|low)", "wait",
     "Wait until the anaemia is treated and your haemoglobin is normal.",
     "Pehle khoon ki kami ka ilaaj karein. HB normal hone ke baad donate karein.", 0),
    ("asthma", r"asthma|\bdama\b|allerg", "yes",
     "Asthma or allergies are usually fine if you feel well and are breathing normally on the day.",
     "Dama ya allergy mein aksar donate ho sakta hai, agar us din tabiyat aur saans theek ho.", 0),
    ("thyroid", r"thyroid", "check",
     "A stable, treated thyroid problem is often acceptable. Confirm with the blood bank.",
     "Thyroid control mein ho to aksar donate ho sakta hai. Blood bank se confirm karein.", 0),
    ("serious", r"epilep|mirgi|seizure|kidney|gurd[ae]|liver (disease|problem)|jigar|bleeding disorder|h[a]?emophilia", "check",
     "This condition often rules out donation. Please get a doctor's advice first.",
     "Is bimari mein aksar donate karne ki ijazat nahi hoti. Pehle doctor se mashwara karein.", 0),
    ("tb", r"\btb\b|tuberculosis", "wait",
     "Do not donate during TB or its treatment. Ask the blood bank how long to wait after being cured.",
     "TB ya us ke ilaaj ke dauran donate na karein. Theek hone ke baad kitna intezar karna hai, blood bank se poochein.", 0),
    ("mosquito_typhoid", r"malaria|dengue|typhoid", "wait",
     "Wait until you have fully recovered. The waiting time can be several months, so confirm with the blood bank.",
     "Mukammal theek hone tak intezar karein. Ye intezar kai mahine ka ho sakta hai, blood bank se confirm karein.", 0),
    ("infection", r"\bcold\b|\bflu\b|fever|bukh?aa?r|cough|khansi|zukam|nazla|infection|covid|corona|sore throat|gala kharab", "wait",
     "Do not donate while sick. Wait about 14 days after you have fully recovered.",
     "Bimari mein donate na karein. Mukammal theek hone ke taqreeban 14 din baad karein.", 14),
    ("antibiotics", r"antibiotic", "wait",
     "Finish the course and recover from the infection first, usually about 14 days.",
     "Pehle course poora karein aur infection theek hone dein, aam tor par taqreeban 14 din.", 14),
    ("painkillers", r"panadol|paracetamol|brufen|ibuprofen|aspirin|disprin|pain ?killer", "yes",
     "Common painkillers are usually fine for whole blood. Aspirin can matter for platelet donation.",
     "Aam painkiller ke saath whole blood aksar de sakte hain. Platelets dene hon to aspirin ka zaroor batayein.", 0),
    ("thinners", r"blood thinner|warfarin|anticoagul|khoon patla", "check",
     "Blood thinners usually mean you cannot donate while taking them. Never stop a medicine just to donate.",
     "Khoon patla karne wali dawai ke dauran aksar donate nahi kar sakte. Sirf donate karne ke liye dawai band na karein.", 0),
    ("acne_hair_meds", r"isotretinoin|accutane|finasteride|dutasteride|acitretin", "wait",
     "This medicine needs a waiting period after the last dose. Ask the blood bank how long.",
     "Is dawai ki aakhri dose ke baad intezar zaroori hai. Muddat blood bank se poochein.", 0),
    ("tattoo", r"tatt?oo|pierc|naak|kaan (chhidw|chidw)", "wait",
     "After a tattoo or piercing, wait about 6 months (some countries allow less).",
     "Tattoo ya piercing ke baad taqreeban 6 mahine intezar karein (kuch mulkon mein kam bhi hai).", 180),
    ("hijama", r"hijama|cupping|acupuncture", "wait",
     "After hijama, cupping or acupuncture there is usually a waiting period of a few months. Confirm with the blood bank.",
     "Hijama, cupping ya acupuncture ke baad aksar chand mahine intezar hota hai. Blood bank se confirm karein.", 0),
    ("dental", r"dentist|dental|tooth|teeth|\bdaa?nt\b", "check",
     "Simple dental work usually needs only a short wait; extraction or infection needs longer. Tell the staff.",
     "Daant ke chote kaam ke baad thora intezar kaafi hota hai; daant nikalwane ya infection mein zyada. Staff ko batayein.", 0),
    ("surgery", r"surgery|operation", "wait",
     "After major surgery, wait about 6 months and be fully recovered.",
     "Baray operation ke baad taqreeban 6 mahine aur mukammal recovery ka intezar karein.", 180),
    ("transfusion", r"transfusion|khoon (lagwa|chadh|charh)|received blood", "wait",
     "If you received blood, wait at least 12 months. Some blood banks do not accept such donors at all.",
     "Agar aap ko khoon laga hai to kam az kam 12 mahine intezar karein. Kuch blood bank aise donor lete hi nahi.", 365),
    ("vaccine", r"vaccin|teek[ae]\b|booster", "check",
     "Many vaccines need no wait if you feel well; live vaccines usually need about 4 weeks.",
     "Bohat si vaccines ke baad tabiyat theek ho to intezar nahi; live vaccine mein aam tor par 4 hafte.", 0),
    ("pregnancy", r"pregnan|\bhamal\b|\bhaml[ae]\b|delivery|miscarriage|abortion", "wait",
     "Do not donate during pregnancy. After it, wait at least as long as the pregnancy lasted (about 9 months after birth).",
     "Pregnancy mein donate na karein. Delivery ke baad kam az kam utna arsa (taqreeban 9 mahine) intezar karein.", 0),
    ("breastfeeding", r"breast ?feed|doodh pila|feeding (my )?baby|lactat", "wait",
     "It is not advised to donate while breastfeeding.",
     "Bachay ko doodh pilane ke dauran donate karna munasib nahi.", 0),
    ("periods", r"\bperiods?\b|menstr|mahwari|\bmenses\b", "yes",
     "You can usually donate during periods if you feel well and your haemoglobin is normal.",
     "Periods mein bhi aksar donate ho sakta hai agar tabiyat theek aur HB normal ho.", 0),
    ("fasting", r"\bfast(ing)?\b|\broz[ae]y?\b|ramzan|ramadan|empty stomach|khali pait", "wait",
     "Do not donate on an empty stomach or while fasting. Eat and drink first, for example after iftar.",
     "Khali pait ya rozay mein donate na karein. Pehle kuch kha pi lein, jaise iftar ke baad.", 0),
    ("last_donation", r"last donat|donated|donate kiya|khoon diya|blood diya", "wait",
     "Leave about 3 months between whole blood donations.",
     "Do whole blood donations ke darmiyan taqreeban 3 mahine ka waqfa rakhein.", 90),
    ("medicine", r"medicine|medication|dawa|dawai|dawayi|tablet|\bgoli", "check",
     "It depends on the medicine and why you take it. Tell the staff its exact name, and do not stop it just to donate.",
     "Ye dawai aur us ki wajah par depend karta hai. Staff ko dawai ka naam batayein, aur donate ke liye dawai band na karein.", 0),
]

# ---------- 6B: GENERAL QUESTIONS ----------
GENERAL_TOPICS = [
    (r"between (two )?donations|donate again|dobara (kab|donate|khoon)|kitn[ei] (arse|din|mahine) (baad|bad)",
     "Leave about 3 months between whole blood donations, and follow your blood bank's advice.",
     "Do whole blood donations ke darmiyan taqreeban 3 mahine ka waqfa rakhein, aur blood bank ki advice follow karein."),
    (r"never donated|first time|pehli (baar|bar|dafa)|kabhi (donate )?(nahi|nhi)",
     "First time is fine. Be 18-65, at least 50 kg and feeling well; eat, drink water and tell the staff it is your first donation.",
     "Pehli baar bhi bilkul de sakte hain. Umar 18-65, wazan kam az kam 50 kg aur tabiyat theek ho; kuch kha pi kar jayein aur staff ko batayein ke pehli baar hai."),
    (r"hurt|painful|dard|needle|sui\b",
     "You feel a quick pinch from the needle. Most people are comfortable after that.",
     "Sui lagte waqt halki si chubhan hoti hai, us ke baad aksar log aaram mein rehte hain."),
    (r"weak|kamzor|side effect|nuqsan|harmful",
     "Healthy donors usually recover well. Some feel light-headed for a short while, so rest, drink water and eat a snack.",
     "Sehatmand donor aam tor par jaldi recover karte hain. Kuch der chakkar aa sakte hain, is liye aaram karein, pani piyein aur kuch khayein."),
    (r"dizz|chakk?ar|faint|behosh",
     "Lie down, raise your legs, drink fluids and tell the staff. If it does not settle, see a doctor.",
     "Lait jayein, paon oonchay karein, pani piyein aur staff ko batayein. Theek na ho to doctor ko dikhayein."),
    (r"how much blood|kitna (khoon|blood)|how many (ml|bottle)",
     "A whole blood donation is usually about 450 ml. Your body replaces it over time.",
     "Aik donation mein aam tor par taqreeban 450 ml khoon liya jata hai. Jism isay dobara bana leta hai."),
    (r"^(?!.*(between|wait|gap|again|dobara|after|baad)).*(how long|kitna (time|waqt|der)|duration)",
     "The blood draw takes about 10 minutes; the whole visit is usually under an hour.",
     "Khoon nikalne mein taqreeban 10 minute lagte hain, poora process aam tor par aik ghante se kam."),
    (r"is it safe|safe hai|infection from donat|new needle",
     "Donation is safe when a new sterile needle is used once for each donor. Check this at the centre.",
     "Har donor ke liye nayi sterile sui sirf aik baar use ho to donation safe hai. Centre par ye zaroor dekhein."),
    (r"(know|check|find out|pata).{0,25}(blood )?group|group (kaise|kese|kesy|pata)",
     "A simple blood test at any lab or blood bank tells you your blood group.",
     "Kisi bhi lab ya blood bank se aik simple test se blood group pata chal jata hai."),
    (r"universal",
     "O- is the universal red cell donor. AB+ is the universal red cell recipient.",
     "O- universal donor hai (red cells). AB+ universal recipient hai."),
    (r"plasma|platelet",
     "Platelets and plasma can be donated separately, with their own rules and gaps. This site lists blood groups only, so ask a blood bank.",
     "Platelets aur plasma alag se donate hote hain aur un ke rules alag hain. Ye site sirf blood group dikhati hai, blood bank se poochein."),
    (r"privacy|my (number|data)|delete|remove my",
     "Your number appears in donor search results. This demo has no delete button, and data clears when the server restarts.",
     "Aap ka number donor search results mein nazar aata hai. Is demo mein delete button nahi, server restart par data khatam ho jata hai."),
    (r"what is bloodbridge|about (this|bloodbridge)|who are you|tum kaun|ap kon|aap kaun",
     "I am BloodBot, a rule-based helper for BloodBridge, a student demo that connects donors and people who need blood.",
     "Main BloodBot hoon, BloodBridge ka helper. Ye aik student demo hai jo donors aur zarooratmandon ko milata hai."),
]

URDU_RE = re.compile(r"\b(kya|kia|hai|hain|hoon|hun|mein|mujhe|mujhy|nahi|nhi|skta|sakta|sakti|skti|kr|kar|karta|karti|krta|krti|"
                     r"pehle|phle|chahiye|chahye|meri|mera|kaise|kese|kesy|leta|leti|peeta|peeti|peta|wala|bhi|kitna|se)\b")
STATUS_RANK = {"yes": 0, "check": 1, "wait": 2, "no": 3}
STATUS_TITLE = {
    "yes": ("✅ Yes, you can usually donate.", "✅ Ji haan, aam tor par aap donate kar sakte hain."),
    "check": ("🩺 Maybe. Check with a doctor first.", "🩺 Shayad. Pehle doctor se confirm karein."),
    "wait": ("⏳ Not right now. Please wait.", "⏳ Abhi nahi. Thora intezar karein."),
    "no": ("❌ No, you should not donate.", "❌ Nahi, aap donate na karein."),
}

# extra Roman Urdu words that must not be read as a city name
FILLER.update({"mein", "main", "mai", "me", "chahiye", "chahye", "chaiye", "hai", "hain", "ka", "ki", "ke", "ko",
               "mujhe", "mujhy", "khoon", "koi", "se", "sy", "wala", "donor", "required"})


# ---------- 6C: SMART HELPERS ----------
def days_ago(t):
    """Reads '2 months ago' or '10 din pehle' and returns the number of days."""
    unit = r"(day|din|week|haft|month|mah|mnth|year|saal|sal)\w*"
    m = re.search(r"(\d+)\s*" + unit + r"\s+(?:ago|back|before|pehle|phle|pehly|hue|huay|hua)\b", t) \
        or re.search(r"\bsince\s+(\d+)\s*" + unit, t)
    if not m:
        return None
    size = {"day": 1, "din": 1, "week": 7, "haft": 7, "month": 30, "mah": 30, "mnth": 30}.get(m.group(2), 365)
    return int(m.group(1)) * size


def personal_checks(t, ur):
    """Checks age and weight written inside the message."""
    notes, status = [], "yes"
    age = re.search(r"(?:\bi am|\bi'm|\bim|\bage|\bumar|\bumr)\D{0,10}?(\d{1,2})\b(?!\s*(?:kg|kilo|day|week|month|din|haft|mah))", t) \
        or re.search(r"\b(\d{1,2})\s*(?:years? old|yrs? old|saal k[aiy]|sal k[aiy])", t)
    kg = re.search(r"\b(\d{2,3})\s*(?:kg|kilo)", t)
    if age:
        a = int(age.group(1))
        if a < 18 or a > 65:
            status = "wait" if a < 18 else "check"
            notes.append(f"Umar {a}: aam range 18-65 saal hai." if ur else f"Age {a}: the usual range is 18-65.")
        else:
            notes.append(f"Umar {a} theek hai." if ur else f"Age {a} is within range.")
    if kg:
        w = int(kg.group(1))
        if w < 50:
            status = "wait"
            notes.append(f"Wazan {w} kg: kam az kam 50 kg chahiye." if ur else f"Weight {w} kg: you need at least 50 kg.")
        else:
            notes.append(f"Wazan {w} kg theek hai." if ur else f"Weight {w} kg is fine.")
    return notes, status


def is_denied(t, pattern):
    """True for 'I don't have diabetes' or 'sugar nahi hai', so it is not counted."""
    found = re.search(pattern, t)
    before, after = t[:found.start()], t[found.end():]
    return bool(re.search(r"(don'?t have|do not have|never had|never|\bno|not have)\s+(any\s+|a\s+)?$", before)
                or re.match(r"\w*\s+(nahi|nhi)\s+(hai|he|h|hy|tha)\b", after))


def health_reply(t):
    """Builds one clear verdict, even if the person mentions several things."""
    ur = bool(URDU_RE.search(t))
    hits = [h for h in HEALTH_TOPICS if re.search(h[1], t) and not is_denied(t, h[1])]
    if any(h[0] == "vaccine" for h in hits):  # 'hepatitis B vaccine' is not the disease
        hits = [h for h in hits if h[0] not in ("hep_hiv", "jaundice")]
    if len(hits) > 1:  # drop the general 'medicine' answer when something specific matched
        hits = [h for h in hits if h[0] != "medicine"]
    notes, status = personal_checks(t, ur)
    if not hits and not notes:
        return None
    passed = days_ago(t)
    lines = []
    for key, _, topic_status, en, urdu, wait in hits[:4]:
        text = urdu if ur else en
        if passed is not None and wait and len(hits) == 1:
            if passed >= wait:
                topic_status = "yes"
                text += (f"\n\nAap ko {passed} din ho chuke hain, ye intezar poora ho gaya hai." if ur
                         else f"\n\nIt has been about {passed} days, so this waiting period is over.")
            else:
                left = wait - passed
                text += (f"\n\nAbhi taqreeban {left} din aur baqi hain." if ur
                         else f"\n\nAbout {left} more days to go.")
        lines.append("• " + text)
        if STATUS_RANK[topic_status] > STATUS_RANK[status]:
            status = topic_status
    lines += ["• " + n for n in notes]
    title = STATUS_TITLE[status][1 if ur else 0]
    if not hits and status == "yes":
        title = "ℹ️ Ye cheezein theek hain:" if ur else "ℹ️ These points are fine:"
    foot = ("Aakhri faisla blood bank ka medical staff karega." if ur
            else "The blood bank's medical staff make the final decision.")
    return {"reply": f"{title}\n\n" + "\n".join(lines) + f"\n\n{foot}",
            "chips": ["Can I donate?", "Donation tips", "How do I register?"],
            "link": {"label": "Try the eligibility checker", "href": "#eligibility"}}


# ---------- 6D: UPGRADED BRAIN (keeps your original bot for search, requests etc.) ----------
basic_bot_reply = bot_reply


def smart_bot_reply(text):
    t = text.lower().strip().replace("’", "'")
    searching = re.search(r"\b(need|needed|find|search|looking|chahiye|chahye|chaiye|required|patient|hospital|donors? (in|near))\b", t)
    wants_blood = re.search(r"need blood|blood chahiye|khoon chahiye|find .*donor|patient", t)
    if not (find_groups(t) and searching) and not wants_blood:
        answer = health_reply(t)
        if answer:
            return answer
        for pattern, en, urdu in GENERAL_TOPICS:
            if re.search(pattern, t) and not find_groups(t):
                return {"reply": urdu if URDU_RE.search(t) else en,
                        "chips": ["Can I donate?", "Find a donor"], "link": None}
    result = basic_bot_reply(text)
    if result["reply"].startswith("I'm not sure"):
        result["reply"] = (
            "Is sawal ka pakka jawab mere paas nahi 🤔. Andaza lagane ke bajaye blood bank ya doctor se poochein.\n\n"
            "Aap aise pooch sakte hain: 'main smoking karta hoon, donate kar sakta hoon?' ya 'tattoo 2 mahine pehle banwaya'."
            if URDU_RE.search(t) else
            "I don't have a reliable answer for that 🤔. Please ask a blood bank or doctor rather than guessing.\n\n"
            "You can ask things like: 'I smoke, can I donate?' or 'I got a tattoo 2 months ago'.")
    return result


bot_reply = smart_bot_reply  # the /chat route now uses the smart version


# ---------- 6E: DONOR SEARCH API FOR THE POPUP ----------
@app.route("/api/search")
def api_search():
    group = request.args.get("blood_group", "").strip()
    city = request.args.get("city", "").strip()
    same_city = [d for d in donors if d["city"].casefold() == city.casefold()]
    return jsonify(
        exact=[d for d in same_city if d["blood_group"] == group],
        compatible=[d for d in same_city if d["blood_group"] != group
                    and d["blood_group"] in CAN_RECEIVE_FROM.get(group, [])])


# ---------- 6F: POPUP DESIGN AND SCRIPT ----------
POPUP_HTML = r"""{% raw %}
<style>
.dpop{position:fixed;inset:0;z-index:80;display:none;align-items:center;justify-content:center;padding:16px;background:#14060fb3;backdrop-filter:blur(6px)}
.dpop.open{display:flex}
.dpop-box{width:min(560px,100%);max-height:85vh;display:flex;flex-direction:column;background:#fff;border-radius:24px;overflow:hidden;box-shadow:0 40px 90px #0008;animation:botPop .3s ease}
.dpop-head{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:20px 22px;color:#fff;background:linear-gradient(135deg,#e92850,#8d1235)}
.dpop-head strong{font:800 18px Manrope,sans-serif}
.dpop-x{flex:none;width:36px;height:36px;border:0;border-radius:50%;background:#ffffff2b;color:#fff;cursor:pointer}
.dpop-body{overflow-y:auto;padding:18px 20px;background:#fff8fa}
.dpop-body h4{margin:6px 0 10px;color:var(--navy);font:800 14px Manrope,sans-serif}
.dpop-body .item{margin-bottom:10px}
.dpop-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
@media(max-width:560px){.dpop-body .item{grid-template-columns:auto 1fr}.dpop-body .item .btn{grid-column:1/-1}}
</style>
<div class="dpop" id="dpop" role="dialog" aria-modal="true" aria-labelledby="dpopTitle">
  <div class="dpop-box">
    <div class="dpop-head"><strong id="dpopTitle">Available donors</strong><button class="dpop-x" id="dpopX" type="button" aria-label="Close">✕</button></div>
    <div class="dpop-body" id="dpopBody" aria-live="polite"></div>
  </div>
</div>
<script>
(function(){
  const form=document.querySelector("form.quick"), pop=document.getElementById("dpop"),
        body=document.getElementById("dpopBody"), title=document.getElementById("dpopTitle");
  if(!form)return;
  function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text)e.textContent=text;return e}
  const close=()=>pop.classList.remove("open");
  function list(heading,items,cls){
    if(!items.length)return;
    body.appendChild(el("h4","",heading+" ("+items.length+")"));
    items.forEach(d=>{
      const card=el("article","item "+cls), info=el("div"), call=el("a","btn btn-small","Call "+d.contact);
      info.append(el("strong","",d.name),el("small","",d.city));
      call.href="tel:"+d.contact;
      card.append(el("span","gb",d.blood_group),info,call);
      body.appendChild(card);
    });
  }
  function action(label,href,cls){
    const a=el("a",cls,label);a.href=href;a.onclick=close;return a;
  }
  form.addEventListener("submit",async e=>{
    e.preventDefault();
    const data=new FormData(form), query=new URLSearchParams(data);
    title.textContent=data.get("blood_group")+" donors in "+data.get("city").trim();
    body.textContent="Searching…";
    pop.classList.add("open");
    document.getElementById("dpopX").focus();
    try{
      const r=await fetch("/api/search?"+query);
      if(!r.ok)throw new Error();
      const d=await r.json();
      body.textContent="";
      list("Exact matches",d.exact,"donor");
      list("Also compatible",d.compatible,"urgent");
      if(!d.exact.length&&!d.compatible.length) body.appendChild(el("p","empty","No donors found in this city yet. Post a request or try another city."));
      const row=el("div","dpop-actions");
      row.append(action("Request blood","#request","btn btn-small"),action("Become a donor","#donate","btn btn-small btn-outline"));
      body.appendChild(row);
    }catch(err){body.textContent="Could not load donors. Please try again."}
  });
  // popup opens by itself as soon as both blood group and city are chosen
  form.addEventListener("change",()=>{if(form.checkValidity())form.requestSubmit()});
  document.getElementById("dpopX").onclick=close;
  pop.addEventListener("click",e=>{if(e.target===pop)close()});
  document.addEventListener("keydown",e=>{if(e.key==="Escape")close()});
})();
</script>
{% endraw %}"""

PAGE = PAGE.replace("</body>", POPUP_HTML + "\n</body>")
PAGE = PAGE.replace('chips(["Find a donor","Can I donate?",', 'chips(["Find a donor","Can I donate?","I smoke, can I donate?",')


if __name__ == "__main__":
    app.run(debug=False, port=5051)