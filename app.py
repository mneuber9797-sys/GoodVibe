import streamlit as st
import streamlit.components.v1 as components
import json
import os
import base64
import random
import time
import hmac
import math
import html as html_lib
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
import requests
from cryptography.fernet import Fernet, InvalidToken

# ==========================================
# 1. SEITEN-KONFIGURATION & ZEITZONE
# ==========================================
st.set_page_config(
    page_title="GoodVibe",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed"
)

TZ = ZoneInfo("Europe/Berlin")

def get_today() -> date:
    return datetime.now(TZ).date()

def get_today_str() -> str:
    return get_today().isoformat()

def get_month_key(d: date = None) -> str:
    if d is None:
        d = get_today()
    return d.strftime("%Y-%m")

MONTH_NAMES_DE = {
    "01": "Januar", "02": "Februar", "03": "März", "04": "April",
    "05": "Mai", "06": "Juni", "07": "Juli", "08": "August",
    "09": "September", "10": "Oktober", "11": "November", "12": "Dezember"
}

def format_month_de(ym: str) -> str:
    year, month = ym.split("-")
    return f"{MONTH_NAMES_DE.get(month, month)} {year}"

# ==========================================
# 2. HINTERGRUND-GRAFIKEN (LOTUS & 3D-BUDDHAHAND)
# ==========================================
LOTUS_SVG_RAW = """<svg xmlns="http://www.w3.org/2000/svg" width="88" height="88" viewBox="0 0 88 88">
<g fill="none" stroke="#D4AF37" stroke-width="0.7" stroke-opacity="0.14">
<circle cx="44" cy="44" r="35"/>
<circle cx="44" cy="44" r="17"/>
<path d="M44 9 C52 25 52 35 44 44 C36 35 36 25 44 9 Z"/>
<path d="M44 79 C52 63 52 53 44 44 C36 53 36 63 44 79 Z"/>
<path d="M9 44 C25 36 35 36 44 44 C35 52 25 52 9 44 Z"/>
<path d="M79 44 C63 36 53 36 44 44 C53 52 63 52 79 44 Z"/>
<path d="M19 19 C32 25 38 31 44 44 C31 38 25 32 19 19 Z"/>
<path d="M69 19 C56 25 50 31 44 44 C57 38 63 32 69 19 Z"/>
<path d="M19 69 C32 63 38 57 44 44 C31 50 25 56 19 69 Z"/>
<path d="M69 69 C56 63 50 57 44 44 C57 50 63 56 69 69 Z"/>
<circle cx="0" cy="0" r="9"/><circle cx="88" cy="0" r="9"/>
<circle cx="0" cy="88" r="9"/><circle cx="88" cy="88" r="9"/>
</g></svg>"""

BUDDHA_HAND_SVG_RAW = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 460">
<defs>
<filter id="shadow3d" x="-20%" y="-20%" width="140%" height="140%">
  <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#011413" flood-opacity="0.75"/>
  <feDropShadow dx="0" dy="-2" stdDeviation="6" flood-color="#FFE89E" flood-opacity="0.28"/>
</filter>
<linearGradient id="gold3D" x1="12%" y1="5%" x2="88%" y2="95%">
  <stop offset="0%" stop-color="#FFF7C8"/>
  <stop offset="28%" stop-color="#F5CF6B"/>
  <stop offset="65%" stop-color="#C99628"/>
  <stop offset="100%" stop-color="#6E4907"/>
</linearGradient>
<linearGradient id="goldEdge" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/>
  <stop offset="50%" stop-color="#FFE89C" stop-opacity="0.4"/>
  <stop offset="100%" stop-color="#8C6210" stop-opacity="0"/>
</linearGradient>
<radialGradient id="palm3D" cx="46%" cy="52%" r="52%">
  <stop offset="0%" stop-color="#FFF0B0"/>
  <stop offset="55%" stop-color="#D4A338"/>
  <stop offset="100%" stop-color="#754E08"/>
</radialGradient>
</defs>
<g filter="url(#shadow3d)" opacity="0.34">
  <circle cx="170" cy="205" r="132" fill="none" stroke="url(#gold3D)" stroke-width="2" stroke-dasharray="6 6" opacity="0.75"/>
  <circle cx="170" cy="205" r="116" fill="none" stroke="url(#gold3D)" stroke-width="1.3" opacity="0.55"/>
  <path d="M114 215 C110 170 112 138 120 130 C127 124 134 134 135 166 L137 215 Z" fill="url(#gold3D)" stroke="#5E3E05" stroke-width="1.3"/>
  <path d="M135 210 C133 152 136 106 145 98 C153 91 160 106 160 152 L160 210 Z" fill="url(#gold3D)" stroke="#5E3E05" stroke-width="1.3"/>
  <path d="M158 208 C158 140 163 88 172 81 C181 76 187 93 186 146 L184 208 Z" fill="url(#gold3D)" stroke="#5E3E05" stroke-width="1.3"/>
  <path d="M183 212 C186 155 191 112 200 105 C208 100 213 117 209 162 L204 216 Z" fill="url(#gold3D)" stroke="#5E3E05" stroke-width="1.3"/>
  <path d="M112 212 C108 260 123 300 145 319 L145 358 L197 358 L197 319 C221 298 238 258 242 216 C245 191 238 174 228 174 C218 174 211 194 206 222 C203 210 123 206 112 212 Z" fill="url(#palm3D)" stroke="#5E3E05" stroke-width="1.5"/>
  <path d="M121 135 L121 200 M146 104 L146 198 M172 88 L172 198 M199 111 L195 202" stroke="url(#goldEdge)" stroke-width="3" stroke-linecap="round"/>
  <path d="M229 180 C235 192 232 222 220 250" fill="none" stroke="url(#goldEdge)" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M136 254 Q170 238 204 258" fill="none" stroke="#6E4907" stroke-width="1.8" opacity="0.8"/>
  <path d="M142 274 Q172 264 198 285" fill="none" stroke="#6E4907" stroke-width="1.5" opacity="0.7"/>
  <circle cx="170" cy="260" r="18" fill="none" stroke="#FFF6C4" stroke-width="1.8" opacity="0.9"/>
  <circle cx="170" cy="260" r="5.5" fill="#FFF6C4" opacity="0.95"/>
  <path d="M170 236 L170 284 M146 260 L194 260 M153 243 L187 277 M187 243 L153 277" stroke="#FFF6C4" stroke-width="1.2" opacity="0.75"/>
  <path d="M170 338 C154 360 152 384 170 402 C188 384 186 360 170 338 Z" fill="url(#gold3D)" stroke="#543704" stroke-width="1.3"/>
  <path d="M142 346 C120 362 120 386 152 399 C148 380 148 362 142 346 Z" fill="url(#gold3D)" stroke="#543704" stroke-width="1.3"/>
  <path d="M198 346 C220 362 220 386 188 399 C192 380 192 362 198 346 Z" fill="url(#gold3D)" stroke="#543704" stroke-width="1.3"/>
  <path d="M118 362 C94 375 100 396 140 401 C126 386 122 375 118 362 Z" fill="url(#gold3D)" stroke="#543704" stroke-width="1.3"/>
  <path d="M222 362 C246 375 240 396 200 401 C214 386 218 375 222 362 Z" fill="url(#gold3D)" stroke="#543704" stroke-width="1.3"/>
</g>
</svg>"""

LOTUS_B64 = base64.b64encode(LOTUS_SVG_RAW.encode("utf-8")).decode("utf-8")
BUDDHA_B64 = base64.b64encode(BUDDHA_HAND_SVG_RAW.encode("utf-8")).decode("utf-8")

css_styles = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;1,600&family=Quicksand:wght@400;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, p, span, label, div {{
    font-family: 'Quicksand', sans-serif;
    color: #FFFFFF;
}}

header[data-testid="stHeader"] {{
    background: transparent !important;
    height: 1.4rem !important;
    min-height: 1.4rem !important;
}}
div[data-testid="stDecoration"] {{
    display: none !important;
}}

.stApp {{
    background-color: #073633;
    background-image:
        url("data:image/svg+xml;base64,{BUDDHA_B64}"),
        url("data:image/svg+xml;base64,{LOTUS_B64}"),
        radial-gradient(circle at 50% 35%, #115E59 0%, #093E3B 58%, #042220 100%);
    background-repeat: no-repeat, repeat, no-repeat;
    background-position: center 56%, top left, center center;
    background-size: 330px auto, 88px 88px, cover;
    background-attachment: fixed, fixed, fixed;
    color: #FFFFFF !important;
}}

.block-container {{
    position: relative;
    z-index: 1;
    max-width: 500px !important;
    padding-top: 2.5rem !important;
    padding-bottom: 4rem !important;
    padding-left: 0.95rem !important;
    padding-right: 0.95rem !important;
}}

/* HEADER: Good / Vibe untereinander links + Hamburger-Button rechts auf einer Höhe */
div[data-testid="stHorizontalBlock"]:has(.goodvibe-logo-stacked) {{
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    border-bottom: 1.5px solid #D4AF37;
    padding-top: 2px;
    padding-bottom: 10px;
    margin-bottom: 14px;
    gap: 10px !important;
}}
div[data-testid="stHorizontalBlock"]:has(.goodvibe-logo-stacked) > div[data-testid="stColumn"],
div[data-testid="stHorizontalBlock"]:has(.goodvibe-logo-stacked) > div[data-testid="column"] {{
    width: auto !important;
    min-width: 0 !important;
    flex: 0 1 auto !important;
}}

.goodvibe-logo-stacked {{
    font-family: 'Playfair Display', serif;
    font-size: 1.48rem;
    font-weight: 700;
    line-height: 1.06;
    letter-spacing: 0.8px;
    display: inline-block;
    background: linear-gradient(180deg, #FFF4BD 0%, #E7C35A 55%, #B8860B 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.45));
}}

.goodvibe-logo-inline {{
    font-family: 'Playfair Display', serif;
    font-size: 2.1rem;
    font-weight: 700;
    background: linear-gradient(180deg, #FFF4BD 0%, #E7C35A 55%, #B8860B 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.45));
}}

/* Hamburger-Button (☰) rechts im Header */
div[data-testid="stHorizontalBlock"]:has(.goodvibe-logo-stacked) div.stButton > button {{
    width: 48px !important;
    height: 44px !important;
    min-height: 44px !important;
    padding: 0 !important;
    border-radius: 11px !important;
    border: 1.6px solid #E5C158 !important;
    background: linear-gradient(135deg, rgba(17, 94, 89, 0.95) 0%, rgba(7, 48, 45, 0.95) 100%) !important;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.35) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}}
div[data-testid="stHorizontalBlock"]:has(.goodvibe-logo-stacked) div.stButton > button p {{
    font-size: 1.45rem !important;
    line-height: 1 !important;
    color: #FFE8A3 !important;
    margin: 0 !important;
}}

/* Aufgeklappte Layer-Übersicht unter dem Hamburger-Button */
.nav-drawer-box {{
    background: rgba(5, 34, 32, 0.94);
    border: 1.5px solid #D4AF37;
    border-radius: 14px;
    padding: 8px 12px 6px 12px;
    margin-bottom: 10px;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.45);
}}
.nav-drawer-title {{
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #F3D078 !important;
    text-align: center;
    margin-bottom: 2px;
    font-weight: 700;
}}
.sync-badge-ok {{
    font-size: 0.72rem;
    color: #A7F3D0 !important;
    text-align: center;
    font-weight: 600;
}}

/* Glaskarten */
.gold-card {{
    background: rgba(6, 40, 38, 0.74);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1.8px solid #D4AF37;
    border-radius: 16px;
    padding: 18px 16px;
    margin-bottom: 18px;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 236, 179, 0.2);
    color: #FFFFFF !important;
}}

.gold-section-title {{
    font-family: 'Playfair Display', serif;
    font-size: 1.2rem;
    color: #FFFFFF !important;
    border-bottom: 2px solid #D4AF37;
    display: inline-block;
    padding-bottom: 4px;
    margin-top: 8px;
    margin-bottom: 14px;
}}

/* Eingabefelder & Selectboxen: Dunkeltürkis + Weiße Schrift */
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-baseweb="base-input"],
div[data-baseweb="select"] > div {{
    background-color: rgba(4, 28, 26, 0.88) !important;
    border: 1.2px solid rgba(212, 175, 55, 0.65) !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
}}
input, textarea {{
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    caret-color: #F3D078 !important;
}}
input::placeholder, textarea::placeholder {{
    color: rgba(255, 255, 255, 0.52) !important;
    -webkit-text-fill-color: rgba(255, 255, 255, 0.52) !important;
}}
div[data-baseweb="select"] span {{
    color: #FFFFFF !important;
}}
ul[data-testid="stSelectboxVirtualDropdown"],
div[role="listbox"] {{
    background-color: #073633 !important;
    border: 1px solid #D4AF37 !important;
}}
li[role="option"] {{
    color: #FFFFFF !important;
    background-color: #073633 !important;
}}
li[role="option"]:hover {{
    background-color: #115E59 !important;
}}

div[data-testid="stWidgetLabel"] p,
label p,
.stTextInput label, .stTextArea label, .stNumberInput label, .stSelectbox label {{
    color: #FFFFFF !important;
    font-weight: 600 !important;
}}

div[data-testid="stNumberInput"] button {{
    background-color: rgba(13, 74, 70, 0.9) !important;
    color: #FFFFFF !important;
    border-color: rgba(212, 175, 55, 0.5) !important;
}}

div[data-testid="stExpander"],
div[data-testid="stForm"] {{
    background: rgba(6, 40, 38, 0.72) !important;
    backdrop-filter: blur(4px);
    border: 1.5px solid rgba(212, 175, 55, 0.65) !important;
    border-radius: 14px !important;
    color: #FFFFFF !important;
}}
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p,
div[data-testid="stExpander"] summary svg {{
    color: #FFFFFF !important;
    fill: #F3D078 !important;
    font-weight: 700 !important;
}}

div[data-testid="stCheckbox"] {{
    display: flex;
    justify-content: flex-end;
}}

/* Standard Buttons */
.stButton > button,
.stFormSubmitButton > button {{
    border: 1.5px solid #E5C158 !important;
    border-radius: 10px !important;
    background: linear-gradient(135deg, #115E59 0%, #083835 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.32);
}}
.stButton > button p,
.stFormSubmitButton > button p {{
    color: #FFFFFF !important;
}}
.stButton > button:hover,
.stFormSubmitButton > button:hover {{
    border-color: #FFE8A3 !important;
    box-shadow: 0 0 12px rgba(212, 175, 55, 0.55) !important;
}}

.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, rgba(212, 175, 55, 0.42) 0%, rgba(150, 108, 12, 0.32) 100%) !important;
    border: 1.8px solid #FFE8A3 !important;
    box-shadow: 0 0 12px rgba(212, 175, 55, 0.35) !important;
}}
.stButton > button[kind="primary"] p {{
    color: #FFF8DC !important;
}}

/* Dialog / Modal Styling */
div[role="dialog"] {{
    background: linear-gradient(180deg, #0B4643 0%, #062A28 100%) !important;
    border: 2px solid #D4AF37 !important;
    border-radius: 18px !important;
    color: #FFFFFF !important;
}}
div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3, div[role="dialog"] p, div[role="dialog"] span {{
    color: #FFFFFF !important;
}}

/* =====================================================
   1. AUFGEHENDE HALBIERTE GOLD-SONNE (SKALIERT & ZENTRIERT)
   ===================================================== */
@keyframes slowSunRotate {{
    0% {{ transform: rotate(0deg); }}
    100% {{ transform: rotate(360deg); }}
}}
@keyframes slowSunRotateReverse {{
    0% {{ transform: rotate(360deg); }}
    100% {{ transform: rotate(0deg); }}
}}
@keyframes sunFlashBurst {{
    0% {{ filter: brightness(1) drop-shadow(0 0 8px rgba(255,215,0,0.4)); transform: scale(0.98); }}
    35% {{ filter: brightness(2.05) drop-shadow(0 0 40px rgba(255,244,180,1)); transform: scale(1.02); }}
    100% {{ filter: brightness(1.06) drop-shadow(0 0 18px rgba(212,175,55,0.65)); transform: scale(1); }}
}}
@keyframes quoteFadeIn {{
    0% {{ opacity: 0; transform: translateY(6px); }}
    100% {{ opacity: 1; transform: translateY(0); }}
}}

.sun-horizon-wrapper {{
    position: relative;
    width: 100%;
    height: 234px;
    margin-top: 2px;
    margin-bottom: 10px;
    border-bottom: 2.5px solid #F3D078;
    box-shadow: 0 6px 16px -6px rgba(243, 208, 120, 0.7);
    overflow: hidden;
    box-sizing: border-box;
}}
.sun-flash-active {{
    animation: sunFlashBurst 1.3s ease-out forwards;
}}
.sun-rotator-outer {{
    transform-origin: 200px 232px;
    animation: slowSunRotate 46s linear infinite;
}}
.sun-rotator-inner {{
    transform-origin: 200px 232px;
    animation: slowSunRotateReverse 32s linear infinite;
}}

.sun-overlay-layer {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    align-items: center;
    padding: 0 14px 8px 14px;
    box-sizing: border-box;
    pointer-events: none;
}}
.sun-quote-box {{
    width: 68%;
    max-width: 265px;
    box-sizing: border-box;
    background: radial-gradient(ellipse at 50% 62%, rgba(6, 38, 36, 0.9) 0%, rgba(5, 30, 28, 0.76) 82%, rgba(5, 30, 28, 0.15) 100%);
    border-top: 1px solid rgba(255, 232, 163, 0.6);
    border-radius: 95px 95px 12px 12px;
    padding: 10px 14px 7px 14px;
    text-align: center;
    overflow-wrap: break-word;
    word-wrap: break-word;
    hyphens: auto;
    animation: quoteFadeIn 0.85s ease-out forwards;
}}
.sun-quote-num {{
    font-size: 0.66rem;
    text-transform: uppercase;
    letter-spacing: 1.8px;
    color: #F3D078 !important;
    font-weight: 700;
    margin-bottom: 3px;
}}
.sun-quote-body {{
    font-family: 'Playfair Display', serif;
    font-style: italic;
    color: #FFF6D1 !important;
    text-shadow: 0 1px 4px rgba(0,0,0,0.9);
    margin: 0;
}}
.sun-tap-hint {{
    background: rgba(6, 38, 36, 0.84);
    border: 1.2px solid #F3D078;
    border-radius: 20px;
    padding: 6px 15px;
    margin-bottom: 10px;
    font-size: 0.78rem;
    font-weight: 700;
    color: #FFE8A3 !important;
    letter-spacing: 0.4px;
    text-align: center;
    max-width: 82%;
    box-sizing: border-box;
    box-shadow: 0 0 14px rgba(212,175,55,0.45);
}}

div[data-testid="stColumn"]:has(.sun-clickable) div.stButton,
div[data-testid="column"]:has(.sun-clickable) div.stButton {{
    margin-top: -250px !important;
    height: 234px !important;
    margin-bottom: 12px !important;
    position: relative;
    z-index: 6;
}}
div[data-testid="stColumn"]:has(.sun-clickable) div.stButton > button,
div[data-testid="column"]:has(.sun-clickable) div.stButton > button {{
    width: 100% !important;
    height: 234px !important;
    opacity: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    cursor: pointer !important;
}}

/* =====================================================
   2. ORDENTLICHE TAGEBUCH-DOKUMENTATION (ABSTÄNDE & STRUKTUR)
   ===================================================== */
.journal-day-card {{
    background: rgba(5, 34, 32, 0.82);
    border: 1.5px solid rgba(212, 175, 55, 0.75);
    border-radius: 14px;
    margin-bottom: 14px;
    overflow: hidden;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.28);
}}
.journal-day-header {{
    list-style: none;
    cursor: pointer;
    padding: 12px 16px;
    background: linear-gradient(90deg, rgba(212, 175, 55, 0.2) 0%, rgba(10, 56, 53, 0.4) 100%);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'Playfair Display', serif;
    font-size: 1.02rem;
    font-weight: 700;
    color: #FFE8A3 !important;
}}
.journal-day-header::-webkit-details-marker {{
    display: none;
}}
.journal-day-hint {{
    font-family: 'Quicksand', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    color: #CFE4E2 !important;
}}
.journal-day-body {{
    padding: 16px 16px 18px 16px;
    border-top: 1px solid rgba(212, 175, 55, 0.35);
}}
.journal-qa-block {{
    margin-bottom: 18px;
    padding-bottom: 16px;
    border-bottom: 1px solid rgba(212, 175, 55, 0.22);
}}
.journal-qa-block:last-child {{
    margin-bottom: 0;
    padding-bottom: 0;
    border-bottom: none;
}}
.journal-q-label {{
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    color: #F3D078 !important;
    margin-bottom: 9px;
}}
.journal-a-item {{
    background: rgba(4, 25, 23, 0.65);
    border-left: 3px solid #D4AF37;
    border-radius: 7px;
    padding: 8px 12px;
    margin-bottom: 8px;
    font-size: 0.93rem;
    line-height: 1.48;
    color: #FFFFFF !important;
}}
.journal-a-item:last-child {{
    margin-bottom: 0;
}}
.journal-bullet {{
    color: #FFE8A3 !important;
    font-weight: 700;
    margin-right: 6px;
}}
.journal-a-box {{
    background: rgba(4, 25, 23, 0.65);
    border-left: 3px solid #D4AF37;
    border-radius: 7px;
    padding: 9px 12px;
    font-size: 0.93rem;
    line-height: 1.5;
    color: #FFFFFF !important;
}}

/* =====================================================
   3. ANSCHAFFUNGEN: DIREKT ANWÄHLBAR & ABWÄHLBAR PER KLICK
   ===================================================== */
.wish-selected, .wish-active, .wish-disabled {{
    height: 92px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
    border-radius: 14px;
    padding: 12px 15px;
}}
.wish-selected {{
    background: linear-gradient(135deg, rgba(78, 60, 14, 0.9) 0%, rgba(18, 68, 64, 0.92) 100%);
    border: 2.5px solid #FFD97D;
    box-shadow: 0 0 18px rgba(212, 175, 55, 0.5);
    color: #FFFFFF !important;
}}
.wish-active {{
    background: rgba(6, 40, 38, 0.82);
    border: 1.5px solid #D4AF37;
    color: #FFFFFF !important;
}}
.wish-disabled {{
    background: rgba(6, 32, 30, 0.5);
    border: 1.5px dashed rgba(255, 255, 255, 0.25);
    margin-bottom: 10px;
    opacity: 0.55;
    color: #CFE0DF !important;
}}
.wish-title-ellipsis {{
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 70%;
}}

div[data-testid="stColumn"]:has(.wish-card-clickable),
div[data-testid="column"]:has(.wish-card-clickable) {{
    margin-bottom: 10px !important;
}}
div[data-testid="stColumn"]:has(.wish-card-clickable) div.stButton,
div[data-testid="column"]:has(.wish-card-clickable) div.stButton {{
    margin-top: -108px !important;
    height: 92px !important;
    position: relative;
    z-index: 5;
}}
div[data-testid="stColumn"]:has(.wish-card-clickable) div.stButton > button,
div[data-testid="column"]:has(.wish-card-clickable) div.stButton > button {{
    width: 100% !important;
    height: 92px !important;
    opacity: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    cursor: pointer !important;
}}

/* =====================================================
   4. TRAUMTAGEBUCH: IMMER 3 KARTEN PRO REIHE + KLICKBAR
   ===================================================== */
div[data-testid="stHorizontalBlock"]:has(.dream-grid-marker) {{
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 8px !important;
    align-items: stretch !important;
    margin-bottom: 10px !important;
}}
div[data-testid="stHorizontalBlock"]:has(.dream-grid-marker) > div[data-testid="stColumn"],
div[data-testid="stHorizontalBlock"]:has(.dream-grid-marker) > div[data-testid="column"] {{
    width: 33.333% !important;
    min-width: 0 !important;
    flex: 1 1 33.333% !important;
}}

.dream-card-slot {{
    position: relative;
    width: 100%;
    border-radius: 13px;
    overflow: hidden;
    transition: transform 0.18s ease, box-shadow 0.18s ease;
    box-shadow: 0 6px 14px rgba(0,0,0,0.45);
}}
.dream-card-slot:hover {{
    transform: translateY(-3px);
    box-shadow: 0 10px 20px rgba(212,175,55,0.35);
}}

div[data-testid="stColumn"]:has(.dream-card-slot) div.stButton,
div[data-testid="column"]:has(.dream-card-slot) div.stButton {{
    margin-top: -170px !important;
    height: 154px !important;
    position: relative;
    z-index: 5;
}}
div[data-testid="stColumn"]:has(.dream-card-slot) div.stButton > button,
div[data-testid="column"]:has(.dream-card-slot) div.stButton > button {{
    width: 100% !important;
    height: 154px !important;
    opacity: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    cursor: pointer !important;
}}

/* Hinweisboxen */
div[data-testid="stAlert"] {{
    background-color: rgba(7, 46, 43, 0.88) !important;
    border: 1px solid #D4AF37 !important;
    color: #FFFFFF !important;
}}
div[data-testid="stAlert"] p {{ color: #FFFFFF !important; }}
div[data-testid="stCaptionContainer"] p {{ color: #D7ECEB !important; }}

@keyframes sparkleBurst {{
    0% {{ transform: translate(-50%, -50%) scale(0.3); opacity: 1; }}
    50% {{ transform: translate(-50%, -50%) scale(1.2); opacity: 1; }}
    100% {{ transform: translate(-50%, -50%) scale(1.8); opacity: 0; }}
}}
.sparkle-banner {{
    position: fixed;
    top: 40%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 9999;
    pointer-events: none;
    text-align: center;
    animation: sparkleBurst 1.3s ease-out forwards;
}}
.sparkle-stars {{
    font-size: 3.2rem;
    text-shadow: 0 0 18px #FFD700, 0 0 32px #D4AF37;
}}
</style>
"""
st.markdown(css_styles, unsafe_allow_html=True)

# ==========================================
# 3. PASSWORTSCHUTZ & SCHLÜSSEL-PRÜFUNG
# ==========================================
def check_password() -> bool:
    if st.session_state.get("authenticated"):
        return True

    login_card = (
        '<div class="gold-card" style="text-align:center; margin-top: 1.5rem;">'
        '<div class="goodvibe-logo-inline" style="margin-bottom: 8px;">GoodVibe</div>'
        '<div style="color:#FFFFFF; font-size:0.95rem;">Dein persönlicher Begleiter.<br>Bitte gib dein Passwort ein:</div>'
        '</div>'
    )
    st.markdown(login_card, unsafe_allow_html=True)

    secret_pwd = str(st.secrets.get("APP_PASSWORD", "")).strip()
    if not secret_pwd:
        st.error("Bitte hinterlege `APP_PASSWORD` in den Streamlit Secrets, um den Login zu aktivieren.")
        return False

    with st.form("login_form"):
        pwd_input = st.text_input("Passwort", type="password", placeholder="Passwort eingeben...")
        submit_login = st.form_submit_button("Entsperren", use_container_width=True)
        if submit_login:
            if hmac.compare_digest(pwd_input.strip(), secret_pwd):
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("Das Passwort ist leider nicht korrekt.")
    return False

if not check_password():
    st.stop()

def get_cipher() -> Fernet:
    raw_key = str(st.secrets.get("ENCRYPTION_KEY", "")).strip()
    if not raw_key:
        sample_key = Fernet.generate_key().decode("utf-8")
        st.warning("Fast fertig! Bitte füge noch folgenden `ENCRYPTION_KEY` in deine Streamlit Secrets ein:")
        st.code(f'ENCRYPTION_KEY = "{sample_key}"', language="toml")
        st.stop()
    try:
        return Fernet(raw_key.encode("utf-8"))
    except Exception:
        sample_key = Fernet.generate_key().decode("utf-8")
        st.error("Der hinterlegte `ENCRYPTION_KEY` hat kein gültiges Format. Nutze bitte diesen frisch generierten Schlüssel in deinen Streamlit Secrets:")
        st.code(f'ENCRYPTION_KEY = "{sample_key}"', language="toml")
        st.stop()

CIPHER = get_cipher()

# ==========================================
# 4. ALLE 200 SPRÜCHE FÜR SOPHIE + ZUFALLS-LOGIK PRO TAG
# ==========================================
QUOTES = [
    "Mut heißt nicht, keine Angst zu haben - sondern es trotzdem zu versuchen und sich danach selbst zuzunicken.",
    "Jeder große Weg beginnt mit einem ersten Schritt, der meistens gar nicht so spektakulär aussieht.",
    "Wenn sich eine neue Tür öffnet, musst du noch nicht den ganzen Raum kennen – ein neugieriger Blick reicht völlig.",
    "Du darfst klein anfangen, Sophie. Auch die größten Bäume haben mal als unscheinbare Samen gestartet.",
    "Wer neue Ufer entdecken will, muss irgendwann die Leinen lösen - und darauf vertrauen, dass der Wind mitspielt.",
    "Manchmal ist „Ich probiere es einfach mal“ der klügste Plan von allen.",
    "Wachstum passiert selten dort, wo alles schon perfekt bekannt ist, sondern dort, wo dein Herz ein bisschen schneller schlägt.",
    "Ein Umweg ist kein Fehler, sondern oft die Strecke mit der besseren Aussicht.",
    "Trau dich, Fragen zu stellen, Neues zu lernen und ab und zu einfach ins kalte Wasser zu springen - du kannst schwimmen.",
    "Das Leben wird genau dann spannend, wenn du deinem Bauchgefühl mehr glaubst als deinen Zweifeln.",
    "Du musst nicht sofort wissen, wie alles ausgeht. Es reicht, wenn du den nächsten guten Schritt kennst.",
    "Jedes Abenteuer beginnt mit dem leisen Gedanken: „Was, wenn es richtig gut wird?“",
    "Fehler sind keine Sackgassen, sondern Wegweiser mit eingebautem Lerneffekt.",
    "Wenn dein Herz „Ja“ flüstert, darf der Kopf ruhig mal kurz Pause machen.",
    "Es ist nie zu spät für einen frischen Anfang oder eine ganz neue Idee.",
    "Mut wächst beim Gehen - nicht beim Warten auf den perfekten Moment.",
    "Manche Chancen tragen Turnschuhe und keine Kronen - schau einfach aufmerksam hin.",
    "Du hast schon so viele erste Male gemeistert - das nächste schaffst du auch.",
    "Ein bisschen Lampenfieber zeigt nur, dass dir etwas wirklich wichtig ist.",
    "Bleib neugierig auf das, was noch kommt - die besten Kapitel werden oft überraschend geschrieben.",
    "Wer nicht wagt, verpasst vielleicht genau die Geschichte, über die er später am liebsten lacht.",
    "Dein Tempo ist genau richtig. Hauptsache, du gehst in deine Richtung.",
    "Neue Wege entstehen dadurch, dass man sie geht - Schritt für Schritt, ganz in deinem Stil.",
    "Wenn du dich traust, du selbst zu sein, bist du schon mutiger als die meisten.",
    "Möge jeder neue Weg dir Rückenwind schenken und Menschen, die sich mit dir freuen.",
    "Glück ist selten ein großes Feuerwerk - meistens ist es ein warmes Licht mitten im ganz normalen Tag.",
    "Ein guter Kaffee, ein freundliches Wort und ein Moment Ruhe können Wunder wirken.",
    "Sammle kleine Glücksmomente wie bunte Steine – am Ende hast du einen ganzen Schatz.",
    "Manchmal liegt das schönste Glück direkt vor der Nase: in einem ehrlichen Lachen oder einem Sonnenstrahl.",
    "Glücklich sein heißt nicht, dass alles perfekt ist, sondern dass du das Schöne trotzdem siehst.",
    "Jeder Tag hat mindestens einen kleinen Grund zum Lächeln - manchmal muss man ihn nur kurz suchen.",
    "Freude verdoppelt sich, wenn man sie teilt - und wärmt doppelt, wenn man sie sich selbst gönnt.",
    "Ein Moment der Dankbarkeit verwandelt das, was wir haben, in genau genug.",
    "Gönn dir heute etwas, das dein Herz leise „Danke“ sagen lässt.",
    "Die besten Dinge im Leben sind oft keine Dinge, sondern Augenblicke, die man nicht vergisst.",
    "Wer das Kleine zu schätzen weiß, hat jeden Tag Grund zu feiern.",
    "Manchmal ist Glück einfach das Gefühl, genau zur richtigen Zeit am richtigen Ort zu sein.",
    "Lass dir von der Hektik nicht die kleinen Zaubermomente stehlen.",
    "Ein Lächeln kostet nichts, aber es kann einen ganzen Nachmittag heller machen.",
    "Glück klopft oft leise an - gut, wenn man ab und zu die Kopfhörer abnimmt und hinhört.",
    "Schöne Erinnerungen sind Glück, das man für später aufgehoben hat.",
    "Auch ein grauer Tag kann ein guter Tag sein, wenn man die richtige Stimmung mitbringt.",
    "Mach dir den Alltag so gemütlich, dass du gar nicht erst aufs Wochenende warten musst.",
    "Ein tiefes Durchatmen ist der schnellste Kurzurlaub der Welt.",
    "Wenn etwas heute einfach glatt läuft, darf man das ruhig mal kurz feiern.",
    "Das Leben meint es oft viel besser mit uns, als wir im ersten Moment merken.",
    "Glück ist, wenn du abends müde bist und trotzdem lächeln musst.",
    "Halte Ausschau nach den kleinen Wundern - sie verstecken sich gern im Gewöhnlichen.",
    "Gute Musik, gutes Essen und gute Gespräche sind die drei besten Glücksverstärker.",
    "Möge dein Alltag voller kleiner Lichtblicke sein, Sophie - heute und an jedem anderen Tag.",
    "Wenn Plan A nicht klappt, entspann dich: Das Alphabet hat noch 25 weitere Buchstaben.",
    "Hinfallen, aufstehen, Krone richten - und kurz prüfen, ob jemand gelacht hat, damit man mitlachen kann.",
    "Manchmal braucht man keinen großen Lebensrat, sondern einfach einen Snack und zehn Minuten Ruhe.",
    "Das Leben ist zu kurz für schlechte Laune und lauwarme Getränke.",
    "Perfektion ist überbewertet - Charme und ein guter Witz bringen dich viel weiter.",
    "Wenn dir das Leben Zitronen gibt, frag erst mal nach, ob es auch noch etwas Schokolade dazugibt.",
    "Auch Chaos hat eine Ordnung - sie ist nur etwas kreativer als der Durchschnitt.",
    "Wer über sich selbst lachen kann, hat immer erstklassige Unterhaltung dabei.",
    "Heute ist ein großartiger Tag, um so zu tun, als hätte man alles absolut im Griff.",
    "Manche Probleme lösen sich von selbst, wenn man ihnen einfach mal eine Nacht Schlaf gönnt.",
    "Bleib locker: Selbst die wichtigsten Menschen der Welt suchen manchmal ihre Schlüssel.",
    "Wenn alles schiefgeht, mach ein Foto – in zwei Jahren wird es eine legendäre Geschichte.",
    "Humor ist der Regenschirm, der dich trocken hält, wenn der Alltag mal wieder nieselt.",
    "Du musst nicht jeden Tag die Welt retten - manchmal reicht es völlig, pünktlich aus dem Haus zu kommen.",
    "Sorgen sind wie Schaukelstühle: Sie beschäftigen dich, bringen dich aber keinen Millimeter vorwärts.",
    "Nimm das Leben nicht zu ernst – es gibt ohnehin keine Note am Ende.",
    "Ein Tag ohne Lachen ist wie ein Kuchen ohne Streusel: essbar, aber es fehlt das Beste.",
    "Wenn du glaubst, du bist zu klein, um etwas zu bewegen, warst du noch nie mit einer Mücke im Zimmer.",
    "Manchmal ist „Ich mach das morgen“ keine Faulheit, sondern strategisches Energiemanagement.",
    "Lächeln verwirrt die schlechte Laune so sehr, dass sie meistens freiwillig geht.",
    "Glück kann man nicht kaufen, aber man kann sich ein Eis kaufen - und das ist schon verdammt nah dran.",
    "Bleib entspannt: Die meisten Dinge, über die wir uns heute ärgern, sind nächste Woche schon egal.",
    "Wenn die Motivation mal Urlaub macht, reicht auch einfach eine gute Portion Sturheit.",
    "Sei wie ein Kaktus auf der Fensterbank: pflegeleicht, sonnenliebend und im richtigen Moment blühend.",
    "Ein bisschen Verrücktheit hält die Seele frisch - bewahr dir dein Augenzwinkern, Sophie!",
    "Du bist stärker, klüger und fähiger, als deine leisen Zweifel dir manchmal einreden wollen.",
    "Vergleiche dich nicht mit anderen - niemand sonst hat genau deine Mischung aus Herz, Kopf und Humor.",
    "Du musst niemandem gefallen, um wertvoll zu sein. Du bist es einfach schon.",
    "Vertraue dir selbst - du hast bis heute 100 Prozent deiner schwierigen Tage überstanden.",
    "Deine Stimme zählt, deine Meinung hat Gewicht und dein Weg gehört dir.",
    "Selbstvertrauen heißt nicht, alles zu können, sondern zu wissen, dass man alles lernen kann.",
    "Sei deine eigene beste Freundin: Sprich mit dir so freundlich, wie du mit Menschen sprichst, die du liebst.",
    "Du darfst stolz auf dich sein - auch für die kleinen Schritte, die niemand sonst bemerkt hat.",
    "Echte Stärke ist oft leise: Sie zeigt sich darin, freundlich zu bleiben und trotzdem Grenzen zu setzen.",
    "Lass dich nicht kleiner machen, nur damit andere sich größer fühlen.",
    "Du hast alles, was du brauchst, bereits in dir - manchmal musst du dich nur kurz daran erinnern.",
    "Ein klares „Nein“ zu etwas, das dir nicht guttut, ist immer ein großes „Ja“ zu dir selbst.",
    "Wer sich selbst treu bleibt, hat immer einen festen Boden unter den Füßen.",
    "Deine Ecken und Kanten machen dich nicht unvollkommen, sondern unverwechselbar.",
    "Glaube an dich - selbst dann, wenn der Plan noch ein bisschen wackelig wirkt.",
    "Du darfst deine Meinung ändern, neu denken und über dich hinauswachsen.",
    "Niemand kennt dein Herz besser als du - hör ihm öfter zu.",
    "Auch wenn du mal unsicher bist, heißt das nicht, dass du schwach bist – es heißt nur, dass du menschlich bist.",
    "Strahle ruhig hell: Dein Licht nimmt niemandem etwas weg, es macht die Welt nur wärmer.",
    "Du bist nicht hier, um Erwartungen anderer abzuhaken, sondern um dein eigenes Leben zu gestalten.",
    "Jeder Erfolg, den du dir erarbeitest, beginnt mit dem Moment, in dem du dir etwas zutraust.",
    "Steh gerade, atme tief ein und erinnere dich daran, wie viel du schon geschafft hast.",
    "Dein Bauchgefühl ist ein ziemlich guter Kompass - vertraue ihm ruhig öfter.",
    "Du bist genug. Genau heute, genau jetzt, genau so, wie du bist.",
    "Sophie, vergiss nie: In dir steckt mehr Mut, als jede Herausforderung je verlangen könnte.",
    "Auch der längste Regen hört irgendwann auf - und meistens riecht die Luft danach besonders frisch.",
    "Wenn es heute schwer ist, mach kleinere Schritte. Auch Millimeter bringen dich voran.",
    "Hinter jeder Wolke ist der Himmel immer noch blau - er macht nur kurz Pause.",
    "Du darfst müde sein, du darfst eine Pause machen - nur gib dich selbst nicht auf.",
    "Manchmal sieht man erst im Rückblick, warum ein schwieriger Tag genau die richtige Wendung brachte.",
    "Gegenwind macht den Drachen erst richtig hoch steigen.",
    "Ein schlechter Tag bedeutet kein schlechtes Leben - morgen beginnt ein neues Kapitel.",
    "Selbst wenn es langsam geht, bleibst du in Bewegung. Und das ist alles, was zählt.",
    "Aus Steinen, die einem in den Weg gelegt werden, lässt sich manchmal eine richtig stabile Treppe bauen.",
    "Zuversicht heißt nicht, die Probleme zu übersehen, sondern fest an eine gute Lösung zu glauben.",
    "Du musst nicht alles an einem Tag lösen. Ein Schritt heute, ein Schritt morgen.",
    "Nach jedem Berg kommt ein Ausblick, für den sich das Klettern gelohnt hat.",
    "Wenn du das Gefühl hast, festzustecken, wechsle kurz die Perspektive - oft zeigt sich dann ein neuer Weg.",
    "Auch dunkle Phasen vergehen, und sie lassen dich meistens mit mehr Klarheit zurück.",
    "Bleib geduldig mit dir: Gute Dinge brauchen manchmal etwas länger, bis sie Wurzeln schlagen.",
    "Hoffnung ist wie ein kleiner Funken - er reicht völlig aus, um wieder Licht zu machen.",
    "Du bist nicht allein, auch wenn es sich mal so anfühlt. Es gibt immer Menschen, die an dich glauben.",
    "Wenn der Wind rauer wird, zieh die Jacke enger und geh einfach weiter - du schaffst das.",
    "Manchmal ist Durchhalten die leiseste und zugleich beeindruckendste Form von Mut.",
    "Alles, was dich heute fordert, macht dich morgen ein Stück gelassener.",
    "Verliere nie den Glauben daran, dass hinter der nächsten Ecke etwas Schönes wartet.",
    "Ein tiefer Atemzug, ein Glas Wasser, ein neuer Versuch - mehr braucht es oft nicht.",
    "Die Sonne geht jeden Morgen wieder auf, ganz egal, wie stürmisch die Nacht war.",
    "Vertraue darauf, dass sich manche Knoten genau dann lösen, wenn du aufhörst, zu fest daran zu ziehen.",
    "Kopf hoch, Sophie – auch diese Welle trägt dich am Ende sicher ans Ufer.",
    "Gelassenheit ist die Kunst, den Kopf kühl und das Herz warm zu halten.",
    "Nicht alles, was laut ist, ist auch wichtig. Hör lieber auf das, was dir Ruhe gibt.",
    "Lass los, was du nicht ändern kannst - dann hast du beide Hände frei für das, was du gestalten kannst.",
    "Leichtigkeit entsteht, wenn man aufhört, sich für alles verantwortlich zu fühlen.",
    "Manchmal ist Nichtstun die produktivste Entscheidung des ganzen Tages.",
    "Gute Laune ist ansteckend - und du hast das Talent, sie mühelos zu verteilen.",
    "Atme ein, atme aus, und lass die Schultern ein kleines Stück sinken.",
    "Du musst nicht auf jede Nachricht sofort antworten und nicht jedes Problem sofort lösen.",
    "Ruhe im Kopf ist der beste Luxus, den man sich schenken kann.",
    "Mach es dir leicht, wo immer es geht - das Leben ist kompliziert genug, da müssen wir nicht nachhelfen.",
    "Ein Spaziergang an der frischen Luft sortiert Gedanken oft besser als stundenlanges Grübeln.",
    "Wer gelassen bleibt, spart Energie für die wirklich schönen Dinge.",
    "Erlaube dir, einfach mal den Moment zu genießen, ohne schon an morgen zu denken.",
    "Pausen sind kein Zeitverlust, sondern die Zeit, in der deine Batterien wieder voll werden.",
    "Lass die Dinge manchmal einfach laufen - oft fügen sie sich erstaunlich gut zusammen.",
    "Freundlichkeit zu dir selbst ist der kürzeste Weg zu einem entspannten Tag.",
    "Wenn dich etwas in fünf Jahren nicht mehr interessiert, verdient es heute keine fünf Stunden Ärger.",
    "Tanze öfter mal durch die Küche - es hebt die Stimmung in weniger als einer Minute.",
    "Ein ruhiges Herz sieht klarer als ein hektischer Kopf.",
    "Du darfst auch mal alle Fünfe gerade sein lassen und einfach zufrieden sein.",
    "Wähle heute die leichtere Sichtweise - sie trägt sich viel angenehmer.",
    "Sammle Momente, in denen du die Zeit vergisst, weil es dir einfach gut geht.",
    "Manchmal ist ein einfaches „Wird schon gut gehen“ genau die richtige Lebensphilosophie.",
    "Bewahre dir deinen inneren Frieden - er ist wertvoller als jedes Rechtbehalten.",
    "Möge dich heute eine angenehme Leichtigkeit begleiten, Sophie - vom ersten bis zum letzten Gedanken.",
    "Träume groß - kleiner machen kann man sie immer noch, aber meistens ist es gar nicht nötig.",
    "Jeder große Plan war irgendwann einmal nur eine verrückte Idee auf einem Zettel.",
    "Wünsche sind Wegweiser deines Herzens - nimm sie ernst.",
    "Die Zukunft gehört denen, die an die Schönheit ihrer eigenen Ideen glauben.",
    "Du darfst dir ein Leben wünschen, das sich richtig gut anfühlt - nicht nur eines, das gut aussieht.",
    "Auch ein Traum, der heute noch weit weg scheint, rückt mit jedem kleinen Schritt näher.",
    "Lass dir von niemandem ausreden, wofür dein Herz brennt.",
    "Ein Ziel mit Freude im Gepäck erreicht sich doppelt so leicht.",
    "Schreib deine Wünsche auf - manchmal braucht das Glück einfach eine kleine Erinnerung.",
    "Es ist völlig okay, wenn sich deine Träume mit dir verändern. Du wächst schließlich weiter.",
    "Manche Wünsche erfüllen sich genau dann, wenn man am wenigsten damit rechnet.",
    "Mach aus „Irgendwann mal“ hin und wieder ein fröhliches „Warum eigentlich nicht jetzt?“.",
    "Deine Fantasie ist ein großartiger Architekt - lass sie ruhig mal skizzieren.",
    "Große Dinge entstehen aus vielen kleinen Entscheidungen, die du mit Herz triffst.",
    "Halte an dem fest, was dich begeistert - Begeisterung ist der beste Motor der Welt.",
    "Du musst nicht alle Antworten haben, um schon heute für deine Zukunft loszugehen.",
    "Bleib offen für Überraschungen: Manchmal hat das Leben noch bessere Ideen als unser eigener Plan.",
    "Jeder Tag ist eine kleine Gelegenheit, einem Wunsch ein Stück näherzukommen.",
    "Wenn du dir etwas vorstellen kannst, ist der erste Schritt zur Wirklichkeit schon getan.",
    "Erlaube dir, neugierig auf dein eigenes Potenzial zu sein - da steckt noch so viel drin.",
    "Ein Traum ohne Eile ist wie ein guter Wein: Er wird mit der Zeit nur noch besser.",
    "Umgebe dich mit Menschen, die deine Träume größer machen und nicht kleiner.",
    "Vertraue dem Timing deines Lebens - alles hat seine eigene, gute Zeit.",
    "Mögen deine mutigsten Ideen auf offene Türen und freundliche Zufälle treffen.",
    "Sophie, träum ruhig bunt und ohne Grenzen - die Welt braucht genau solche Ideen.",
    "Möge dich das Glück immer dort finden, wo du gerade bist.",
    "Heute ist ein guter Tag für gute Nachrichten und kleine Wunder.",
    "Bleib genau so herzlich, wie du bist - das macht die Welt ein ganzes Stück heller.",
    "Möge dein Weg immer weich unter deinen Füßen sein und die Sonne in deinem Gesicht.",
    "Du bist ein Glücksfall für alle, die dich kennen.",
    "Mögest du immer genug Mut für Neues und genug Ruhe für Schönes haben.",
    "Ein bisschen Glück in der Tasche und ein Lächeln im Gesicht - mehr braucht es oft nicht.",
    "Was auch immer heute ansteht: Du machst das großartig.",
    "Mögen dir immer die richtigen Worte, die richtigen Menschen und die richtigen Momente begegnen.",
    "Hab immer ein Lied im Kopf, einen guten Gedanken im Herzen und Zuversicht im Gepäck.",
    "Gute Dinge sind bereits auf dem Weg zu dir - halte die Augen offen.",
    "Möge jeder Tag dir mindestens einen Grund geben, zufrieden „Wie schön!“ zu sagen.",
    "Dein Lachen ist einer der schönsten Glücksbringer überhaupt.",
    "Bleib neugierig, bleib mutig, bleib freundlich - damit kommst du überall gut an.",
    "Möge der Rückenwind dich tragen und jede Ampel im richtigen Moment auf Grün springen.",
    "Es warten noch so viele wunderbare Tage auf dich, die du heute noch gar nicht kennst.",
    "Vergiss nie, wie viel Gutes du in die Welt bringst, einfach indem du da bist.",
    "Mögen deine Sorgen kurz und deine Freuden lang sein.",
    "Ein kleines Stück Glück für heute, ein großes Stück Mut für morgen.",
    "Vertraue dem Leben - es hat noch viele schöne Kapitel für dich vorbereitet.",
    "Mögest du immer einen Grund zum Feiern finden, auch an ganz gewöhnlichen Tagen.",
    "Du bist genau richtig auf deinem Weg - Schritt für Schritt, Tag für Tag.",
    "Möge dich das Glück nicht nur besuchen, sondern gleich bei dir einziehen.",
    "Alles Gute, alles Liebe und immer eine Handbreit Zuversicht unter den Füßen.",
    "Für dich, liebe Sophie: Mögen dir Glück, Mut und Humor niemals ausgehen - heute, morgen und immer."
]

def get_daily_random_quote(d: date = None) -> tuple[int, str]:
    """Liefert für jeden Kalendertag einen zufällig gemischten Spruch (ohne Dopplungen
    innerhalb von 200 Tagen) – komplett unabhängig davon, ob Streamlit zwischendurch schläft."""
    if d is None:
        d = get_today()
    epoch = date(2026, 1, 1)
    day_offset = (d - epoch).days
    cycle_number = day_offset // len(QUOTES)
    day_in_cycle = day_offset % len(QUOTES)

    indices = list(range(len(QUOTES)))
    rng = random.Random(f"GoodVibe-Sophie-RandomCycle-{cycle_number}")
    rng.shuffle(indices)

    chosen_idx = indices[day_in_cycle]
    return chosen_idx + 1, QUOTES[chosen_idx]

# ==========================================
# 5. DAUERHAFTE GITHUB-CLOUD-SPEICHERUNG (ÜBERSTEHT STREAMLIT-SCHLAFMODUS)
# ==========================================
DATA_FILE = "goodvibe_data.enc"

DEFAULT_DATA = {
    "todos": [],
    "journal": {},
    "quote_state": {
        "last_revealed_date": ""
    },
    "dog": {
        "is_sick": False,
        "recovery_streak": 0,
        "today_trick": "backflip"
    },
    "wishlist": [],
    "dreams": []
}

def ensure_schema(data: dict) -> dict:
    for k, v in DEFAULT_DATA.items():
        if k not in data:
            data[k] = json.loads(json.dumps(v))
    if "quote_state" not in data or not isinstance(data["quote_state"], dict):
        data["quote_state"] = {"last_revealed_date": ""}
    return data

def encrypt_payload(data: dict) -> str:
    raw_bytes = json.dumps(data, ensure_ascii=False).encode("utf-8")
    return CIPHER.encrypt(raw_bytes).decode("utf-8")

def decrypt_payload(token_str: str) -> dict:
    decrypted_bytes = CIPHER.decrypt(token_str.strip().encode("utf-8"))
    return json.loads(decrypted_bytes.decode("utf-8"))

def get_gh_headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token.strip()}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Cache-Control": "no-cache"
    }

def resolve_github_config() -> tuple[str, str, str]:
    """Liest und bereinigt GITHUB_TOKEN & GITHUB_REPO aus den Streamlit Secrets.
    Ergänzt sogar automatisch den GitHub-Benutzernamen, falls nur der Repo-Name eingetragen wurde."""
    token = str(st.secrets.get("GITHUB_TOKEN", "")).strip()
    raw_repo = str(st.secrets.get("GITHUB_REPO", "")).strip()

    if not token:
        return "", "", "In deinen Streamlit Secrets fehlt `GITHUB_TOKEN`."
    if not raw_repo or "DEIN_GITHUB_NAME" in raw_repo or "DEIN_REPO_NAME" in raw_repo:
        return token, "", (
            "In deinen Streamlit Secrets steht bei `GITHUB_REPO` noch der Platzhalter. "
            "Bitte trage dort deinen echten GitHub-Namen und Repository-Namen ein (z. B. `GITHUB_REPO = \"DeinName/GoodVibe\"`)."
        )

    cleaned = raw_repo
    for prefix in ("https://github.com/", "http://github.com/", "github.com/"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix):]
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    cleaned = cleaned.strip().strip("/")
    parts = [p.strip() for p in cleaned.split("/") if p.strip()]

    if len(parts) >= 2:
        return token, f"{parts[0]}/{parts[1]}", ""

    # Falls nur der Projektname ohne Benutzername eingetragen wurde -> Benutzername über Token ermitteln
    if len(parts) == 1:
        if "cached_gh_owner" not in st.session_state:
            try:
                r_user = requests.get("https://api.github.com/user", headers=get_gh_headers(token), timeout=8)
                if r_user.status_code == 200:
                    st.session_state["cached_gh_owner"] = r_user.json().get("login", "")
            except Exception:
                pass
        owner = st.session_state.get("cached_gh_owner", "")
        if owner:
            return token, f"{owner}/{parts[0]}", ""

    return token, cleaned, (
        f"`GITHUB_REPO = \"{raw_repo}\"` hat noch nicht das Format `Benutzername/RepositoryName`."
    )

def push_encrypted_to_github(token: str, repo: str, encrypted_str: str) -> tuple[bool, str]:
    url = f"https://api.github.com/repos/{repo}/contents/{DATA_FILE}"
    headers = get_gh_headers(token)
    encoded = base64.b64encode(encrypted_str.encode("utf-8")).decode("utf-8")

    for attempt in range(2):
        sha = None
        try:
            r_meta = requests.get(url, headers=headers, params={"t": int(time.time() * 1000)}, timeout=10)
            if r_meta.status_code == 200:
                sha = r_meta.json().get("sha")
            elif r_meta.status_code == 401:
                return False, "Dein `GITHUB_TOKEN` ist ungültig oder abgelaufen (HTTP 401)."
        except Exception as e:
            return False, f"Netzwerkfehler beim Verbinden mit GitHub: {e}"

        payload = {
            "message": f"Sync encrypted GoodVibe data ({get_today_str()})",
            "content": encoded
        }
        if sha:
            payload["sha"] = sha

        try:
            r_put = requests.put(url, headers=headers, json=payload, timeout=12)
            if r_put.status_code in (200, 201):
                new_sha = r_put.json().get("content", {}).get("sha")
                if new_sha:
                    st.session_state["gh_sha"] = new_sha
                return True, ""
            if r_put.status_code == 409 and attempt == 0:
                continue
            if r_put.status_code in (403, 404):
                return False, (
                    f"GitHub hat das Speichern in `{repo}` abgelehnt (HTTP {r_put.status_code}). "
                    "Bitte prüfe zwei Punkte: 1) Stimmt `GITHUB_REPO` in den Streamlit Secrets exakt? "
                    "2) Ist genau dieses Repository in deinem GitHub-Token freigegeben und steht dort **Contents** auf **Read and write**?"
                )
            return False, f"GitHub-Speicherfehler (HTTP {r_put.status_code}): {r_put.text[:160]}"
        except Exception as e:
            return False, f"Verbindungsfehler beim Speichern auf GitHub: {e}"

    return False, "Konflikt beim Speichern auf GitHub (HTTP 409). Bitte versuche es erneut."

def load_data() -> dict:
    token, repo, cfg_err = resolve_github_config()
    if cfg_err:
        st.session_state["sync_status"] = ("error", cfg_err)
    elif token and repo:
        url = f"https://api.github.com/repos/{repo}/contents/{DATA_FILE}"
        headers = get_gh_headers(token)
        try:
            r = requests.get(url, headers=headers, params={"t": int(time.time() * 1000)}, timeout=10)
            if r.status_code == 200:
                resp_json = r.json()
                st.session_state["gh_sha"] = resp_json.get("sha")
                content_b64 = resp_json.get("content", "")
                if content_b64:
                    encrypted_str = base64.b64decode(content_b64).decode("utf-8")
                else:
                    raw_headers = dict(headers)
                    raw_headers["Accept"] = "application/vnd.github.raw"
                    encrypted_str = requests.get(url, headers=raw_headers, timeout=10).text
                loaded = ensure_schema(decrypt_payload(encrypted_str))
                st.session_state["sync_status"] = ("ok", f"Cloud-Speicher aktiv ({repo})")
                return loaded

            elif r.status_code == 404:
                # Prüfen, ob das Repo erreichbar ist und Datei erstmalig angelegt werden kann
                r_repo = requests.get(f"https://api.github.com/repos/{repo}", headers=headers, timeout=8)
                if r_repo.status_code == 200:
                    init_data = json.loads(json.dumps(DEFAULT_DATA))
                    # Lokale Daten übernehmen, falls im aktuellen Container noch welche liegen
                    if os.path.exists(DATA_FILE):
                        try:
                            with open(DATA_FILE, "r", encoding="utf-8") as f:
                                init_data = ensure_schema(decrypt_payload(f.read()))
                        except Exception:
                            pass
                    ok, push_err = push_encrypted_to_github(token, repo, encrypt_payload(init_data))
                    if ok:
                        st.session_state["sync_status"] = ("ok", f"Cloud-Speicher verbunden ({repo})")
                        return init_data
                    else:
                        st.session_state["sync_status"] = ("error", push_err)
                        return init_data
                elif r_repo.status_code == 401:
                    st.session_state["sync_status"] = ("error", "Dein `GITHUB_TOKEN` in den Streamlit Secrets ist ungültig oder abgelaufen.")
                else:
                    st.session_state["sync_status"] = (
                        "error",
                        f"Repository `{repo}` nicht gefunden oder im GitHub-Token nicht freigegeben. "
                        "Bitte prüfe `GITHUB_REPO` in den Streamlit Secrets sowie die Repository-Auswahl deines Tokens auf GitHub."
                    )
            elif r.status_code == 401:
                st.session_state["sync_status"] = ("error", "Dein `GITHUB_TOKEN` in den Streamlit Secrets ist ungültig oder abgelaufen.")
            else:
                st.session_state["sync_status"] = ("error", f"GitHub-Abruf fehlgeschlagen (HTTP {r.status_code}).")
        except InvalidToken:
            st.error("Entschlüsselungsfehler: Der `ENCRYPTION_KEY` in den Secrets passt nicht zur gespeicherten Datei `goodvibe_data.enc` auf GitHub.")
            st.stop()
        except Exception as e:
            st.session_state["sync_status"] = ("error", f"GitHub-Verbindung fehlgeschlagen: {e}")

    # Lokaler Fallback nur als Notanker innerhalb derselben Sitzung
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return ensure_schema(decrypt_payload(f.read()))
        except Exception:
            pass

    return json.loads(json.dumps(DEFAULT_DATA))

def save_data(data: dict):
    st.session_state["app_data"] = data
    encrypted_str = encrypt_payload(data)

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            f.write(encrypted_str)
    except Exception:
        pass

    token, repo, cfg_err = resolve_github_config()
    if cfg_err:
        st.session_state["sync_status"] = ("error", cfg_err)
        return

    ok, err_msg = push_encrypted_to_github(token, repo, encrypted_str)
    if ok:
        st.session_state["sync_status"] = ("ok", f"Cloud-Speicher aktiv ({repo})")
    else:
        st.session_state["sync_status"] = ("error", err_msg)

if "app_data" not in st.session_state:
    st.session_state["app_data"] = load_data()

data = ensure_schema(st.session_state["app_data"])

# ==========================================
# 6. LOGIK-CHECKS: HUND & ANSCHAFFUNGSLISTE
# ==========================================
ALL_DOG_TRICKS = [
    "backflip",
    "chase",
    "side_roll",
    "sit",
    "paw",
    "plant_hide",
    "toy",
    "sleep",
    "maennchen"
]

def evaluate_dog_health(data: dict):
    journal_dates = sorted(data["journal"].keys())
    today = get_today()

    if not journal_dates:
        return

    first_date = date.fromisoformat(journal_dates[0])
    entry_set = set(journal_dates)

    is_sick = False
    missed_streak = 0
    recovery_streak = 0

    curr = first_date
    yesterday = today - timedelta(days=1)

    while curr <= yesterday:
        d_str = curr.isoformat()
        if d_str in entry_set:
            missed_streak = 0
            if is_sick:
                recovery_streak += 1
                if recovery_streak >= 5:
                    is_sick = False
                    recovery_streak = 0
        else:
            missed_streak += 1
            if is_sick:
                recovery_streak = 0
            elif missed_streak >= 3:
                is_sick = True
                recovery_streak = 0
        curr += timedelta(days=1)

    if today.isoformat() in entry_set:
        if is_sick:
            recovery_streak += 1
            if recovery_streak >= 5:
                is_sick = False
                recovery_streak = 0

    changed = (
        data["dog"].get("is_sick") != is_sick or
        data["dog"].get("recovery_streak") != recovery_streak
    )
    data["dog"]["is_sick"] = is_sick
    data["dog"]["recovery_streak"] = recovery_streak
    if changed:
        save_data(data)

def clean_expired_wishlist_items(data: dict):
    today = get_today()
    kept_items = []
    removed_any = False

    for item in data["wishlist"]:
        chosen_month = item.get("chosen_month")
        if chosen_month:
            if chosen_month == get_month_key(today):
                kept_items.append(item)
            else:
                removed_any = True
            continue

        created = date.fromisoformat(item["created_at"])
        months_diff = (today.year - created.year) * 12 + (today.month - created.month)
        if months_diff >= 3 and today.day >= created.day:
            removed_any = True
        elif (today - created).days >= 92:
            removed_any = True
        else:
            kept_items.append(item)

    if removed_any:
        data["wishlist"] = kept_items
        save_data(data)

evaluate_dog_health(data)
clean_expired_wishlist_items(data)

if st.session_state.get("trigger_sparkle"):
    st.markdown(
        '<div class="sparkle-banner"><div class="sparkle-stars">✨🌟✨<br>💛✨💛</div></div>',
        unsafe_allow_html=True
    )
    st.session_state["trigger_sparkle"] = False

# ==========================================
# 7. HILFSFUNKTIONEN: SONNE, 3D-TRAUMKARTEN & KREISDIAGRAMM
# ==========================================
def build_rising_sun_html(revealed_today: bool, quote_text: str, flash: bool) -> str:
    flash_cls = "sun-flash-active" if flash else ""
    clickable_cls = "" if revealed_today else "sun-clickable"

    rays_outer = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        x1 = 200 + 166 * math.cos(rad)
        y1 = 232 + 166 * math.sin(rad)
        x2 = 200 + 216 * math.cos(rad)
        y2 = 232 + 216 * math.sin(rad)
        width = "3.2" if deg % 30 == 0 else "1.6"
        rays_outer.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="url(#sunRayGrad)" stroke-width="{width}" stroke-linecap="round"/>'
        )

    ornament_petals = []
    for deg in range(0, 360, 18):
        ornament_petals.append(
            f'<g transform="rotate({deg} 200 232)">'
            f'<path d="M 200 72 C 208 90 208 106 200 118 C 192 106 192 90 200 72 Z" '
            f'fill="none" stroke="#FFF3B8" stroke-width="1.3" opacity="0.85"/>'
            f'<circle cx="200" cy="64" r="2.6" fill="#FFE89C"/>'
            f'</g>'
        )

    if revealed_today:
        escaped_q = html_lib.escape(quote_text)
        q_len = len(quote_text)
        if q_len <= 80:
            f_size, l_height = "0.92rem", "1.38"
        elif q_len <= 108:
            f_size, l_height = "0.84rem", "1.34"
        else:
            f_size, l_height = "0.77rem", "1.30"

        inner_overlay = (
            f'<div class="sun-overlay-layer">'
            f'<div class="sun-quote-box">'
            f'<div class="sun-quote-num">Spruch des Tages</div>'
            f'<p class="sun-quote-body" style="font-size:{f_size}; line-height:{l_height};">„{escaped_q}“</p>'
            f'</div>'
            f'</div>'
        )
    else:
        inner_overlay = (
            '<div class="sun-overlay-layer">'
            '<div class="sun-tap-hint">Sonne antippen für deinen heutigen Spruch</div>'
            '</div>'
        )

    return (
        f'<div class="sun-horizon-wrapper {flash_cls} {clickable_cls}">'
        f'<svg viewBox="0 0 400 234" preserveAspectRatio="xMidYMax meet" width="100%" height="231" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<radialGradient id="sunCoreGrad" cx="50%" cy="100%" r="78%">'
        f'<stop offset="0%" stop-color="#FFFCE0"/>'
        f'<stop offset="38%" stop-color="#F7D060"/>'
        f'<stop offset="78%" stop-color="#C9931E"/>'
        f'<stop offset="100%" stop-color="#7D5508"/>'
        f'</radialGradient>'
        f'<linearGradient id="sunRayGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFF5C0"/>'
        f'<stop offset="60%" stop-color="#E5B946"/>'
        f'<stop offset="100%" stop-color="#9A6C10" stop-opacity="0.2"/>'
        f'</linearGradient>'
        f'<clipPath id="horizonClip"><rect x="0" y="0" width="400" height="232"/></clipPath>'
        f'</defs>'
        f'<g clip-path="url(#horizonClip)">'
        f'<circle cx="200" cy="232" r="210" fill="url(#sunCoreGrad)" opacity="0.14"/>'
        f'<g class="sun-rotator-outer">{"".join(rays_outer)}</g>'
        f'<g class="sun-rotator-inner">{"".join(ornament_petals)}'
        f'<circle cx="200" cy="232" r="160" fill="none" stroke="#FFE9A3" stroke-width="1.6" stroke-dasharray="5 5"/>'
        f'</g>'
        f'<circle cx="200" cy="232" r="146" fill="url(#sunCoreGrad)" stroke="#FFF4BE" stroke-width="2.4"/>'
        f'<circle cx="200" cy="232" r="128" fill="none" stroke="#8C5E0A" stroke-width="1.2" stroke-dasharray="3 4" opacity="0.7"/>'
        f'<circle cx="200" cy="232" r="112" fill="none" stroke="#FFF6CC" stroke-width="1.1" opacity="0.65"/>'
        f'</g>'
        f'<line x1="4" y1="232.5" x2="396" y2="232.5" stroke="#FFF3B8" stroke-width="3"/>'
        f'</svg>'
        f'{inner_overlay}'
        f'</div>'
    )

DREAM_CATEGORIES = ["Liebe", "Spaß", "Hass", "Angst", "Nichts"]

DREAM_CATEGORY_META = {
    "Liebe": {"color": "#E0115F", "subtitle": "Silber & Rubinherz"},
    "Spaß": {"color": "#FFD700", "subtitle": "Gold & Gelber Tansanit"},
    "Hass": {"color": "#FF6A00", "subtitle": "Bronze & Oranger Faust-Edelstein"},
    "Angst": {"color": "#1E88E5", "subtitle": "Eisen & Tiefblauer Topas"},
    "Nichts": {"color": "#8D6E63", "subtitle": "Edelholz & Schwarzer Onyx"}
}

def build_dream_card_svg(category: str, dream_name: str, uid: str) -> str:
    safe_title = html_lib.escape(dream_name.strip())
    if len(safe_title) > 16:
        safe_title = safe_title[:15] + "…"

    if category == "Liebe":
        svg = (
            f'<svg viewBox="0 0 160 205" width="100%" height="154" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>'
            f'<linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#ECEFF4"/><stop offset="45%" stop-color="#B8C2CC"/><stop offset="100%" stop-color="#6F7B88"/>'
            f'</linearGradient>'
            f'<linearGradient id="gem_{uid}" x1="20%" y1="10%" x2="85%" y2="90%">'
            f'<stop offset="0%" stop-color="#FF7AA8"/><stop offset="40%" stop-color="#E0115F"/><stop offset="100%" stop-color="#6B0026"/>'
            f'</linearGradient>'
            f'<filter id="sh_{uid}"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#1E0510" flood-opacity="0.6"/></filter>'
            f'</defs>'
            f'<rect x="3" y="3" width="154" height="199" rx="14" fill="url(#bg_{uid})" stroke="#FFFFFF" stroke-width="2.2"/>'
            f'<rect x="10" y="10" width="140" height="185" rx="10" fill="none" stroke="#E8EEF5" stroke-width="1.2"/>'
            f'<circle cx="18" cy="18" r="3" fill="#FFFFFF"/><circle cx="142" cy="18" r="3" fill="#FFFFFF"/>'
            f'<path d="M 22 30 Q 80 14 138 30" fill="none" stroke="#FFFFFF" stroke-width="1.3" opacity="0.8"/>'
            f'<g filter="url(#sh_{uid})">'
            f'<path d="M 80 128 C 80 128 36 98 36 66 C 36 48 52 38 66 46 C 74 50 78 57 80 62 C 82 57 86 50 94 46 C 108 38 124 48 124 66 C 124 98 80 128 80 128 Z" fill="url(#gem_{uid})" stroke="#FFD6E5" stroke-width="1.8"/>'
            f'<polygon points="80,64 62,54 50,70 80,114" fill="#FF9EBF" opacity="0.32"/>'
            f'<polygon points="80,64 98,54 110,70 80,114" fill="#52001B" opacity="0.28"/>'
            f'<circle cx="58" cy="58" r="4" fill="#FFFFFF" opacity="0.75"/>'
            f'</g>'
            f'<rect x="12" y="152" width="136" height="34" rx="7" fill="rgba(25,35,45,0.82)" stroke="#E3E9F0" stroke-width="1.2"/>'
            f'<text x="80" y="173" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="700" font-family="Quicksand, sans-serif">{safe_title}</text>'
            f'</svg>'
        )
    elif category == "Spaß":
        svg = (
            f'<svg viewBox="0 0 160 205" width="100%" height="154" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>'
            f'<linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#145A55"/><stop offset="55%" stop-color="#0C3B38"/><stop offset="100%" stop-color="#4A3808"/>'
            f'</linearGradient>'
            f'<radialGradient id="gem_{uid}" cx="38%" cy="32%" r="65%">'
            f'<stop offset="0%" stop-color="#FFFDE0"/><stop offset="35%" stop-color="#FFE642"/><stop offset="80%" stop-color="#D49B00"/><stop offset="100%" stop-color="#7A5200"/>'
            f'</radialGradient>'
            f'<filter id="sh_{uid}"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#000" flood-opacity="0.6"/></filter>'
            f'</defs>'
            f'<rect x="3" y="3" width="154" height="199" rx="14" fill="url(#bg_{uid})" stroke="#FFD700" stroke-width="2.4"/>'
            f'<rect x="10" y="10" width="140" height="185" rx="10" fill="none" stroke="#F7D560" stroke-width="1.2" stroke-dasharray="4 3"/>'
            f'<g filter="url(#sh_{uid})">'
            f'<circle cx="80" cy="84" r="40" fill="url(#gem_{uid})" stroke="#FFF7BD" stroke-width="2"/>'
            f'<polygon points="80,46 112,65 112,103 80,122 48,103 48,65" fill="none" stroke="#FFFBE0" stroke-width="1" opacity="0.55"/>'
            f'<ellipse cx="66" cy="74" rx="4.5" ry="6" fill="#4A3200"/>'
            f'<ellipse cx="94" cy="74" rx="4.5" ry="6" fill="#4A3200"/>'
            f'<circle cx="67.5" cy="72" r="1.6" fill="#FFF"/>'
            f'<circle cx="95.5" cy="72" r="1.6" fill="#FFF"/>'
            f'<path d="M 60 89 Q 80 110 100 89" fill="none" stroke="#4A3200" stroke-width="3.6" stroke-linecap="round"/>'
            f'</g>'
            f'<rect x="12" y="152" width="136" height="34" rx="7" fill="rgba(10,32,30,0.88)" stroke="#FFD700" stroke-width="1.3"/>'
            f'<text x="80" y="173" text-anchor="middle" fill="#FFF6CC" font-size="11.5" font-weight="700" font-family="Quicksand, sans-serif">{safe_title}</text>'
            f'</svg>'
        )
    elif category == "Hass":
        svg = (
            f'<svg viewBox="0 0 160 205" width="100%" height="154" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>'
            f'<linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#8C5832"/><stop offset="50%" stop-color="#59351C"/><stop offset="100%" stop-color="#2E1A0C"/>'
            f'</linearGradient>'
            f'<linearGradient id="gem_{uid}" x1="15%" y1="10%" x2="85%" y2="90%">'
            f'<stop offset="0%" stop-color="#FFD180"/><stop offset="40%" stop-color="#FF6D00"/><stop offset="100%" stop-color="#8C2300"/>'
            f'</linearGradient>'
            f'<filter id="sh_{uid}"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs>'
            f'<rect x="3" y="3" width="154" height="199" rx="14" fill="url(#bg_{uid})" stroke="#CD7F32" stroke-width="2.5"/>'
            f'<rect x="10" y="10" width="140" height="185" rx="9" fill="none" stroke="#E09F67" stroke-width="1.2"/>'
            f'<circle cx="17" cy="17" r="3" fill="#CD7F32"/><circle cx="143" cy="17" r="3" fill="#CD7F32"/>'
            f'<g filter="url(#sh_{uid})">'
            f'<path d="M 50 74 L 50 56 Q 50 48 58 48 Q 65 48 65 56 L 65 46 Q 65 39 73 39 Q 81 39 81 46 L 81 44 Q 81 38 89 38 Q 97 38 97 45 L 97 50 Q 97 44 104 44 Q 111 44 111 53 L 111 88 Q 111 108 94 116 L 94 128 L 64 128 L 64 115 Q 48 106 48 86 Z" fill="url(#gem_{uid})" stroke="#FFE0B2" stroke-width="1.7"/>'
            f'<path d="M 52 76 L 92 76 Q 102 76 102 86 Q 102 94 90 94 L 62 94" fill="url(#gem_{uid})" stroke="#FFE0B2" stroke-width="1.6"/>'
            f'<line x1="65" y1="52" x2="65" y2="74" stroke="#7A1C00" stroke-width="1.6"/>'
            f'<line x1="81" y1="48" x2="81" y2="74" stroke="#7A1C00" stroke-width="1.6"/>'
            f'<line x1="97" y1="50" x2="97" y2="74" stroke="#7A1C00" stroke-width="1.6"/>'
            f'</g>'
            f'<rect x="12" y="152" width="136" height="34" rx="7" fill="rgba(28,14,6,0.86)" stroke="#CD7F32" stroke-width="1.3"/>'
            f'<text x="80" y="173" text-anchor="middle" fill="#FFE6CC" font-size="11.5" font-weight="700" font-family="Quicksand, sans-serif">{safe_title}</text>'
            f'</svg>'
        )
    elif category == "Angst":
        svg = (
            f'<svg viewBox="0 0 160 205" width="100%" height="154" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>'
            f'<linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#56616B"/><stop offset="50%" stop-color="#323A42"/><stop offset="100%" stop-color="#1A2026"/>'
            f'</linearGradient>'
            f'<linearGradient id="gem_{uid}" x1="25%" y1="10%" x2="80%" y2="95%">'
            f'<stop offset="0%" stop-color="#82D4FF"/><stop offset="42%" stop-color="#0D6EFD"/><stop offset="100%" stop-color="#031B4E"/>'
            f'</linearGradient>'
            f'<filter id="sh_{uid}"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#000" flood-opacity="0.75"/></filter>'
            f'</defs>'
            f'<rect x="3" y="3" width="154" height="199" rx="14" fill="url(#bg_{uid})" stroke="#8E9BA8" stroke-width="2.4"/>'
            f'<rect x="10" y="10" width="140" height="185" rx="9" fill="none" stroke="#6B7785" stroke-width="1.3"/>'
            f'<circle cx="18" cy="18" r="3" fill="#9AA7B4"/><circle cx="142" cy="18" r="3" fill="#9AA7B4"/>'
            f'<circle cx="18" cy="142" r="3" fill="#9AA7B4"/><circle cx="142" cy="142" r="3" fill="#9AA7B4"/>'
            f'<g filter="url(#sh_{uid})">'
            f'<path d="M 80 36 C 80 36 114 82 114 104 C 114 123 99 136 80 136 C 61 136 46 123 46 104 C 46 82 80 36 80 36 Z" fill="url(#gem_{uid})" stroke="#B8E7FF" stroke-width="1.8"/>'
            f'<polygon points="80,44 62,98 80,128" fill="#B3E5FC" opacity="0.28"/>'
            f'<polygon points="80,44 98,98 80,128" fill="#021030" opacity="0.32"/>'
            f'<ellipse cx="67" cy="96" rx="4" ry="9" transform="rotate(-15 67 96)" fill="#FFFFFF" opacity="0.65"/>'
            f'</g>'
            f'<rect x="12" y="152" width="136" height="34" rx="7" fill="rgba(14,20,26,0.88)" stroke="#8E9BA8" stroke-width="1.2"/>'
            f'<text x="80" y="173" text-anchor="middle" fill="#E3F2FD" font-size="11.5" font-weight="700" font-family="Quicksand, sans-serif">{safe_title}</text>'
            f'</svg>'
        )
    else:
        svg = (
            f'<svg viewBox="0 0 160 205" width="100%" height="154" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>'
            f'<linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#8D623F"/><stop offset="50%" stop-color="#6B4426"/><stop offset="100%" stop-color="#472B16"/>'
            f'</linearGradient>'
            f'<linearGradient id="gem_{uid}" x1="20%" y1="10%" x2="85%" y2="90%">'
            f'<stop offset="0%" stop-color="#666666"/><stop offset="30%" stop-color="#1C1C1C"/><stop offset="100%" stop-color="#000000"/>'
            f'</linearGradient>'
            f'<filter id="sh_{uid}"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs>'
            f'<rect x="3" y="3" width="154" height="199" rx="14" fill="url(#bg_{uid})" stroke="#C49A6C" stroke-width="2.4"/>'
            f'<path d="M 12 35 Q 80 25 148 38 M 12 75 Q 75 88 148 70 M 12 118 Q 90 108 148 124" fill="none" stroke="#3B2210" stroke-width="1.3" opacity="0.45"/>'
            f'<rect x="10" y="10" width="140" height="185" rx="9" fill="none" stroke="#D7B38C" stroke-width="1.1"/>'
            f'<g filter="url(#sh_{uid})">'
            f'<path d="M 61 63 C 61 46 72 38 83 38 C 96 38 106 47 106 59 C 106 71 97 76 88 82 C 83 86 82 90 82 97 L 72 97 C 72 87 74 81 81 76 C 88 70 93 66 93 59 C 93 52 88 48 82 48 C 75 48 71 53 71 63 Z" fill="url(#gem_{uid})" stroke="#B0B0B0" stroke-width="1.8"/>'
            f'<circle cx="77" cy="116" r="8.5" fill="url(#gem_{uid})" stroke="#B0B0B0" stroke-width="1.8"/>'
            f'<circle cx="74" cy="113" r="2.2" fill="#FFFFFF" opacity="0.7"/>'
            f'</g>'
            f'<rect x="12" y="152" width="136" height="34" rx="7" fill="rgba(30,17,8,0.88)" stroke="#C49A6C" stroke-width="1.2"/>'
            f'<text x="80" y="173" text-anchor="middle" fill="#F5E6D3" font-size="11.5" font-weight="700" font-family="Quicksand, sans-serif">{safe_title}</text>'
            f'</svg>'
        )

    return f'<div class="dream-card-slot dream-grid-marker">{svg}</div>'

@st.dialog("Traumerinnerung")
def show_dream_dialog(dream: dict):
    cat = dream.get("category", "Nichts")
    meta = DREAM_CATEGORY_META.get(cat, DREAM_CATEGORY_META["Nichts"])
    safe_name = html_lib.escape(dream.get("name", "Unbenannter Traum"))
    safe_desc = html_lib.escape(dream.get("description", "")).replace("\n", "<br>")
    created_raw = dream.get("created_at", get_today_str())
    try:
        nice_date = date.fromisoformat(created_raw).strftime("%d.%m.%Y")
    except Exception:
        nice_date = created_raw

    card_preview = build_dream_card_svg(cat, dream.get("name", ""), "dlg")
    st.markdown(
        f'<div style="max-width:170px; margin:0 auto 12px auto;">{card_preview}</div>'
        f'<div style="text-align:center; margin-bottom:12px;">'
        f'<span style="background:rgba(212,175,55,0.2); border:1px solid {meta["color"]}; border-radius:14px; padding:3px 12px; font-size:0.8rem; font-weight:700;">'
        f'Kategorie: {cat} • {nice_date}</span></div>'
        f'<div class="gold-card" style="margin-top:8px;">'
        f'<div style="color:#FFE8A3; font-family:Playfair Display,serif; font-size:1.2rem; font-weight:700; margin-bottom:8px;">{safe_name}</div>'
        f'<div style="color:#FFFFFF; line-height:1.55; font-size:0.96rem;">{safe_desc}</div>'
        f'</div>',
        unsafe_allow_html=True
    )

def build_dream_pie_chart_html(dreams: list) -> str:
    total = len(dreams)
    if total == 0:
        return ""

    counts = {cat: 0 for cat in DREAM_CATEGORIES}
    for d in dreams:
        c = d.get("category", "Nichts")
        counts[c] = counts.get(c, 0) + 1

    cx, cy, r = 100, 100, 76
    start_angle = -90.0
    slices_svg = []
    legend_rows = []

    non_zero_cats = [c for c in DREAM_CATEGORIES if counts[c] > 0]

    if len(non_zero_cats) == 1:
        only_cat = non_zero_cats[0]
        col = DREAM_CATEGORY_META[only_cat]["color"]
        slices_svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" stroke="#062B29" stroke-width="2"/>')
    else:
        for cat in DREAM_CATEGORIES:
            cnt = counts[cat]
            if cnt == 0:
                continue
            pct = cnt / total
            sweep = pct * 360.0
            end_angle = start_angle + sweep
            x1 = cx + r * math.cos(math.radians(start_angle))
            y1 = cy + r * math.sin(math.radians(start_angle))
            x2 = cx + r * math.cos(math.radians(end_angle))
            y2 = cy + r * math.sin(math.radians(end_angle))
            large_arc = 1 if sweep > 180 else 0
            col = DREAM_CATEGORY_META[cat]["color"]
            slices_svg.append(
                f'<path d="M {cx} {cy} L {x1:.2f} {y1:.2f} A {r} {r} 0 {large_arc} 1 {x2:.2f} {y2:.2f} Z" '
                f'fill="{col}" stroke="#062B29" stroke-width="2.2"/>'
            )
            start_angle = end_angle

    for cat in DREAM_CATEGORIES:
        cnt = counts[cat]
        pct_val = (cnt / total) * 100.0
        col = DREAM_CATEGORY_META[cat]["color"]
        legend_rows.append(
            f'<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px; font-size:0.86rem;">'
            f'<div style="display:flex; align-items:center; gap:8px;">'
            f'<span style="display:inline-block; width:12px; height:12px; border-radius:3px; background:{col}; border:1px solid #FFF4BD;"></span>'
            f'<span style="color:#FFFFFF; font-weight:600;">{cat}</span>'
            f'</div>'
            f'<span style="color:#FFE8A3; font-weight:700;">{pct_val:.1f}% ({cnt})</span>'
            f'</div>'
        )

    return (
        f'<div class="gold-card" style="margin-top:14px;">'
        f'<div style="text-align:center; font-family:Playfair Display,serif; font-size:1.12rem; color:#FFE8A3; margin-bottom:12px; font-weight:700;">'
        f'Traum-Verteilung ({total} Träume gesamt)</div>'
        f'<div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:center; gap:18px;">'
        f'<svg width="175" height="175" viewBox="0 0 200 200">'
        f'<circle cx="100" cy="100" r="82" fill="none" stroke="#D4AF37" stroke-width="1.5" opacity="0.6"/>'
        f'{"".join(slices_svg)}'
        f'<circle cx="100" cy="100" r="34" fill="#073633" stroke="#D4AF37" stroke-width="2"/>'
        f'<text x="100" y="105" text-anchor="middle" fill="#FFE8A3" font-size="15" font-weight="700" font-family="Quicksand, sans-serif">{total}</text>'
        f'</svg>'
        f'<div style="flex:1; min-width:185px;">{"".join(legend_rows)}</div>'
        f'</div>'
        f'</div>'
    )

# ==========================================
# 8. HEADER: GOOD / VIBE UNTEREINANDER LINKS + HAMBURGER-BUTTON (☰) RECHTS
# ==========================================
ALL_LAYERS = ["Start", "Tagebuch", "Anschaffungen", "Traumtagebuch"]

if "active_layer" not in st.session_state:
    st.session_state["active_layer"] = "Start"
if "nav_menu_open" not in st.session_state:
    st.session_state["nav_menu_open"] = False

col_logo, col_menu_btn = st.columns([0.82, 0.18], vertical_alignment="center")
with col_logo:
    st.markdown('<div class="goodvibe-logo-stacked">Good<br>Vibe</div>', unsafe_allow_html=True)
with col_menu_btn:
    if st.button("☰", key="hamburger_toggle_btn", help="Layer-Übersicht öffnen"):
        st.session_state["nav_menu_open"] = not st.session_state["nav_menu_open"]
        st.rerun()

# Wichtige Diagnose-Meldung einblenden, falls GitHub-Secrets noch nicht greifen
sync_state, sync_msg = st.session_state.get("sync_status", ("", ""))
if sync_state == "error":
    st.error(f"Hinweis zur dauerhaften Speicherung: {sync_msg}")

if st.session_state["nav_menu_open"]:
    badge_markup = f'<div class="sync-badge-ok">✓ {html_lib.escape(sync_msg)}</div>' if sync_state == "ok" else ""
    st.markdown(
        f'<div class="nav-drawer-box"><div class="nav-drawer-title">Layer auswählen</div>{badge_markup}</div>',
        unsafe_allow_html=True
    )
    for layer_name in ALL_LAYERS:
        is_current = (st.session_state["active_layer"] == layer_name)
        btn_type = "primary" if is_current else "secondary"
        if st.button(layer_name, key=f"nav_select_{layer_name}", type=btn_type, use_container_width=True):
            st.session_state["active_layer"] = layer_name
            st.session_state["nav_menu_open"] = False
            st.rerun()
    st.markdown("<hr style='margin:6px 0 14px 0; border:0; border-top:1px solid rgba(212,175,55,0.5);'>", unsafe_allow_html=True)

layer = st.session_state["active_layer"]

# ==========================================
# LAYER 1: START (ZUFÄLLIGER TÄGLICHER SPRUCH IN DER SONNE & AUFGABEN)
# ==========================================
if layer == "Start":
    today_str = get_today_str()
    q_state = data["quote_state"]
    _, daily_quote_text = get_daily_random_quote()
    revealed_today = (q_state.get("last_revealed_date") == today_str)
    just_flashed = st.session_state.pop("sun_flash", False)

    sun_html = build_rising_sun_html(
        revealed_today=revealed_today,
        quote_text=daily_quote_text,
        flash=just_flashed
    )

    with st.columns(1)[0]:
        st.markdown(sun_html, unsafe_allow_html=True)
        if not revealed_today:
            if st.button("Spruch des Tages enthüllen", key="reveal_sun_btn", use_container_width=True):
                data["quote_state"]["last_revealed_date"] = today_str
                save_data(data)
                st.session_state["sun_flash"] = True
                st.rerun()

    st.markdown('<div class="gold-section-title">Meine Aufgaben & Notizen</div>', unsafe_allow_html=True)

    with st.expander("Neue Aufgabe mit Teilaufgaben hinzufügen", expanded=False):
        with st.form("add_todo_form", clear_on_submit=True):
            task_title = st.text_input("Hauptaufgabe", placeholder="z. B. Wocheneinkauf planen")
            subtasks_raw = st.text_area(
                "Teilaufgaben (optional – eine pro Zeile)",
                placeholder="Obst & Gemüse\nHafermilch\nBlumen mitbringen",
                height=90
            )
            submitted = st.form_submit_button("Zur Liste hinzufügen")
            if submitted and task_title.strip():
                subtasks = [
                    {"id": f"sub_{int(time.time()*1000)}_{i}", "text": line.strip()}
                    for i, line in enumerate(subtasks_raw.splitlines())
                    if line.strip()
                ]
                data["todos"].append({
                    "id": f"todo_{int(time.time()*1000)}",
                    "title": task_title.strip(),
                    "subtasks": subtasks
                })
                save_data(data)
                st.rerun()

    if not data["todos"]:
        st.info("Alles erledigt! Füge oben eine neue Aufgabe hinzu.")
    else:
        for todo in list(data["todos"]):
            with st.container():
                col_text, col_check = st.columns([0.84, 0.16])
                with col_text:
                    st.markdown(f"<div style='color:#FFFFFF; font-weight:700; padding-top:4px;'>• {html_lib.escape(todo['title'])}</div>", unsafe_allow_html=True)
                with col_check:
                    if st.checkbox("Erledigt", key=f"chk_{todo['id']}", label_visibility="collapsed"):
                        data["todos"] = [t for t in data["todos"] if t["id"] != todo["id"]]
                        save_data(data)
                        st.session_state["trigger_sparkle"] = True
                        st.rerun()

                for sub in list(todo.get("subtasks", [])):
                    scol_text, scol_check = st.columns([0.84, 0.16])
                    with scol_text:
                        st.markdown(f"<div style='color:#E3F4F3; font-style:italic; padding-left:16px;'>↳ {html_lib.escape(sub['text'])}</div>", unsafe_allow_html=True)
                    with scol_check:
                        if st.checkbox("Erledigt", key=f"chk_{sub['id']}", label_visibility="collapsed"):
                            todo["subtasks"] = [s for s in todo["subtasks"] if s["id"] != sub["id"]]
                            save_data(data)
                            st.session_state["trigger_sparkle"] = True
                            st.rerun()

                st.markdown("<hr style='margin:8px 0 12px 0; border:0; border-top:1px solid rgba(212,175,55,0.45);'>", unsafe_allow_html=True)

# ==========================================
# LAYER 2: 3-MINUTEN TAGEBUCH & JUNGER BERNER SENNENHUND
# ==========================================
elif layer == "Tagebuch":
    today_str = get_today_str()
    has_entry_today = today_str in data["journal"]
    is_sick = data["dog"].get("is_sick", False)
    rec_streak = data["dog"].get("recovery_streak", 0)
    just_fed = st.session_state.pop("just_fed_dog", False)
    just_rerolled = st.session_state.pop("just_rerolled_trick", False)

    if is_sick:
        dog_mode = "sick_half_bone" if (just_fed or has_entry_today) else "sick_sad"
    else:
        if just_fed:
            dog_mode = "eat_twice_then_normal"
        elif just_rerolled:
            dog_mode = "trick_twice_then_normal"
        elif has_entry_today:
            dog_mode = "normal_idle"
        else:
            dog_mode = "excited_greet"

    trick_choice = data["dog"].get("today_trick", "backflip")
    if trick_choice not in ALL_DOG_TRICKS:
        trick_choice = "backflip"

    dog_html = f"""<!DOCTYPE html>
<html>
<head>
<style>
body {{
    margin: 0; padding: 0; background: transparent;
    font-family: 'Quicksand', sans-serif;
    display: flex; justify-content: center;
}}
.dog-stage {{
    width: 100%; max-width: 460px; height: 198px;
    background: linear-gradient(180deg, rgba(8, 52, 49, 0.88) 0%, rgba(5, 34, 32, 0.92) 100%);
    border: 1.8px solid #D4AF37; border-radius: 18px;
    position: relative; overflow: hidden;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    box-sizing: border-box;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
}}
.status-text {{
    font-size: 13px; font-weight: 700; color: #FFFFFF;
    margin-top: 4px; text-align: center; padding: 0 12px;
}}
.sub-badge {{
    font-size: 11px; color: #F3D078; margin-top: 2px; font-weight: 600;
}}
@keyframes wagFast {{
    0%, 100% {{ transform: rotate(-24deg); }}
    50% {{ transform: rotate(26deg); }}
}}
@keyframes wagCalm {{
    0%, 100% {{ transform: rotate(-10deg); }}
    50% {{ transform: rotate(12deg); }}
}}
@keyframes happyBounce {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-7px); }}
}}
@keyframes backflipAnim {{
    0% {{ transform: translateY(0) rotate(0deg); }}
    25% {{ transform: translateY(-30px) rotate(-90deg); }}
    50% {{ transform: translateY(-40px) rotate(-180deg); }}
    75% {{ transform: translateY(-22px) rotate(-270deg); }}
    100% {{ transform: translateY(0) rotate(-360deg); }}
}}
@keyframes spinTail {{
    0% {{ transform: rotate(0deg); }}
    100% {{ transform: rotate(360deg); }}
}}
@keyframes sideRollAnim {{
    0%, 100% {{ transform: translateX(0) rotate(0deg) scaleY(1); }}
    30% {{ transform: translateX(-14px) rotate(-95deg) scaleY(0.92); }}
    60% {{ transform: translateX(-14px) rotate(-180deg) scaleY(0.95); }}
    85% {{ transform: translateX(6px) rotate(-350deg) scaleY(1); }}
}}
@keyframes sitAction {{
    0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
    40%, 75% {{ transform: translateY(4px) rotate(-11deg); }}
}}
@keyframes pawWave {{
    0%, 100% {{ transform: rotate(0deg) translateY(0); }}
    50% {{ transform: rotate(-38deg) translateY(-8px); }}
}}
@keyframes standUp {{
    0%, 100% {{ transform: translateY(0) rotate(0deg); }}
    50% {{ transform: translateY(-10px) rotate(-14deg); }}
}}
@keyframes breatheSlow {{
    0%, 100% {{ transform: scale(1); }}
    50% {{ transform: scale(1.035); }}
}}
@keyframes munchBone {{
    0%, 100% {{ transform: scale(1) rotate(0deg); }}
    50% {{ transform: scale(0.84) rotate(-8deg); }}
}}
@keyframes plantPeek {{
    0%, 100% {{ transform: translateX(0px); }}
    50% {{ transform: translateX(8px); }}
}}

.tail-happy {{ transform-origin: 64px 74px; animation: wagFast 0.25s infinite ease-in-out; }}
.tail-calm {{ transform-origin: 64px 74px; animation: wagCalm 0.9s infinite ease-in-out; }}
.dog-bounce {{ animation: happyBounce 0.55s infinite ease-in-out; }}
.bone-anim {{ animation: munchBone 0.42s infinite ease-in-out; transform-origin: center; }}

.dog-backflip {{ transform-origin: 102px 68px; animation: backflipAnim 1.4s ease-in-out 2 forwards; }}
.dog-chase {{ transform-origin: 102px 72px; animation: spinTail 1.25s linear 2 forwards; }}
.dog-sideroll {{ transform-origin: 102px 74px; animation: sideRollAnim 1.8s ease-in-out 2 forwards; }}
.dog-sit {{ transform-origin: 85px 88px; animation: sitAction 1.3s ease-in-out 2 forwards; }}
.dog-sit-pose {{ transform-origin: 85px 88px; transform: translateY(3px) rotate(-9deg); }}
.paw-give {{ transform-origin: 114px 80px; animation: pawWave 1.1s ease-in-out 2 forwards; }}
.dog-maennchen {{ transform-origin: 96px 90px; animation: standUp 1.2s ease-in-out 2 forwards; }}
.dog-sleep {{ animation: breatheSlow 1.9s ease-in-out 2 forwards; }}
.dog-peek {{ animation: plantPeek 1.7s ease-in-out 2 forwards; }}
.dog-toy-twice {{ animation: happyBounce 1.05s ease-in-out 2 forwards; }}
</style>
</head>
<body>
<div class="dog-stage" id="stage">
    <div id="scene-svg"></div>
    <div class="status-text" id="caption"></div>
    <div class="sub-badge" id="badge"></div>
</div>
<script>
const mode = "{dog_mode}";
const trick = "{trick_choice}";
const recStreak = {rec_streak};

const trickTwoCycleMs = {{
    "backflip": 2800,
    "chase": 2500,
    "side_roll": 3600,
    "sit": 2600,
    "paw": 2200,
    "plant_hide": 3400,
    "toy": 2100,
    "sleep": 3800,
    "maennchen": 2400
}};

function getBernesePuppySVG(state) {{
    let bodyClass = "";
    let tailClass = "tail-happy";
    let frontPawClass = "";
    let extraFront = "";

    let furBlack = "#1E2022";
    let furRust = "#C86432";
    let furWhite = "#F9F9FB";

    let eyes = '<circle cx="116" cy="46" r="3.4" fill="#111"/><circle cx="131" cy="46" r="3.4" fill="#111"/><circle cx="117" cy="44.8" r="1.2" fill="#FFF"/><circle cx="132" cy="44.8" r="1.2" fill="#FFF"/>';
    let brows = '<ellipse cx="116" cy="40.5" rx="3.5" ry="2" fill="' + furRust + '"/><ellipse cx="131" cy="40.5" rx="3.5" ry="2" fill="' + furRust + '"/>';
    let mouth = '<path d="M 119 57 Q 124 62 129 57" stroke="#1E2022" stroke-width="1.8" fill="none"/><path d="M 122 59 Q 124 66 127 59" fill="#FF8598"/>';

    if (state === "normal") {{
        bodyClass = "";
        tailClass = "tail-calm";
    }} else if (state === "excited") {{
        bodyClass = "dog-bounce";
        extraFront = '<text x="148" y="30" font-size="16">💛</text><text x="38" y="34" font-size="14">✨</text>';
    }} else if (state === "eating") {{
        bodyClass = "dog-bounce";
        extraFront = '<g class="bone-anim"><rect x="145" y="64" width="22" height="7" rx="3" fill="#FFF8E7" stroke="#D4AF37" stroke-width="1.5"/><circle cx="144" cy="64" r="4.5" fill="#FFF8E7" stroke="#D4AF37" stroke-width="1.5"/><circle cx="144" cy="71" r="4.5" fill="#FFF8E7" stroke="#D4AF37" stroke-width="1.5"/><circle cx="168" cy="64" r="4.5" fill="#FFF8E7" stroke="#D4AF37" stroke-width="1.5"/><circle cx="168" cy="71" r="4.5" fill="#FFF8E7" stroke="#D4AF37" stroke-width="1.5"/></g>';
    }} else if (state === "backflip") {{
        bodyClass = "dog-backflip";
        extraFront = '<text x="155" y="28" font-size="15">✨</text><text x="38" y="30" font-size="15">🌟</text>';
    }} else if (state === "chase") {{
        bodyClass = "dog-chase";
        extraFront = '<text x="154" y="34" font-size="15">🌀</text>';
    }} else if (state === "side_roll") {{
        bodyClass = "dog-sideroll";
        extraFront = '<text x="152" y="32" font-size="15">💫</text>';
    }} else if (state === "sit") {{
        bodyClass = "dog-sit";
        extraFront = '<text x="148" y="34" font-size="15">🐾</text>';
    }} else if (state === "paw") {{
        bodyClass = "dog-sit-pose";
        frontPawClass = "paw-give";
        extraFront = '<text x="148" y="48" font-size="15">🤝✨</text>';
    }} else if (state === "plant_hide") {{
        bodyClass = "dog-peek";
        extraFront = `
        <g>
            <polygon points="104,76 146,76 140,104 110,104" fill="#B87333" stroke="#D4AF37" stroke-width="1.6"/>
            <rect x="101" y="72" width="48" height="6" rx="3" fill="#CD853F" stroke="#D4AF37" stroke-width="1.3"/>
            <path d="M 125 74 C 102 56 92 34 104 20 C 118 28 124 50 125 74 Z" fill="#1E7A56" stroke="#36A87B" stroke-width="1.2"/>
            <path d="M 125 74 C 148 54 160 34 146 18 C 132 28 126 50 125 74 Z" fill="#176647" stroke="#36A87B" stroke-width="1.2"/>
            <path d="M 125 74 C 118 44 120 18 126 10 C 134 22 132 46 125 74 Z" fill="#258F66" stroke="#48C291" stroke-width="1.2"/>
            <path d="M 122 74 C 95 68 84 52 90 40 C 104 44 115 58 122 74 Z" fill="#196E4D" stroke="#36A87B" stroke-width="1.1"/>
            <path d="M 128 74 C 154 68 166 52 158 40 C 145 44 134 58 128 74 Z" fill="#196E4D" stroke="#36A87B" stroke-width="1.1"/>
        </g>`;
    }} else if (state === "toy") {{
        bodyClass = "dog-toy-twice";
        extraFront = '<circle cx="158" cy="84" r="10" fill="#FF6F91" stroke="#F3D078" stroke-width="2"/><path d="M 151 79 Q 158 89 165 79" stroke="#FFF" stroke-width="1.5" fill="none"/>';
    }} else if (state === "sleep") {{
        bodyClass = "dog-sleep";
        tailClass = "";
        eyes = '<path d="M 112 47 Q 116 50 120 47" stroke="#111" stroke-width="2" fill="none"/><path d="M 127 47 Q 131 50 135 47" stroke="#111" stroke-width="2" fill="none"/>';
        mouth = '<path d="M 120 57 Q 124 59 128 57" stroke="#1E2022" stroke-width="1.8" fill="none"/>';
        extraFront = '<text x="146" y="34" font-size="14" fill="#FFE8A3" font-weight="bold">Zzz...</text>';
    }} else if (state === "maennchen") {{
        bodyClass = "dog-maennchen";
        extraFront = '<text x="148" y="30" font-size="16">🐾✨</text>';
    }} else if (state === "sick_sad" || state === "sick_half_bone") {{
        tailClass = "";
        eyes = '<circle cx="116" cy="48" r="3" fill="#111"/><circle cx="131" cy="48" r="3" fill="#111"/><path d="M 111 42 L 120 45" stroke="#FFF" stroke-width="1.5"/><path d="M 136 42 L 127 45" stroke="#FFF" stroke-width="1.5"/>';
        mouth = '<path d="M 118 61 Q 124 55 130 61" stroke="#1E2022" stroke-width="1.8" fill="none"/>';
        extraFront = '<text x="144" y="34" font-size="15">🤒💧</text>';
        if (state === "sick_half_bone") {{
            extraFront += '<g><rect x="148" y="80" width="13" height="6" rx="2" fill="#FFF8E7" stroke="#A89F91" stroke-width="1.5"/><circle cx="147" cy="80" r="4" fill="#FFF8E7" stroke="#A89F91" stroke-width="1.5"/><circle cx="147" cy="86" r="4" fill="#FFF8E7" stroke="#A89F91" stroke-width="1.5"/></g>';
        }}
    }}

    return `<svg width="225" height="115" viewBox="0 0 225 115">
        <ellipse cx="104" cy="98" rx="56" ry="7" fill="rgba(212,175,55,0.22)"/>
        <g class="${{bodyClass}}">
            <g class="${{tailClass}}">
                <path d="M 64 74 Q 42 54 47 40" stroke="${{furBlack}}" stroke-width="9" stroke-linecap="round" fill="none"/>
                <path d="M 47 44 Q 45 38 49 35" stroke="${{furWhite}}" stroke-width="8" stroke-linecap="round" fill="none"/>
            </g>
            <ellipse cx="92" cy="75" rx="30" ry="19" fill="${{furBlack}}"/>
            <ellipse cx="114" cy="76" rx="12" ry="14" fill="${{furRust}}"/>
            <ellipse cx="116" cy="77" rx="9" ry="12" fill="${{furWhite}}"/>
            <rect x="69" y="84" width="9" height="11" rx="4" fill="${{furRust}}"/>
            <ellipse cx="73.5" cy="96" rx="5.5" ry="3.8" fill="${{furWhite}}"/>
            <rect x="82" y="85" width="9" height="10" rx="4" fill="${{furBlack}}"/>
            <ellipse cx="86.5" cy="96" rx="5.2" ry="3.6" fill="${{furWhite}}"/>
            <rect x="103" y="85" width="9" height="10" rx="4" fill="${{furRust}}"/>
            <ellipse cx="107.5" cy="96" rx="5.2" ry="3.6" fill="${{furWhite}}"/>
            <g class="${{frontPawClass}}">
                <rect x="114" y="83" width="9" height="11" rx="4" fill="${{furRust}}"/>
                <ellipse cx="118.5" cy="95" rx="5.5" ry="3.8" fill="${{furWhite}}"/>
            </g>
            <path d="M 107 62 Q 120 70 130 61" stroke="#FFD700" stroke-width="3.8" fill="none"/>
            <circle cx="123" cy="48" r="19.5" fill="${{furBlack}}"/>
            <ellipse cx="104" cy="48" rx="6.8" ry="14" transform="rotate(14 104 48)" fill="#141517"/>
            <ellipse cx="142" cy="48" rx="6.8" ry="14" transform="rotate(-14 142 48)" fill="#141517"/>
            <circle cx="113" cy="55" r="5.5" fill="${{furRust}}"/>
            <circle cx="134" cy="55" r="5.5" fill="${{furRust}}"/>
            <path d="M 123 31 C 120 39 117 48 116 56 C 116 62 131 62 131 56 C 130 48 126 39 123 31 Z" fill="${{furWhite}}"/>
            <ellipse cx="124" cy="56" rx="9.5" ry="7" fill="${{furWhite}}"/>
            ${{brows}}
            ${{eyes}}
            <ellipse cx="124" cy="52.5" rx="4.3" ry="3" fill="#111"/>
            ${{mouth}}
        </g>
        ${{extraFront}}
    </svg>`;
}}

const scene = document.getElementById("scene-svg");
const caption = document.getElementById("caption");
const badge = document.getElementById("badge");

const trickLabels = {{
    "backflip": "Wow! Dein kleiner Berner Sennenhund macht vor Freude einen Backflip!",
    "chase": "Voller Welpen-Energie jagt er seine weiße Schwanzspitze im Kreis!",
    "side_roll": "Er wirft sich vergnügt herum und macht eine seitliche Rolle!",
    "sit": "Brav! Er macht stolz Sitz und schaut dich treu an.",
    "paw": "Wie süß – er hebt seine weiße Pfote und gibt dir Pfötchen!",
    "plant_hide": "Haha! Er versteckt sich hinter der Pflanze, aber sein wedelnder Schwanz verrät ihn!",
    "toy": "Er hat seinen Knochen verputzt und spielt mit seinem Ball!",
    "sleep": "Satt und zufrieden macht dein kleiner Berner kurz die Augen zu.",
    "maennchen": "Er macht stolz Männchen für dich!"
}};

function playTrickTwiceThenNormal() {{
    const chosen = trickLabels[trick] ? trick : "backflip";
    const waitMs = trickTwoCycleMs[chosen] || 2800;
    scene.innerHTML = getBernesePuppySVG(chosen);
    caption.innerText = trickLabels[chosen];
    badge.innerText = "Heutiger Eintrag gespeichert";

    setTimeout(() => {{
        scene.innerHTML = getBernesePuppySVG("normal");
        caption.innerText = "Dein kleiner Berner ist satt, zufrieden und wieder in seiner Ausgangsposition.";
        badge.innerText = "Heutiger Eintrag gespeichert";
    }}, waitMs);
}}

if (mode === "excited_greet") {{
    scene.innerHTML = getBernesePuppySVG("excited");
    caption.innerText = "Dein kleiner Berner Sennenhund freut sich riesig, dich zu sehen!";
    badge.innerText = "Schreib deinen heutigen Eintrag, um ihm seinen Knochen zu geben.";
}} else if (mode === "eat_twice_then_normal") {{
    scene.innerHTML = getBernesePuppySVG("eating");
    caption.innerText = "Knochen-Zeit! Dein Berner-Welpe verputzt genüsslich seine Belohnung...";
    badge.innerText = "Danke für deinen heutigen Eintrag!";
    setTimeout(() => {{
        playTrickTwiceThenNormal();
    }}, 2700);
}} else if (mode === "trick_twice_then_normal") {{
    playTrickTwiceThenNormal();
}} else if (mode === "normal_idle") {{
    scene.innerHTML = getBernesePuppySVG("normal");
    caption.innerText = "Dein kleiner Berner steht entspannt und zufrieden auf seinem Platz.";
    badge.innerText = "Heutiger Eintrag gespeichert";
}} else if (mode === "sick_sad") {{
    scene.innerHTML = getBernesePuppySVG("sick_sad");
    caption.innerText = "Oh nein... dein kleiner Berner Sennenhund ist krank und schaut ganz traurig.";
    badge.innerText = `Pflege ihn gesund: ${{recStreak}} / 5 Tage in Folge Tagebuch geschrieben`;
}} else if (mode === "sick_half_bone") {{
    scene.innerHTML = getBernesePuppySVG("sick_half_bone");
    caption.innerText = "Er hat seinen Knochen heute nur halb aufgegessen und ruht sich aus...";
    badge.innerText = `Genesung läuft: ${{recStreak}} / 5 Tage in Folge geschafft!`;
}}
</script>
</body>
</html>"""
    components.html(dog_html, height=210)

    if has_entry_today and not is_sick:
        if st.button("Kleinen Berner noch ein Kunststück zeigen lassen", key="reroll_trick_btn", use_container_width=True):
            other_tricks = [t for t in ALL_DOG_TRICKS if t != trick_choice]
            data["dog"]["today_trick"] = random.choice(other_tricks)
            save_data(data)
            st.session_state["just_rerolled_trick"] = True
            st.rerun()

    existing = data["journal"].get(today_str, {})

    st.markdown('<div class="gold-section-title">3-Minuten Tagebuch</div>', unsafe_allow_html=True)

    with st.form("journal_form"):
        st.markdown("**Warum wird Heute ein schöner Tag?**")
        g1 = st.text_input("Grund 1", value=existing.get("grund_1", ""), placeholder="Grund 1...")
        g2 = st.text_input("Grund 2", value=existing.get("grund_2", ""), placeholder="Grund 2...")
        g3 = st.text_input("Grund 3", value=existing.get("grund_3", ""), placeholder="Grund 3...")

        st.markdown("**Wofür bist du aktuell sehr dankbar?**")
        dankbar = st.text_input("Für", value=existing.get("dankbar", ""), placeholder="Ich bin dankbar für...")

        st.markdown("**Was hat dich Gestern stolz auf dich selbst gemacht?**")
        stolz = st.text_input("Ereignis", value=existing.get("stolz", ""), placeholder="Das hat mich stolz gemacht...")

        st.markdown("**Welches persönliche Ziel nimmst du dir für Heute vor?**")
        ziel = st.text_input("Ziel:", value=existing.get("ziel", ""), placeholder="Mein heutiges Ziel...")

        save_journal = st.form_submit_button("Eintrag speichern & Knochen füttern")

        if save_journal:
            if not any([g1.strip(), g2.strip(), g3.strip(), dankbar.strip(), stolz.strip(), ziel.strip()]):
                st.warning("Bitte fülle mindestens ein Feld aus, bevor du speicherst.")
            else:
                priority_new_tricks = ["backflip", "chase", "side_roll", "sit", "paw", "plant_hide"]
                data["journal"][today_str] = {
                    "grund_1": g1.strip(),
                    "grund_2": g2.strip(),
                    "grund_3": g3.strip(),
                    "dankbar": dankbar.strip(),
                    "stolz": stolz.strip(),
                    "ziel": ziel.strip()
                }
                data["dog"]["today_trick"] = random.choice(priority_new_tricks)
                evaluate_dog_health(data)
                save_data(data)
                st.session_state["just_fed_dog"] = True
                st.rerun()

    st.markdown('<div class="gold-section-title">Meine Erinnerungen nach Monaten</div>', unsafe_allow_html=True)

    if not data["journal"]:
        st.caption("Noch keine vergangenen Einträge vorhanden.")
    else:
        months_map: dict[str, list[str]] = {}
        for d_key in sorted(data["journal"].keys(), reverse=True):
            ym = d_key[:7]
            months_map.setdefault(ym, []).append(d_key)

        current_ym = get_month_key()
        for ym, dates_in_month in months_map.items():
            label_prefix = "Aktueller Monat: " if ym == current_ym else ""
            count_word = "1 Eintrag" if len(dates_in_month) == 1 else f"{len(dates_in_month)} Einträge"
            with st.expander(f"{label_prefix}{format_month_de(ym)} ({count_word})", expanded=False):
                for idx_d, d_key in enumerate(dates_in_month):
                    entry = data["journal"][d_key]
                    d_nice = date.fromisoformat(d_key).strftime("%d.%m.%Y")
                    v_g1 = html_lib.escape(entry.get("grund_1") or "–")
                    v_g2 = html_lib.escape(entry.get("grund_2") or "–")
                    v_g3 = html_lib.escape(entry.get("grund_3") or "–")
                    v_dankbar = html_lib.escape(entry.get("dankbar") or "–")
                    v_stolz = html_lib.escape(entry.get("stolz") or "–")
                    v_ziel = html_lib.escape(entry.get("ziel") or "–")
                    open_attr = " open" if idx_d == 0 else ""

                    entry_html = (
                        f'<details class="journal-day-card"{open_attr}>'
                        f'<summary class="journal-day-header">'
                        f'<span>Tagebucheintrag vom {d_nice}</span>'
                        f'<span class="journal-day-hint">Details ▾</span>'
                        f'</summary>'
                        f'<div class="journal-day-body">'
                        f'<div class="journal-qa-block">'
                        f'<div class="journal-q-label">Warum wird heute ein schöner Tag?</div>'
                        f'<div class="journal-a-item"><span class="journal-bullet">1.</span>{v_g1}</div>'
                        f'<div class="journal-a-item"><span class="journal-bullet">2.</span>{v_g2}</div>'
                        f'<div class="journal-a-item"><span class="journal-bullet">3.</span>{v_g3}</div>'
                        f'</div>'
                        f'<div class="journal-qa-block">'
                        f'<div class="journal-q-label">Wofür ich aktuell sehr dankbar bin</div>'
                        f'<div class="journal-a-box">{v_dankbar}</div>'
                        f'</div>'
                        f'<div class="journal-qa-block">'
                        f'<div class="journal-q-label">Was mich gestern stolz auf mich gemacht hat</div>'
                        f'<div class="journal-a-box">{v_stolz}</div>'
                        f'</div>'
                        f'<div class="journal-qa-block">'
                        f'<div class="journal-q-label">Mein persönliches Ziel für heute</div>'
                        f'<div class="journal-a-box">{v_ziel}</div>'
                        f'</div>'
                        f'</div>'
                        f'</details>'
                    )
                    st.markdown(entry_html, unsafe_allow_html=True)

# ==========================================
# LAYER 3: LISTE FÜR ANSCHAFFUNGEN (ANWÄHLEN & ABWÄHLEN)
# ==========================================
elif layer == "Anschaffungen":
    st.markdown('<div class="gold-section-title">Liste für Anschaffungen</div>', unsafe_allow_html=True)
    st.caption("Gönn dir jeden Monat genau eine besondere Sache. Tippe einen Wunsch zum Einloggen an – mit einem erneuten Klick darauf hebst du die Wahl wieder auf.")

    with st.form("wishlist_form", clear_on_submit=True):
        col_name, col_price = st.columns([0.65, 0.35])
        with col_name:
            w_name = st.text_input("Was möchtest du dir kaufen?", placeholder="z. B. Neuer Kuschelpullover")
        with col_price:
            w_price = st.number_input("Preis (€)", min_value=0.0, step=1.0, format="%.2f")
        add_wish = st.form_submit_button("Auf die Liste setzen")
        if add_wish and w_name.strip():
            data["wishlist"].append({
                "id": f"wish_{int(time.time()*1000)}",
                "name": w_name.strip(),
                "price": float(w_price),
                "created_at": get_today_str(),
                "chosen_month": None
            })
            save_data(data)
            st.rerun()

    curr_month = get_month_key()
    chosen_this_month = next(
        (item for item in data["wishlist"] if item.get("chosen_month") == curr_month),
        None
    )

    if chosen_this_month:
        st.success(
            f"Für {format_month_de(curr_month)} ist aktuell „{chosen_this_month['name']}“ eingeloggt. "
            f"Klicke erneut auf den goldenen Eintrag, falls du deine Wahl revidieren möchtest."
        )

    if not data["wishlist"]:
        st.info("Deine Wunschliste ist aktuell leer.")
    else:
        for item in data["wishlist"]:
            created_date = date.fromisoformat(item["created_at"])
            days_left = max(0, 92 - (get_today() - created_date).days)
            price_str = f"{item['price']:.2f} €".replace(".", ",")
            safe_item_name = html_lib.escape(item["name"])

            if item.get("chosen_month") == curr_month:
                with st.columns(1)[0]:
                    wish_html = (
                        f'<div class="wish-selected wish-card-clickable">'
                        f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                        f'<span class="wish-title-ellipsis" style="font-weight:700; font-size:1.05rem; color:#FFE8A3;">★ {safe_item_name}</span>'
                        f'<span style="font-weight:700; color:#FFE8A3; white-space:nowrap;">{price_str}</span>'
                        f'</div>'
                        f'<div style="font-size:0.79rem; color:#FFF6D1; margin-top:6px;">'
                        f'Eingeloggt für {format_month_de(curr_month)} • Erneut klicken zum Abwählen'
                        f'</div>'
                        f'</div>'
                    )
                    st.markdown(wish_html, unsafe_allow_html=True)
                    if st.button("Auswahl aufheben", key=f"unbuy_{item['id']}", use_container_width=True):
                        item["chosen_month"] = None
                        save_data(data)
                        st.rerun()
            elif chosen_this_month is not None:
                wish_html = (
                    f'<div class="wish-disabled">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                    f'<span class="wish-title-ellipsis" style="font-weight:600; color:#D0E0DF;">{safe_item_name}</span>'
                    f'<span style="color:#D0E0DF; white-space:nowrap;">{price_str}</span>'
                    f'</div>'
                    f'<div style="font-size:0.76rem; color:#B8CECC; margin-top:6px;">'
                    f'Pausiert für {format_month_de(curr_month)} (noch {days_left} Tage auf der Liste)'
                    f'</div>'
                    f'</div>'
                )
                st.markdown(wish_html, unsafe_allow_html=True)
            else:
                with st.columns(1)[0]:
                    wish_html = (
                        f'<div class="wish-active wish-card-clickable">'
                        f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                        f'<span class="wish-title-ellipsis" style="font-weight:700; font-size:1.02rem; color:#FFFFFF;">{safe_item_name}</span>'
                        f'<span style="font-weight:700; color:#FFE8A3; white-space:nowrap;">{price_str}</span>'
                        f'</div>'
                        f'<div style="font-size:0.77rem; color:#D7ECEB; margin-top:6px;">'
                        f'Verfällt in {days_left} Tagen • Klicken zum Auswählen'
                        f'</div>'
                        f'</div>'
                    )
                    st.markdown(wish_html, unsafe_allow_html=True)
                    if st.button("Auswählen", key=f"buy_{item['id']}", use_container_width=True):
                        item["chosen_month"] = curr_month
                        save_data(data)
                        st.session_state["trigger_sparkle"] = True
                        st.rerun()

# ==========================================
# LAYER 4: TRAUMTAGEBUCH (3D-EDELSTEINKARTEN & KREISDIAGRAMM)
# ==========================================
elif layer == "Traumtagebuch":
    st.markdown('<div class="gold-section-title">Traumtagebuch</div>', unsafe_allow_html=True)
    st.caption("Halte deine Träume als kunstvolle Edelsteinkarten fest. Tippe auf eine Karte, um die Beschreibung zu öffnen.")

    with st.form("dream_form", clear_on_submit=True):
        col_dname, col_dcat = st.columns([0.62, 0.38])
        with col_dname:
            dream_name = st.text_input("Name des Traums", placeholder="z. B. Flug über das Meer")
        with col_dcat:
            dream_cat = st.selectbox("Kategorie", DREAM_CATEGORIES)
        dream_desc = st.text_area(
            "Traumbeschreibung",
            placeholder="Was ist in deinem Traum passiert?",
            height=100
        )
        add_dream = st.form_submit_button("Traumkarte erschaffen")
        if add_dream:
            if not dream_name.strip():
                st.warning("Bitte gib deinem Traum einen Namen.")
            else:
                data["dreams"].append({
                    "id": f"drm_{int(time.time()*1000)}",
                    "name": dream_name.strip(),
                    "category": dream_cat,
                    "description": dream_desc.strip() or "(Keine nähere Beschreibung hinterlegt)",
                    "created_at": get_today_str()
                })
                save_data(data)
                st.session_state["trigger_sparkle"] = True
                st.rerun()

    if not data["dreams"]:
        st.info("Noch keine Traumkarten vorhanden. Erschaffe oben deinen ersten Eintrag!")
    else:
        for cat in DREAM_CATEGORIES:
            cat_dreams = [d for d in data["dreams"] if d.get("category") == cat]
            meta = DREAM_CATEGORY_META[cat]
            st.markdown(
                f'<div style="margin-top:14px; margin-bottom:8px; border-left:3.5px solid {meta["color"]}; padding-left:10px;">'
                f'<span style="font-family:Playfair Display,serif; font-size:1.08rem; font-weight:700; color:#FFE8A3;">{cat}</span> '
                f'<span style="font-size:0.78rem; color:#CFE4E2;">({len(cat_dreams)} • {meta["subtitle"]})</span>'
                f'</div>',
                unsafe_allow_html=True
            )

            if not cat_dreams:
                st.caption(f"Noch keine Träume in der Kategorie „{cat}“.")
                continue

            for row_start in range(0, len(cat_dreams), 3):
                row_chunk = cat_dreams[row_start:row_start + 3]
                cols = st.columns(3)
                for idx_in_row in range(3):
                    with cols[idx_in_row]:
                        if idx_in_row < len(row_chunk):
                            drm = row_chunk[idx_in_row]
                            uid = drm["id"][-6:] + str(idx_in_row)
                            st.markdown(build_dream_card_svg(cat, drm["name"], uid), unsafe_allow_html=True)
                            if st.button("Öffnen", key=f"open_{drm['id']}"):
                                show_dream_dialog(drm)
                        else:
                            st.markdown('<div class="dream-grid-marker" style="height:1px;"></div>', unsafe_allow_html=True)

        st.markdown('<div class="gold-section-title">Traum-Statistik</div>', unsafe_allow_html=True)
        st.markdown(build_dream_pie_chart_html(data["dreams"]), unsafe_allow_html=True)
