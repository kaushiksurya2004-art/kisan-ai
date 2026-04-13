import streamlit as st
import os
import re
import time
import hashlib
import threading
import asyncio
import base64
import io
import queue
import tempfile
import functools
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from utils import (
    get_weather_data, get_market_price, get_nasa_data,
    get_soil_data, get_pest_alerts, get_govt_schemes
)

st.set_page_config(page_title="Kisan AI", page_icon="🌾", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700;800&family=Outfit:wght@300;400;500;600&display=swap');

:root {
  --bg:       #020d06;
  --surface:  #061209;
  --g1:       #0f4d20;
  --g2:       #16a34a;
  --glow:     #4ade80;
  --gold:     #f59e0b;
  --gold2:    #fbbf24;
  --text:     #f0fdf4;
  --muted:    #6ee7b7;
  --card:     rgba(6,18,9,0.85);
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  font-family: 'Outfit', sans-serif !important;
  color: var(--text) !important;
  overflow-x: hidden;
}

#MainMenu, footer, header, [data-testid="stDecoration"],
[data-testid="stStatusWidget"] { display: none !important; }

[data-testid="stAppViewContainer"]::before {
  content: '';
  position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background:
    radial-gradient(ellipse 70% 50% at 15% 20%, rgba(22,163,74,0.18) 0%, transparent 55%),
    radial-gradient(ellipse 50% 70% at 85% 80%, rgba(245,158,11,0.10) 0%, transparent 55%),
    radial-gradient(ellipse 90% 90% at 50% 50%, rgba(2,13,6,0.97) 0%, #010a04 100%);
  animation: meshMove 12s ease-in-out infinite alternate;
}
@keyframes meshMove {
  0%   { background-position: 0% 0%; }
  100% { background-position: 100% 100%; }
}

.orb {
  position: fixed; border-radius: 50%; pointer-events: none; z-index: 0;
  filter: blur(60px); opacity: 0;
  animation: orbFloat linear infinite;
}
@keyframes orbFloat {
  0%   { transform: translateY(105vh) scale(0.5); opacity: 0; }
  10%  { opacity: 0.6; }
  90%  { opacity: 0.3; }
  100% { transform: translateY(-10vh) scale(1.2); opacity: 0; }
}

[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #010a04 0%, #041508 50%, #061a0a 100%) !important;
  border-right: 1px solid rgba(74,222,128,0.12) !important;
  box-shadow: 4px 0 40px rgba(0,0,0,0.6) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] > div { padding-top: 0 !important; }

.sb-logo {
  text-align: center; padding: 24px 12px 16px;
  border-bottom: 1px solid rgba(74,222,128,0.1);
}
.sb-logo .leaf {
  font-size: 3rem; display: inline-block;
  animation: leafSway 3s ease-in-out infinite;
  filter: drop-shadow(0 0 16px rgba(74,222,128,0.6));
}
@keyframes leafSway {
  0%,100% { transform: rotate(-8deg) scale(1); }
  50%      { transform: rotate(8deg) scale(1.1); }
}
.sb-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: 1.5rem; font-weight: 800;
  background: linear-gradient(135deg, #4ade80, #f59e0b, #4ade80);
  background-size: 200% auto;
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  animation: goldShimmer 3s linear infinite;
  letter-spacing: 2px; margin-top: 8px;
}
@keyframes goldShimmer {
  from { background-position: 0% center; }
  to   { background-position: 200% center; }
}
.sb-sub {
  font-size: 0.65rem; letter-spacing: 4px; color: rgba(74,222,128,0.4);
  text-transform: uppercase; margin-top: 2px;
}

.src-chip {
  display: flex; align-items: center; gap: 8px;
  padding: 7px 12px; margin: 4px 8px;
  background: rgba(22,163,74,0.07);
  border: 1px solid rgba(74,222,128,0.12);
  border-radius: 10px; cursor: default;
  transition: all 0.3s ease;
  animation: chipIn 0.4s ease both;
}
.src-chip:hover {
  background: rgba(22,163,74,0.15);
  border-color: rgba(74,222,128,0.3);
  transform: translateX(4px);
  box-shadow: 0 0 12px rgba(74,222,128,0.1);
}
@keyframes chipIn {
  from { opacity:0; transform:translateX(-10px); }
  to   { opacity:1; transform:translateX(0); }
}
.src-chip .dot {
  width: 6px; height: 6px; border-radius: 50%;
  background: var(--glow);
  box-shadow: 0 0 6px var(--glow);
  animation: dotBlink 2s ease infinite;
}
@keyframes dotBlink {
  0%,100% { opacity:1; } 50% { opacity:0.3; }
}
.src-chip span { font-size: 0.78rem; color: #86efac; font-weight: 400; }

.welcome-card {
  text-align: center; padding: 50px 24px 40px;
  animation: wElcome 0.8s cubic-bezier(0.22,1,0.36,1) both;
}
@keyframes wElcome {
  from { opacity:0; transform:translateY(30px); }
  to   { opacity:1; transform:translateY(0); }
}
.welcome-icon {
  font-size: 5rem; display: inline-block;
  animation: iconBounce 2.5s ease infinite;
  filter: drop-shadow(0 0 24px rgba(74,222,128,0.5));
}
@keyframes iconBounce {
  0%,100% { transform:translateY(0) rotate(-5deg); }
  50%      { transform:translateY(-14px) rotate(5deg); }
}
.welcome-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: 2.2rem; font-weight: 700; color: #4ade80;
  margin: 16px 0 8px;
}
.welcome-text {
  color: rgba(240,253,244,0.55); font-size: 0.9rem;
  max-width: 480px; margin: 0 auto; line-height: 1.6;
}
.sample-chips { display: flex; justify-content: center; flex-wrap: wrap; gap: 8px; margin-top: 24px; }
.sample-chip {
  background: rgba(22,163,74,0.08); border: 1px solid rgba(74,222,128,0.18);
  border-radius: 24px; padding: 8px 16px; font-size: 0.78rem; color: #86efac;
  animation: chipFloat 3s ease-in-out infinite;
}
.sample-chip:nth-child(2) { animation-delay: 0.5s; }
.sample-chip:nth-child(3) { animation-delay: 1s; }
@keyframes chipFloat {
  0%,100% { transform:translateY(0); }
  50%      { transform:translateY(-5px); }
}

[data-testid="stChatMessage"] {
  background: var(--card) !important;
  border: 1px solid rgba(74,222,128,0.12) !important;
  border-radius: 18px !important;
  padding: 18px 20px !important;
  margin: 10px 0 !important;
  backdrop-filter: blur(16px) !important;
  box-shadow: 0 4px 30px rgba(0,0,0,0.4), inset 0 1px 0 rgba(74,222,128,0.06) !important;
  animation: msgIn 0.5s cubic-bezier(0.22,1,0.36,1) both !important;
  position: relative !important; z-index: 1 !important;
  transition: box-shadow 0.3s ease, border-color 0.3s ease !important;
}
[data-testid="stChatMessage"]:hover {
  border-color: rgba(74,222,128,0.28) !important;
  box-shadow: 0 8px 40px rgba(74,222,128,0.1), 0 2px 0 rgba(74,222,128,0.15) inset !important;
}
@keyframes msgIn {
  from { opacity:0; transform:translateY(20px) scale(0.97); }
  to   { opacity:1; transform:translateY(0) scale(1); }
}

[data-testid="stChatInput"] { background: transparent !important; }
[data-testid="stChatInput"] textarea {
  background: rgba(6,18,9,0.9) !important;
  border: 1.5px solid rgba(74,222,128,0.2) !important;
  border-radius: 16px !important;
  color: var(--text) !important;
  font-family: 'Outfit', sans-serif !important;
  font-size: 0.95rem !important;
  padding: 14px 18px !important;
  transition: all 0.3s ease !important;
}
[data-testid="stChatInput"] textarea:focus {
  border-color: var(--glow) !important;
  box-shadow: 0 0 0 3px rgba(74,222,128,0.12), 0 0 25px rgba(74,222,128,0.08) !important;
}

.stButton > button {
  background: linear-gradient(135deg, #166534 0%, #15803d 100%) !important;
  color: white !important; border: none !important;
  border-radius: 12px !important;
  font-family: 'Outfit', sans-serif !important; font-weight: 500 !important;
  letter-spacing: 0.5px !important;
  transition: all 0.25s cubic-bezier(0.22,1,0.36,1) !important;
  box-shadow: 0 4px 18px rgba(22,163,74,0.25) !important;
}
.stButton > button:hover {
  transform: translateY(-3px) !important;
  box-shadow: 0 10px 28px rgba(22,163,74,0.38) !important;
  background: linear-gradient(135deg, #15803d 0%, #16a34a 100%) !important;
}
.stButton > button:active { transform: translateY(-1px) !important; }

[data-testid="stSelectbox"] > div > div {
  background: rgba(6,18,9,0.9) !important;
  border: 1px solid rgba(74,222,128,0.2) !important;
  border-radius: 10px !important; color: var(--text) !important;
}
[data-testid="stToggle"] { accent-color: var(--glow) !important; }

[data-testid="stExpander"] {
  background: rgba(6,18,9,0.7) !important;
  border: 1px solid rgba(74,222,128,0.15) !important;
  border-radius: 14px !important;
  backdrop-filter: blur(8px) !important;
}

[data-testid="stSpinner"] > div { border-top-color: var(--glow) !important; }

div[data-testid="stForm"] {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
}
div[data-testid="stForm"] input[type="text"] {
    background: rgba(4,12,6,0.95) !important;
    border: 1.5px solid rgba(74,222,128,0.25) !important;
    border-radius: 14px !important;
    color: #f0fdf4 !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 15px !important;
    padding: 12px 18px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4) !important;
}
div[data-testid="stForm"] input[type="text"]:focus {
    border-color: rgba(74,222,128,0.55) !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4), 0 0 20px rgba(74,222,128,0.1) !important;
    outline: none !important;
}
div[data-testid="stForm"] input[type="text"]::placeholder {
    color: rgba(74,222,128,0.35) !important;
}
div[data-testid="stForm"] button[kind="primaryFormSubmit"],
div[data-testid="stForm"] button[data-testid="baseButton-primaryFormSubmit"] {
    background: linear-gradient(135deg,#166534,#15803d) !important;
    border: none !important;
    border-radius: 14px !important;
    color: white !important;
    font-size: 18px !important;
    height: 48px !important;
    box-shadow: 0 4px 16px rgba(22,163,74,0.3) !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stForm"] button:hover {
    transform: scale(1.05) !important;
    box-shadow: 0 6px 22px rgba(22,163,74,0.5) !important;
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(74,222,128,0.2); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(74,222,128,0.4); }

.sec-label {
  font-size: 0.65rem; letter-spacing: 3px; color: rgba(74,222,128,0.4);
  text-transform: uppercase; font-weight: 500; margin: 16px 8px 6px;
}
.sec-divider {
  height: 1px; margin: 12px 8px;
  background: linear-gradient(90deg, transparent, rgba(74,222,128,0.15), transparent);
}

[data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: 100% !important; }
[data-testid="stMain"] { padding: 0 !important; }
.main .block-container {
  padding-top: 0 !important;
  padding-left: 1rem !important;
  padding-right: 1rem !important;
  max-width: 100% !important;
}
.kisan-header {
  position: relative; width: 100%;
  margin: -1rem -1rem 0 -1rem; padding: 18px 24px 14px;
  background: linear-gradient(180deg, rgba(6,18,9,0.98) 0%, rgba(2,13,6,0.95) 100%);
  border-bottom: 1px solid rgba(74,222,128,0.15);
  box-shadow: 0 4px 30px rgba(0,0,0,0.4); z-index: 100;
}
.kisan-header-inner {
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px; flex-wrap: nowrap;
}
.kisan-title-block { flex-shrink: 0; }
.kisan-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: clamp(1.6rem, 3vw, 2.6rem); font-weight: 800; line-height: 1;
  background: linear-gradient(135deg,#4ade80 0%,#f59e0b 50%,#4ade80 100%);
  background-size: 200% auto;
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  animation: heroShimmer 5s linear infinite; white-space: nowrap;
}
@keyframes heroShimmer {
  from { background-position: 0% center; }
  to   { background-position: 200% center; }
}
.kisan-sub {
  font-size: 0.6rem; letter-spacing: 4px; color: rgba(74,222,128,0.4);
  text-transform: uppercase; margin-top: 2px; font-weight: 300;
}
.kisan-badges {
  display: flex; flex-direction: row; flex-wrap: nowrap; gap: 5px;
  align-items: center; overflow-x: auto; scrollbar-width: none;
  -ms-overflow-style: none; flex: 1; justify-content: flex-end;
}
.kisan-badges::-webkit-scrollbar { display: none; }
.kbadge {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 4px 9px; border-radius: 20px; font-size: 0.68rem;
  background: rgba(22,163,74,0.08); border: 1px solid rgba(74,222,128,0.18);
  color: #86efac; white-space: nowrap; flex-shrink: 0; font-weight: 400;
}
.kbadge-dot {
  width: 5px; height: 5px; border-radius: 50%;
  background: #4ade80; box-shadow: 0 0 5px #4ade80;
  display: inline-block; animation: dotBlink 2s ease infinite;
}
</style>

<!-- Bokeh orbs -->
<div id="orbs"></div>
<script>
(function(){
  const colors = ['rgba(74,222,128,0.3)','rgba(245,158,11,0.2)','rgba(22,163,74,0.25)'];
  for(let i=0;i<12;i++){
    const o = document.createElement('div');
    o.className='orb';
    const s=Math.random()*120+60;
    o.style.cssText=`width:${s}px;height:${s}px;left:${Math.random()*100}%;
      background:${colors[i%colors.length]};
      animation-duration:${Math.random()*25+20}s;
      animation-delay:${Math.random()*25}s;`;
    document.body.appendChild(o);
  }
})();
</script>
""", unsafe_allow_html=True)

os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

# ══════════════════════════════════════════════════════════════════════════════
#  RESOURCES
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_resource
def init_resources():
    emb  = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
    vs   = FAISS.load_local("faiss_index", emb, allow_dangerous_deserialization=True)
    llm  = ChatGroq(model="llama-3.1-8b-instant",    temperature=0.0)
    llmt = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)
    return vs, llm, llmt

vectorstore, llm, llm_translate = init_resources()

# ══════════════════════════════════════════════════════════════════════════════
#  CONFIG
# ══════════════════════════════════════════════════════════════════════════════
LANG_CONFIG = {
    "English":   {"code": "en-IN", "gtts": "en"},
    "Tamil":     {"code": "ta-IN", "gtts": "ta"},
    "Hindi":     {"code": "hi-IN", "gtts": "hi"},
    "Telugu":    {"code": "te-IN", "gtts": "te"},
    "Malayalam": {"code": "ml-IN", "gtts": "ml"},
    "Kannada":   {"code": "kn-IN", "gtts": "kn"},
}

# ── Microsoft Edge Neural TTS — Indian language voices ────────────────────────
# Female (default): clearer diction, better prosody for agricultural terms
EDGE_VOICES_F = {
    "en": "en-IN-NeerjaNeural",   # English India
    "hi": "hi-IN-SwaraNeural",    # Hindi
    "ta": "ta-IN-PallaviNeural",  # Tamil
    "te": "te-IN-ShrutiNeural",   # Telugu
    "ml": "ml-IN-SobhanaNeural",  # Malayalam
    "kn": "kn-IN-SapnaNeural",    # Kannada
}
EDGE_VOICES_M = {
    "en": "en-IN-PrabhatNeural",
    "hi": "hi-IN-MadhurNeural",
    "ta": "ta-IN-ValluvarNeural",
    "te": "te-IN-MohanNeural",
    "ml": "ml-IN-MidhunNeural",
    "kn": "kn-IN-GaganNeural",
}

CITY_TO_STATE = {
    "chennai":"Tamil Nadu","coimbatore":"Tamil Nadu","madurai":"Tamil Nadu",
    "salem":"Tamil Nadu","trichy":"Tamil Nadu","vellore":"Tamil Nadu",
    "tiruchirappalli":"Tamil Nadu","tirunelveli":"Tamil Nadu","erode":"Tamil Nadu",
    "thanjavur":"Tamil Nadu","dindigul":"Tamil Nadu","tiruppur":"Tamil Nadu",
    "bengaluru":"Karnataka","bangalore":"Karnataka","mysuru":"Karnataka",
    "mysore":"Karnataka","hubli":"Karnataka","mangaluru":"Karnataka",
    "idukki":"Kerala","kochi":"Kerala","thiruvananthapuram":"Kerala",
    "kozhikode":"Kerala","thrissur":"Kerala","kollam":"Kerala",
    "palakkad":"Kerala","alappuzha":"Kerala","kannur":"Kerala",
    "malappuram":"Kerala","wayanad":"Kerala",
    "hyderabad":"Telangana","warangal":"Telangana",
    "visakhapatnam":"Andhra Pradesh","vijayawada":"Andhra Pradesh","guntur":"Andhra Pradesh",
    "mumbai":"Maharashtra","pune":"Maharashtra","nagpur":"Maharashtra","nashik":"Maharashtra",
    "delhi":"Delhi","new delhi":"Delhi",
    "kolkata":"West Bengal","siliguri":"West Bengal",
    "ahmedabad":"Gujarat","surat":"Gujarat","vadodara":"Gujarat",
    "jaipur":"Rajasthan","jodhpur":"Rajasthan","udaipur":"Rajasthan",
    "lucknow":"Uttar Pradesh","kanpur":"Uttar Pradesh","agra":"Uttar Pradesh","varanasi":"Uttar Pradesh",
    "bhopal":"Madhya Pradesh","indore":"Madhya Pradesh",
    "patna":"Bihar","chandigarh":"Punjab","amritsar":"Punjab","ludhiana":"Punjab",
    "gurugram":"Haryana","faridabad":"Haryana",
    "bhubaneswar":"Odisha","guwahati":"Assam",
    "shimla":"Himachal Pradesh","dehradun":"Uttarakhand",
}

# ── FIX #1: Static lat/lon lookup — avoids blocking Phase 2 on weather response
CITY_LATLON = {
    "chennai": (13.0827, 80.2707), "coimbatore": (11.0168, 76.9558),
    "madurai": (9.9252, 78.1198),  "salem": (11.6643, 78.1460),
    "trichy": (10.7905, 78.7047),  "vellore": (12.9165, 79.1325),
    "tiruchirappalli": (10.7905, 78.7047), "tirunelveli": (8.7139, 77.7567),
    "erode": (11.3410, 77.7172),   "thanjavur": (10.7870, 79.1378),
    "dindigul": (10.3624, 77.9695),"tiruppur": (11.1085, 77.3411),
    "bengaluru": (12.9716, 77.5946),"bangalore": (12.9716, 77.5946),
    "mysuru": (12.2958, 76.6394),  "mysore": (12.2958, 76.6394),
    "hubli": (15.3647, 75.1240),   "mangaluru": (12.9141, 74.8560),
    "idukki": (9.9189, 76.9701),   "kochi": (9.9312, 76.2673),
    "thiruvananthapuram": (8.5241, 76.9366), "kozhikode": (11.2588, 75.7804),
    "thrissur": (10.5276, 76.2144),"kollam": (8.8932, 76.6141),
    "palakkad": (10.7867, 76.6548),"alappuzha": (9.4981, 76.3388),
    "kannur": (11.8745, 75.3704),  "malappuram": (11.0510, 76.0711),
    "wayanad": (11.6854, 76.1320), "hyderabad": (17.3850, 78.4867),
    "warangal": (17.9784, 79.5941),"visakhapatnam": (17.6868, 83.2185),
    "vijayawada": (16.5062, 80.6480),"guntur": (16.3067, 80.4365),
    "mumbai": (19.0760, 72.8777),  "pune": (18.5204, 73.8567),
    "nagpur": (21.1458, 79.0882),  "nashik": (19.9975, 73.7898),
    "delhi": (28.7041, 77.1025),   "new delhi": (28.6139, 77.2090),
    "kolkata": (22.5726, 88.3639), "siliguri": (26.7271, 88.3953),
    "ahmedabad": (23.0225, 72.5714),"surat": (21.1702, 72.8311),
    "vadodara": (22.3072, 73.1812),"jaipur": (26.9124, 75.7873),
    "jodhpur": (26.2389, 73.0243), "udaipur": (24.5854, 73.7125),
    "lucknow": (26.8467, 80.9462), "kanpur": (26.4499, 80.3319),
    "agra": (27.1767, 78.0081),    "varanasi": (25.3176, 82.9739),
    "bhopal": (23.2599, 77.4126),  "indore": (22.7196, 75.8577),
    "patna": (25.5941, 85.1376),   "chandigarh": (30.7333, 76.7794),
    "amritsar": (31.6340, 74.8723),"ludhiana": (30.9010, 75.8573),
    "gurugram": (28.4595, 77.0266),"faridabad": (28.4089, 77.3178),
    "bhubaneswar": (20.2961, 85.8245),"guwahati": (26.1445, 91.7362),
    "shimla": (31.1048, 77.1734),  "dehradun": (30.3165, 78.0322),
}

COMMON_CROPS = [
    "amaranthus","beetroot","bitter_gourd","bottle_gourd","brinjal","broccoli",
    "cabbage","capsicum","carrot","cauliflower","cucumber","drumstick","french_bean",
    "ladies_finger","lettuce","okra","onion","onion_spice","potato","pumpkin",
    "radish","ridge_gourd","snake_gourd","spinach","sweet_potato","tomato","turnip",
    "apple","banana","grapes","guava","lemon","mango","orange","papaya",
    "pineapple","pomegranate",
    "banyard_millet","barley","finger_millet","foxtail_millet","little_millet",
    "maize","pearl_millet","rice","sorghum","wheat",
    "black_gram","chickpea","green_gram","lentil","pigeon_pea","pulses","soybean",
    "cotton","groundnut","jute","mustard","oilseeds","sesame","sugarcane","sunflower","tobacco",
    "black_pepper","cardamom","chilli_dry","cinnamon","clove","coriander","coriander_seed",
    "cumin","fennel","fenugreek","fenugreek_seed","garlic","garlic_spice","ginger","nutmeg",
    "pepper","turmeric",
    "areca","cashew","coconut","coffee","rubber","tea",
]
COMMON_CITIES = list(CITY_TO_STATE.keys())


# ══════════════════════════════════════════════════════════════════════════════
#  FIX #2 — CACHED API WRAPPERS (TTL-based, prevents redundant HTTP calls)
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=300, show_spinner=False)
def _cached_weather(city: str):
    return get_weather_data(city)

@st.cache_data(ttl=600, show_spinner=False)
def _cached_nasa(lat: float, lon: float):
    return get_nasa_data(lat, lon)

@st.cache_data(ttl=600, show_spinner=False)
def _cached_soil(lat: float, lon: float):
    return get_soil_data(lat, lon)

@st.cache_data(ttl=1800, show_spinner=False)
def _cached_price(crop: str, state: str):
    return get_market_price(crop, state=state)

@st.cache_data(ttl=3600, show_spinner=False)
def _cached_pest(crop: str):
    return get_pest_alerts(crop)

@st.cache_data(ttl=3600, show_spinner=False)
def _cached_schemes(crop: str):
    return get_govt_schemes(crop)


# ══════════════════════════════════════════════════════════════════════════════
#  INTENT / CROP / CITY DETECTION
# ══════════════════════════════════════════════════════════════════════════════

def detect_intent(q):
    q = q.lower(); i = set()
    if any(w in q for w in ["weather","spray","rain","wind","cloud","temperature","humid",
                              "sow","plant","time to","climate","season","month","grow",
                              "suitable","condition","forecast"]): i.update(["weather","nasa"])
    if any(w in q for w in ["irrigat","water","drip","how often","frequency","watering"]):
        i.update(["weather","nasa","soil"])
    if any(w in q for w in ["soil","moisture","soil moisture","soil temperature","soil type",
                              "fertil","npk","nitrogen","phosphorus","potassium","nutrient",
                              "manure","compost","fertiliz"]): i.update(["soil","weather","rag"])
    if any(w in q for w in ["pest","insect","disease","fungus","virus","worm","protect",
                              "identify","symptom","solution","control","treatment",
                              "spray","fungicide","pesticide","neem"]): i.update(["pest","rag"])
    if any(w in q for w in ["price","sell","market","mandi","rate","cost","buy","profit"]):
        i.add("price")
    if any(w in q for w in ["scheme","subsid","government","support","loan","insurance",
                              "pm-kisan","help","benefit","yojana"]): i.add("schemes")
    if any(w in q for w in ["full","complete","all","everything","advise","guide",
                              "how to grow","cultivation","tips","suggest"]):
        i.update(["weather","nasa","price","pest","soil","schemes","rag"])
    i.add("rag")
    if not i - {"rag"}: i.update(["weather","nasa"])
    return i


def extract_crop_city(query, history):
    crop="General"; city="Madurai"; q=query.lower()
    for c in COMMON_CROPS:
        if c in q: crop=c.title(); break
    for c in COMMON_CITIES:
        if c in q: city=c.title(); break
    if crop=="General" or city=="Madurai":
        h=" ".join([m.get("content_en", m["content"]).lower() for m in history[-6:]])
        if crop=="General":
            for c in COMMON_CROPS:
                if c in h: crop=c.title(); break
        if city=="Madurai":
            for c in COMMON_CITIES:
                if c in h: city=c.title(); break
    return crop, city


# ══════════════════════════════════════════════════════════════════════════════
#  FIX #1 — PARALLEL DATA FETCH (Phase 1 + Phase 2 merged via cached lat/lon)
# ══════════════════════════════════════════════════════════════════════════════

def fetch_all_data_parallel(intents, city, crop, state, user_query_en):
    results = {
        "weather": None, "nasa": None, "soil": None,
        "price": "Unavailable", "pest": "Unavailable",
        "schemes": "Unavailable", "rag": "Not fetched.", "docs": []
    }

    latlon = CITY_LATLON.get(city.lower()) if city else None

    tasks = {}
    if any(x in intents for x in ["weather", "nasa", "soil"]):
        tasks["weather"] = lambda: _cached_weather(city)

    if latlon:
        lat, lon = latlon
        if "nasa" in intents:
            tasks["nasa"] = lambda lat=lat, lon=lon: _cached_nasa(lat, lon)
        if "soil" in intents:
            tasks["soil"] = lambda lat=lat, lon=lon: _cached_soil(lat, lon)

    if "price"   in intents: tasks["price"]    = lambda: _cached_price(crop, state)
    if "pest"    in intents: tasks["pest"]     = lambda: _cached_pest(crop)
    if "schemes" in intents: tasks["schemes"]  = lambda: _cached_schemes(crop)
    if "rag"     in intents: tasks["rag_docs"] = lambda: vectorstore.similarity_search(
                                                              user_query_en, k=3)

    with ThreadPoolExecutor(max_workers=min(len(tasks), 8)) as ex:
        futs = {ex.submit(fn): label for label, fn in tasks.items()}
        for fut in as_completed(futs, timeout=12):
            label = futs[fut]
            try:    val = fut.result()
            except: val = None
            if label == "rag_docs":
                if val:
                    results["docs"] = val
                    results["rag"]  = "\n\n".join(d.page_content for d in val)
            else:
                if val is not None:
                    results[label] = val

    # Fallback: city not in CITY_LATLON — extract lat/lon from weather response
    if latlon is None and results["weather"]:
        w = results["weather"]
        lat = w.get("lat"); lon = w.get("lon")
        if lat and lon:
            phase2 = {}
            if "nasa" in intents and results["nasa"] is None:
                phase2["nasa"] = lambda: _cached_nasa(lat, lon)
            if "soil" in intents and results["soil"] is None:
                phase2["soil"] = lambda: _cached_soil(lat, lon)
            if phase2:
                with ThreadPoolExecutor(max_workers=2) as ex:
                    futs = {ex.submit(fn): lbl for lbl, fn in phase2.items()}
                    for fut in as_completed(futs, timeout=8):
                        try:    results[futs[fut]] = fut.result()
                        except: pass

    return results


# ══════════════════════════════════════════════════════════════════════════════
#  TTS ENGINE — OPTIMISED LAYERED STACK
#  Priority: edge-tts (neural, fast) → gTTS (fallback) → Web Speech API
#
#  Key optimizations vs original single-call gTTS:
#    A) Sentence-level pipeline: TTS encodes sentence N while LLM streams N+1
#    B) Parallel chunk generation via ThreadPoolExecutor (up to 6 workers)
#    C) Microsoft Neural voices for all 6 Indian languages (2-3× faster, far
#       better quality than gTTS for Tamil, Telugu, Malayalam, Kannada)
#    D) Two-tier disk cache: per-chunk + full-response (repeated phrases = 0 ms)
#    E) Non-English: TTS runs in background thread while text soft-streams
# ══════════════════════════════════════════════════════════════════════════════

_TTS_CACHE_DIR = Path(tempfile.gettempdir()) / "kisan_tts_cache"
_TTS_CACHE_DIR.mkdir(exist_ok=True)

GTTS_LANG_MAP = {"en": "en", "ta": "ta", "hi": "hi", "te": "te", "ml": "ml", "kn": "kn"}

RUPEE_WORD = {
    "ta": "ரூபாய்", "hi": "रुपये", "te": "రూపాయలు",
    "ml": "രൂപ",    "kn": "ರೂಪಾಯಿ", "en": "rupees",
}

_CITATION_RE   = re.compile(r'\[(Weather|NASA|Soil|AgMarkNet|Pest|Schemes|Science|RAG)\]', re.I)
_MARKDOWN_RE   = re.compile(r'[#*_`>~|]')
_WHITESPACE_RE = re.compile(r'\s+')
_JUNK_RE = re.compile(
    r'[^\w\s\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F'
    r'\u0D00-\u0D7F\u0C80-\u0CFF\u0980-\u09FF\u0A80-\u0AFF.,!?:;\'\"\-]'
)
_SENT_RE  = re.compile(r'(?<=[.!?])\s+')
_POINT_RE = re.compile(r'(?=\d+\.\s)')


def _clean_for_tts(text: str, lang_short: str) -> str:
    rupee = RUPEE_WORD.get(lang_short, "rupees")
    t = _CITATION_RE.sub('', text)
    t = _MARKDOWN_RE.sub('', t)
    t = t.replace("₹", f" {rupee} ")
    t = t.replace("–", ", ").replace("—", ", ")
    t = _JUNK_RE.sub(' ', t)
    t = _WHITESPACE_RE.sub(' ', t).strip()
    if len(t) > 1800:
        t = t[:1800].rsplit(' ', 1)[0] + "."
    return t


def _tts_cache_key(text: str, lang_short: str) -> str:
    return hashlib.md5(f"{lang_short}:{text}".encode()).hexdigest()


def _edge_available() -> bool:
    """Check once whether edge-tts is installed."""
    try:
        import edge_tts  # noqa
        return True
    except ImportError:
        return False


def _engine_label() -> str:
    return "edge-tts · Neural" if _edge_available() else "gTTS"


def split_into_tts_chunks(text: str, max_chars: int = 320) -> list[str]:
    """
    Split at numbered-point or sentence boundaries into ≤max_chars chunks.
    Smaller chunks = faster first audio delivery from edge-tts.
    """
    by_points = [s.strip() for s in _POINT_RE.split(text) if s.strip()]
    chunks = []
    for seg in by_points:
        if len(seg) <= max_chars:
            chunks.append(seg)
            continue
        sentences = [s.strip() for s in _SENT_RE.split(seg) if s.strip()]
        cur = ""
        for sent in sentences:
            if len(cur) + len(sent) + 1 <= max_chars:
                cur = (cur + " " + sent).strip()
            else:
                if cur: chunks.append(cur)
                if len(sent) > max_chars:
                    words = sent.split(); line = ""
                    for w in words:
                        if len(line) + len(w) + 1 <= max_chars:
                            line = (line + " " + w).strip()
                        else:
                            if line: chunks.append(line)
                            line = w
                    if line: chunks.append(line)
                else:
                    cur = sent
        if cur: chunks.append(cur)
    return [c for c in chunks if c] or [text]


async def _edge_bytes_async(text: str, voice: str) -> bytes:
    """Async: stream audio bytes for one chunk from Microsoft Neural TTS."""
    import edge_tts
    buf = io.BytesIO()
    async for chunk in edge_tts.Communicate(
            text=text, voice=voice, rate="+0%", pitch="+0Hz").stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    data = buf.getvalue()
    if not data:
        raise ValueError("edge-tts returned empty audio")
    return data


def _edge_chunk_sync(text: str, voice: str) -> bytes:
    """Thread-safe sync wrapper — each call owns its own event loop."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_edge_bytes_async(text, voice))
    finally:
        loop.close()


def _gtts_chunk(text: str, lang_short: str) -> bytes | None:
    """gTTS HTTP fallback for a single chunk."""
    try:
        from gtts import gTTS
        buf = io.BytesIO()
        gTTS(text=text, lang=GTTS_LANG_MAP.get(lang_short, "en"), slow=False).write_to_fp(buf)
        return buf.getvalue()
    except Exception as e:
        print(f"[TTS gTTS] {e}")
        return None


def _encode_one_chunk(chunk: str, voice: str, lang_short: str,
                      cache_path: Path) -> bytes:
    """
    Encode a single sentence chunk.
    Tries edge-tts first, falls back to gTTS per-chunk on failure or absence.
    Writes result to per-chunk disk cache.
    """
    if cache_path.exists():
        return cache_path.read_bytes()
    audio = None
    if _edge_available():
        try:
            audio = _edge_chunk_sync(chunk, voice)
        except Exception as e:
            print(f"[TTS edge] chunk failed: {e}")
    if audio is None:
        audio = _gtts_chunk(chunk, lang_short) or b""
    if audio:
        cache_path.write_bytes(audio)
    return audio


def get_tts_audio_fast(text: str, gtts_lang: str,
                       voice_gender: str = "female") -> bytes | None:
    """
    Full-response TTS with parallel chunking.
      L1: full-response disk cache  (0 ms — instant)
      L2: per-chunk disk cache      (0 ms per cached chunk)
      L3: edge-tts parallel chunks  (~300–800 ms for a full response)
      L4: gTTS per-chunk fallback   (if edge-tts not installed)
    """
    lang_short = gtts_lang
    clean      = _clean_for_tts(text, lang_short)
    if not clean:
        return None

    # L1: full-response cache
    full_key  = _tts_cache_key(clean, lang_short)
    full_path = _TTS_CACHE_DIR / f"{full_key}.mp3"
    if full_path.exists():
        return full_path.read_bytes()

    voice  = (EDGE_VOICES_M if voice_gender == "male" else EDGE_VOICES_F).get(
                lang_short, "en-IN-NeerjaNeural")
    chunks = split_into_tts_chunks(clean)

    # L2: per-chunk cache scan
    chunk_audio: list[bytes | None] = [None] * len(chunks)
    pending = []
    for i, chunk in enumerate(chunks):
        ck = _tts_cache_key(chunk, lang_short)
        cp = _TTS_CACHE_DIR / f"ck_{ck}.mp3"
        if cp.exists():
            chunk_audio[i] = cp.read_bytes()
        else:
            pending.append((i, chunk, cp))

    # L3/L4: generate cache-miss chunks in parallel
    if pending:
        with ThreadPoolExecutor(max_workers=min(len(pending), 6)) as ex:
            futs = {
                ex.submit(_encode_one_chunk, chunk, voice, lang_short, cp): i
                for i, chunk, cp in pending
            }
            for fut in as_completed(futs, timeout=18):
                idx = futs[fut]
                try:
                    chunk_audio[idx] = fut.result()
                except Exception as e:
                    print(f"[TTS] chunk {idx} failed: {e}")
                    chunk_audio[idx] = b""

    assembled = b"".join(b for b in chunk_audio if b)
    if assembled:
        full_path.write_bytes(assembled)
    return assembled or None


# ══════════════════════════════════════════════════════════════════════════════
#  STREAMING TTS PIPELINE (English path)
#  Encodes sentence N while LLM is still streaming sentence N+1.
#  Audio ready within ~200 ms of the last token — no dead gap.
# ══════════════════════════════════════════════════════════════════════════════

def stream_with_tts_pipeline(
    token_stream,
    lang_short: str,
    voice_gender: str = "female"
) -> tuple[str, bytes | None]:
    """
    Producer / Consumer pipeline:
    • Producer  — iterates LLM token stream, detects sentence boundaries,
                  pushes completed sentences to a thread-safe queue.
    • Consumer  — worker thread pops sentences, encodes via edge-tts/gTTS,
                  stores bytes keyed by sentence index.
    Text renders live with a ▌ cursor. After streaming, worker is joined
    and bytes concatenated in order.
    """
    voice = (EDGE_VOICES_M if voice_gender == "male" else EDGE_VOICES_F).get(
                lang_short, "en-IN-NeerjaNeural")

    sent_q: queue.Queue = queue.Queue()
    audio_map: dict     = {}

    def _worker():
        while True:
            item = sent_q.get()
            if item is None:
                sent_q.task_done(); break
            idx, sentence = item
            clean = _clean_for_tts(sentence, lang_short)
            if not clean:
                audio_map[idx] = b""; sent_q.task_done(); continue
            ck = _tts_cache_key(clean, lang_short)
            cp = _TTS_CACHE_DIR / f"ck_{ck}.mp3"
            audio_map[idx] = _encode_one_chunk(clean, voice, lang_short, cp)
            sent_q.task_done()

    worker = threading.Thread(target=_worker, daemon=True)
    worker.start()

    placeholder = st.empty()
    full_text   = ""
    buffer      = ""
    sent_idx    = 0
    MIN_LEN     = 55   # don't push tiny fragments — wait for more tokens

    for token in token_stream:
        full_text += token
        buffer    += token
        placeholder.markdown(full_text + " ▌")   # live typing cursor

        if len(buffer) >= MIN_LEN:
            m  = re.search(r'(?<=[.!?])\s', buffer)
            pm = re.search(r'\n\d+\.\s',    buffer)
            split_pos = None
            if m and pm:  split_pos = min(m.end(), pm.start() + 1)
            elif m:        split_pos = m.end()
            elif pm:       split_pos = pm.start() + 1

            if split_pos:
                sentence = buffer[:split_pos].strip()
                buffer   = buffer[split_pos:]
                if sentence:
                    sent_q.put((sent_idx, sentence))
                    sent_idx += 1

    if buffer.strip():
        sent_q.put((sent_idx, buffer.strip()))
        sent_idx += 1

    placeholder.markdown(full_text)   # final — remove cursor

    sent_q.put(None)
    worker.join(timeout=14)

    assembled = b"".join(audio_map.get(i, b"") for i in range(sent_idx))
    if assembled:
        full_key  = _tts_cache_key(_clean_for_tts(full_text, lang_short), lang_short)
        full_path = _TTS_CACHE_DIR / f"{full_key}.mp3"
        if not full_path.exists():
            full_path.write_bytes(assembled)

    return full_text, assembled or None


# ══════════════════════════════════════════════════════════════════════════════
#  AUDIO PLAYER
# ══════════════════════════════════════════════════════════════════════════════

def speak_text(text: str, lang_code: str, gtts_lang: str = "en",
               autoplay: bool = False, audio_bytes: bytes | None = None):
    """
    PATH A (audio_bytes provided): base64 inline MP3 — best quality, instant load.
    PATH B (no audio_bytes): Web Speech API browser fallback.
    """
    lang_short = lang_code.split("-")[0].lower()
    uid = hashlib.md5(f"{lang_code}:{text[:80]}".encode()).hexdigest()[:10]

    tts_style = """<style>
    .tts-wrap{display:flex;align-items:center;gap:8px;margin:4px 0;font-family:'Outfit',sans-serif;}
    .tts-btn{border:none;border-radius:10px;width:34px;height:34px;font-size:15px;cursor:pointer;
             display:inline-flex;align-items:center;justify-content:center;transition:all 0.2s;}
    .tts-play{background:linear-gradient(135deg,#166534,#15803d);color:#fff;
              box-shadow:0 3px 10px rgba(22,163,74,0.35);}
    .tts-play:hover{transform:scale(1.1);box-shadow:0 5px 16px rgba(22,163,74,0.5);}
    .tts-stop{background:rgba(255,255,255,0.06);color:#9ca3af;
              border:1px solid rgba(255,255,255,0.1);}
    .tts-lbl{color:rgba(74,222,128,0.55);font-size:11px;min-width:120px;}
    </style>"""

    if audio_bytes:
        b64 = base64.b64encode(audio_bytes).decode()
        eng = _engine_label()
        autoplay_js = f"""
          _a_{uid}.play().then(()=>{{
            _l_{uid}.innerText='🔊 Playing...';
          }}).catch(()=>{{
            _l_{uid}.innerText='▶ Click 🔊 to play';
          }});""" if autoplay else ""

        html = f"""{tts_style}
        <div class="tts-wrap">
          <button class="tts-btn tts-play" id="pb_{uid}">&#x1F50A;</button>
          <button class="tts-btn tts-stop" id="sb_{uid}">&#x23F9;</button>
          <span class="tts-lbl" id="lb_{uid}">&#x1F50A; {eng} &middot; {lang_code}</span>
        </div>
        <script>
        (function(){{
          var _a_{uid}=new Audio("data:audio/mpeg;base64,{b64}");
          var _l_{uid}=document.getElementById("lb_{uid}");
          _a_{uid}.onplay  =function(){{_l_{uid}.innerText='🔊 Playing...';}};
          _a_{uid}.onended =function(){{_l_{uid}.innerText='✅ Done';}};
          _a_{uid}.onerror =function(){{_l_{uid}.innerText='❌ Audio error';}};
          _a_{uid}.onpause =function(){{_l_{uid}.innerText='⏸ Paused';}};
          document.getElementById("pb_{uid}").onclick=function(){{
            _a_{uid}.currentTime=0;
            _a_{uid}.play().catch(function(e){{_l_{uid}.innerText='❌ '+e.message;}});
          }};
          document.getElementById("sb_{uid}").onclick=function(){{
            _a_{uid}.pause();_a_{uid}.currentTime=0;_l_{uid}.innerText='⏹ Stopped';
          }};
          {autoplay_js}
        }})();
        </script>"""
    else:
        clean    = _clean_for_tts(text, lang_short)
        clean_js = clean.replace("\\","\\\\").replace("`","'").replace('"','\\"').replace("\n"," ")
        ap_call  = f"_spk_{uid}();" if autoplay else ""

        html = f"""{tts_style}
        <div class="tts-wrap">
          <button class="tts-btn tts-play" id="pb_{uid}">&#x1F50A;</button>
          <button class="tts-btn tts-stop" id="sb_{uid}">&#x23F9;</button>
          <span class="tts-lbl" id="lb_{uid}">&#x23F3; Loading voice...</span>
        </div>
        <script>
        (function(){{
          var TXT="{clean_js}",LANG="{lang_code}",SHORT="{lang_short}";
          var L=document.getElementById("lb_{uid}");
          function _bv(vv){{
            return vv.find(v=>v.lang===LANG)
                  ||vv.find(v=>v.lang.toLowerCase().startsWith(SHORT))
                  ||vv.find(v=>v.lang==="en-IN")||null;
          }}
          _spk_{uid}=function(){{
            if(!window.speechSynthesis){{L.innerText="❌ Not supported";return;}}
            window.speechSynthesis.cancel();
            var u=new SpeechSynthesisUtterance(TXT);
            u.lang=LANG;u.rate=0.82;u.pitch=1.0;
            var v=_bv(window.speechSynthesis.getVoices());
            if(v)u.voice=v;
            u.onstart=()=>L.innerText="🔊 Speaking...";
            u.onend=()=>L.innerText="✅ Done";
            u.onerror=(e)=>L.innerText="❌ "+e.error;
            window.speechSynthesis.speak(u);L.innerText="🔊 Speaking...";
          }};
          function _init(){{
            var vv=window.speechSynthesis.getVoices();
            if(vv.length>0){{
              var b=_bv(vv);
              L.innerText=b?"&#x1F50A; "+b.name.substring(0,22):"&#x26A0; No regional voice";
              {ap_call}
            }}else{{
              window.speechSynthesis.onvoiceschanged=function(){{
                var vv2=window.speechSynthesis.getVoices();
                var b=_bv(vv2);
                L.innerText=b?"&#x1F50A; "+b.name.substring(0,22)
                             :"&#x26A0; No regional voice — install language pack";
                {ap_call}
              }};
            }}
          }}
          document.getElementById("pb_{uid}").onclick=_spk_{uid};
          document.getElementById("sb_{uid}").onclick=function(){{
            window.speechSynthesis.cancel();L.innerText="⏹ Stopped";
          }};
          setTimeout(_init,150);
        }})();
        </script>"""

    st.components.v1.html(html, height=50)


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="sb-logo">
      <div class="leaf">🌾</div>
      <div class="sb-title">KISAN AI</div>
      <div class="sb-sub">Smart Farm Advisor</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sec-label">🌐 Language</div>', unsafe_allow_html=True)
    lang      = st.selectbox("", list(LANG_CONFIG.keys()), label_visibility="collapsed")
    lang_code = LANG_CONFIG[lang]["code"]
    gtts_lang = LANG_CONFIG[lang]["gtts"]
    ls        = lang_code.split("-")[0].lower()

    st.markdown('<div class="sec-divider"></div><div class="sec-label">🎙 Voice</div>',
                unsafe_allow_html=True)
    voice_on     = st.toggle("Voice Input",  value=True)
    tts_on       = st.toggle("Voice Output", value=True)
    voice_gender = st.selectbox("Voice gender", ["female", "male"],
                                label_visibility="visible")

    if tts_on:
        eng   = _engine_label()
        color = "#86efac" if "edge" in eng else "#fcd34d"
        icon  = "✅" if "edge" in eng else "⚡"
        voice_name = (EDGE_VOICES_M if voice_gender == "male" else EDGE_VOICES_F).get(ls, "")
        st.markdown(
            f'<div style="margin:3px 8px 4px;padding:5px 10px;background:rgba(22,163,74,.1);'
            f'border:1px solid rgba(74,222,128,.25);border-radius:8px;font-size:.7rem;'
            f'color:{color};">{icon} {eng} · {voice_name or lang_code}</div>',
            unsafe_allow_html=True)
        if "gTTS" in eng:
            st.markdown(
                '<div style="margin:4px 8px;padding:9px;background:rgba(245,158,11,.07);'
                'border:1px solid rgba(245,158,11,.2);border-radius:10px;font-size:.7rem;'
                'color:rgba(240,253,244,.6);line-height:1.8;">'
                '💡 Install <b style="color:#fbbf24">edge-tts</b> for neural Indian voices:'
                '<br><code style="color:#86efac">pip install edge-tts</code>'
                '</div>',
                unsafe_allow_html=True)

    _NEEDS_INSTALL = {"Tamil":"Tamil","Telugu":"Telugu","Malayalam":"Malayalam","Kannada":"Kannada"}
    if lang in _NEEDS_INSTALL:
        _ln = _NEEDS_INSTALL[lang]
        st.markdown(
            f'<div style="margin:6px 8px;padding:11px;background:rgba(245,158,11,.07);'
            f'border:1px solid rgba(245,158,11,.2);border-radius:10px;">'
            f'<div style="font-size:.67rem;letter-spacing:2px;color:#fcd34d;text-transform:uppercase;'
            f'font-weight:600;margin-bottom:7px;">📥 Install {_ln} voice</div>'
            f'<div style="font-size:.7rem;color:rgba(240,253,244,.5);line-height:1.85;">'
            f'edge-tts ✅ works immediately<br>'
            f'gTTS MP3 ✅ works already<br>'
            f'<b style="color:#fbbf24">Win 11:</b> Settings→Time&amp;Language→Language&amp;Region'
            f'→Add a language→{_ln}→Install<br>'
            f'<b style="color:#fbbf24">Win 10:</b> Settings→Time&amp;Language→Language'
            f'→Add preferred language→{_ln}<br>'
            f'<b style="color:#fbbf24">Then:</b> Restart Chrome'
            f'</div></div>',
            unsafe_allow_html=True)

    st.markdown('<div class="sec-divider"></div><div class="sec-label">📡 Data Sources</div>',
                unsafe_allow_html=True)
    sources_list = [
        ("🌤","Live Weather"),("🛸","NASA Climate"),("🌱","Soil Data"),
        ("📊","Market Prices"),("🐛","Pest Alerts"),("📋","Govt Schemes"),("🧠","AI Knowledge")
    ]
    for i, (icon, name) in enumerate(sources_list):
        st.markdown(
            f'<div class="src-chip" style="animation-delay:{i*0.08}s">'
            f'<div class="dot"></div><span>{icon} {name}</span>'
            f'<span style="margin-left:auto;font-size:0.65rem;color:rgba(74,222,128,0.5);">LIVE</span>'
            f'</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-divider"></div>', unsafe_allow_html=True)
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat = []
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  FIX #3 — ADVISORY ENGINE (returns a streaming generator + docs)
# ══════════════════════════════════════════════════════════════════════════════

def get_fused_advisory(user_query_en, chat_history):
    history_text = "\n".join([
        f"{m['role'].upper()}: {m.get('content_en', m['content'])}"
        for m in chat_history[-6:]
    ]) if chat_history else "None."

    crop, city = extract_crop_city(user_query_en, chat_history)
    state      = CITY_TO_STATE.get(city.lower(), "Unknown") if city else "Unknown"
    city_ref   = f"{city}, {state}" if city else "your region"
    location_line = (
        f"LOCATION: {city}, {state}" if city
        else "LOCATION: Not specified (answer from agronomic knowledge only)"
    )
    intents = detect_intent(user_query_en)

    data    = fetch_all_data_parallel(intents, city, crop, state, user_query_en)
    weather = data["weather"]
    docs    = data["docs"]

    wt = nt = st_ = "Unavailable"
    pt  = data["price"]
    pst = data["pest"]
    sct = data["schemes"]
    rg  = data["rag"]

    if weather:
        wt = (f"{weather['temp']}°C,{weather['desc']},"
              f"Wind:{weather['wind']}km/h,Humidity:{weather['humidity']}%")

    nasa = data["nasa"]
    if nasa:
        nt = (f"NASA POWER 10-day average — "
              f"Rainfall: {nasa['rainfall_mm']} mm/day | "
              f"Solar radiation: {nasa['solar_mj']} MJ/m² (NOT temperature) | "
              f"Relative humidity: {nasa['humidity']}% | "
              f"Air temp range: {nasa['min_temp']}°C min to {nasa['max_temp']}°C max")

    soil = data["soil"]
    if soil:
        st_ = (f"Soil sensor data — "
               f"Surface moisture (0-7cm): {soil['moisture']} m³/m³ "
               f"(dry<0.2, optimal 0.3-0.5, wet>0.6) | "
               f"Deep moisture (7-28cm): {soil['moisture_deep']} m³/m³ | "
               f"Soil temperature: {soil['temp']}°C")

    _no_price = (
        "Unavailable",
        "No price data found for 'General'. Please check your local market.",
        "No location specified — please mention your city for local market prices."
    )
    sources_block = "\n".join(line for line in [
        f"[Weather] {wt}"       if wt  != "Unavailable" else "",
        f"[NASA] {nt}"          if nt  != "Unavailable" else "",
        f"[Soil] {st_}"         if st_ != "Unavailable" else "",
        f"[AgMarkNet] {pt}"     if pt  not in _no_price  else "",
        f"[Pest Alert] {pst}"   if pst != "Unavailable" else "",
        f"[Govt Schemes] {sct}" if sct != "Unavailable" else "",
        f"[Science/RAG] {rg[:500]}" if rg not in ("Unavailable", "Not fetched.") else "",
    ] if line) or "No live API data available. Use agronomic science only."

    available_citations = []
    if wt  != "Unavailable":  available_citations.append("[Weather] = OpenWeatherMap live data")
    if nt  != "Unavailable":  available_citations.append("[NASA]    = NASA POWER climate data")
    if st_ != "Unavailable":  available_citations.append("[Soil]    = Open-Meteo soil sensor data")
    if pt  not in _no_price:  available_citations.append("[AgMarkNet] = mandi price data")
    if pst != "Unavailable":  available_citations.append("[Pest]    = pest alert system data")
    if sct != "Unavailable":  available_citations.append("[Schemes] = government scheme database")
    available_citations.append("[Science] = established agronomic science / research literature")
    if rg not in ("Unavailable", "Not fetched."):
        available_citations.append("[RAG]     = agricultural knowledge base")
    citation_legend = "\n".join(available_citations)

    q_lower = user_query_en.lower()

    if any(w in q_lower for w in ["irrigat","irritat","irrig","how often","drip","flood",
                                   "sprinkler","frequency","watering","how much water",
                                   "water plan","irrigation plan","when to water",
                                   "water my plant","water the plant","should i water","can i water"]):
        primary_topic = "IRRIGATION"
        topic_instruction = """Answer ONLY about irrigation timing and methods for {crop}.
BANNED topics — do NOT mention even once: fertilizers, pests, market prices, schemes, variety selection.
Cover in this order:
- How often to irrigate {crop} (exact days between waterings tied to growth stage)
- How much water per session (litres per plant or mm per hectare)
- Best irrigation method (drip/furrow/sprinkler) for {crop} and why
- Best time of day to irrigate and the reason
- Signs of over-irrigation vs under-irrigation specific to {crop}
- How current soil moisture/weather data changes the recommendation (ONLY if live data is present and relevant)"""

    elif any(w in q_lower for w in ["fertiliz","fertil","npk","nitrogen","phosphorus","potassium","manure","compost","nutrient","urea","dap"]):
        primary_topic = "FERTILIZATION"
        topic_instruction = """Answer ONLY about fertilizers and crop nutrition for {crop}.
BANNED topics — do NOT mention even once: irrigation schedules, pest sprays, market prices, harvesting.
Cover in this order:
- NPK ratio needed at the current growth stage with exact kg/hectare figures
- Specific commercial product names and doses (e.g. Urea 46% at 100 kg/ha as top dress)
- Application method (basal/top-dress/foliar spray) and exact timing in days
- Key micronutrient (zinc, boron, calcium, magnesium) with product name and dose for {crop}
- Visual signs of the most common deficiency in {crop} and how to correct it
- How current soil data changes the fertilizer recommendation (ONLY if soil data is present)"""

    elif any(w in q_lower for w in ["pest","insect","disease","fungus","virus","worm","blight","rot","spot","curl","caterpillar","spray","neem","pesticide"]):
        primary_topic = "PEST & DISEASE MANAGEMENT"
        topic_instruction = """Answer ONLY about pest and disease identification and control for {crop}.
BANNED topics — do NOT mention even once: irrigation, fertilizers, market prices, harvesting advice.
Cover in this order:
- The most likely pest or disease for {crop} at this season given current weather
- Exact pesticide or fungicide name, dose in ml or g per litre of water, and spray volume per acre
- Frequency and total number of sprays (e.g. every 7 days for 3 sprays)
- Pre-harvest interval: days between last spray and harvest
- IPM or organic alternative with dose and frequency
- Which crop stage is most vulnerable and what visual symptom to watch for"""

    elif any(w in q_lower for w in ["price","market","sell","mandi","rate","cost","profit","income","earn"]):
        primary_topic = "MARKET PRICES"
        topic_instruction = """Answer ONLY about market prices and selling strategy for {crop}.
BANNED topics — do NOT mention even once: irrigation, fertilizers, pest sprays, soil health.
Cover in this order:
- Current mandi price from AgMarkNet (if available) or typical seasonal price range in Rs/quintal
- Whether to sell immediately or wait, with reasoning tied to price trend
- Best mandi or market in {state} for {crop} and approximate distance/day
- How grading, cleaning, or packaging improves price (give % or Rs/quintal improvement)
- Optimal maturity stage at harvest to maximise market price"""

    elif any(w in q_lower for w in ["scheme","subsid","government","loan","insurance","pm-kisan","yojana","benefit"]):
        primary_topic = "GOVERNMENT SCHEMES"
        topic_instruction = """Answer ONLY about government financial support for {crop} farmers.
BANNED topics — do NOT mention even once: irrigation, fertilizers, pest sprays, market prices.
Cover in this order:
- Specific central scheme for {crop} (name, benefit amount in Rs)
- How to apply: website URL or district office name
- Subsidy available on seeds, equipment, or inputs for {crop} (give % or Rs value)
- Crop insurance option: scheme name, premium %, and coverage per hectare
- Any state-specific scheme in {state} relevant to {crop}"""

    elif any(w in q_lower for w in ["soil","ph","texture","clay","sandy","loam","organic","drainage"]):
        primary_topic = "SOIL MANAGEMENT"
        topic_instruction = """Answer ONLY about soil preparation and health for {crop}.
BANNED topics — do NOT mention even once: irrigation frequency schedules, pest sprays, market prices.
Cover in this order:
- Ideal soil type and pH range for {crop} with exact numbers
- Current soil moisture and temperature reading and what it means for {crop} (ONLY if soil data is present)
- pH correction: lime dose (kg/ha) if too acidic, or sulfur dose if too alkaline
- Organic matter recommendation: type (FYM/vermicompost), quantity per hectare, and timing
- Soil preparation steps (ploughing depth, bed formation) before planting {crop}"""

    elif any(w in q_lower for w in ["harvest","pick","picking","ripe","ripen","maturity","ready to","when to cut","post-harvest","storage","shelf life","store"]):
        primary_topic = "HARVEST & POST-HARVEST"
        topic_instruction = """Answer ONLY about harvest timing, maturity signs, and post-harvest handling for {crop}.
BANNED topics — do NOT mention even once: fertilizers, irrigation schedules, pest sprays, government schemes.
Cover in this order:
- Exact days to maturity from transplanting/sowing for {crop} (give range, e.g. 70-85 days) [Science]
- Variety-specific maturity difference in days if applicable [Science]
- Visual and physical signs that {crop} is ready to harvest [Science]
- Best time of day to harvest {crop} [Science]
- Post-harvest handling: exact pre-cooling temperature (°C) and time window (hours) [Science]
- Storage: exact temperature (°C), exact humidity (%), and shelf life in days for {crop} [Science]"""

    elif any(w in q_lower for w in ["can i plant","should i plant","good time to plant","is it good",
                                     "is today","good idea to plant","suitable to plant",
                                     "when to plant","when to sow","when to transplant",
                                     "best time to plant","can i sow","should i sow"]):
        primary_topic = "PLANTING SUITABILITY"
        topic_instruction = """Answer ONLY about whether conditions are suitable for planting {crop} right now.
BANNED topics — do NOT mention even once: market prices, government schemes, pest sprays.
Cover in this order:
- Direct yes/no answer: is it a good time to plant {crop} in {city}, and why
- Current temperature and humidity from weather data (ONLY if weather data present)
- Current soil moisture and temperature from soil data (ONLY if soil data present)
- NASA rainfall and solar radiation data (ONLY if NASA data present)
- Recommended variety for this season and location with reason
- Ideal planting date window
- One preparation step to do before planting"""

    elif any(w in q_lower for w in ["rain","rainfall","will it rain","forecast","will there be",
                                     "expect rain","chance of rain","monsoon","drizzle","shower",
                                     "storm","thunderstorm","weather today","weather forecast",
                                     "how is the weather","what is the weather"]):
        primary_topic = "WEATHER & RAINFALL FORECAST"
        topic_instruction = """Answer ONLY about current weather conditions and rainfall outlook for {city}.
BANNED topics — do NOT mention even once: fertilizers, pest sprays, market prices, staking, mulching.
Cover in this order:
- Current temperature and humidity (ONLY if weather data present)
- Current rainfall amount or absence, and NASA-derived rainfall trend (ONLY if NASA data present)
- Wind speed and cloud cover (ONLY if weather data present)
- Whether conditions favour fungal disease risk for {crop} today
- Recommended action for {crop} based on today's weather
- 3-5 day outlook"""

    else:
        primary_topic = "GENERAL FARMING ADVICE"
        hist_lower = history_text.lower()
        not_discussed = [
            t for t in ["variety selection","plant spacing","mulching",
                        "staking and support","harvesting maturity signs",
                        "post-harvest storage","intercropping","weed management"]
            if not any(d in hist_lower for d in [t.split("/")[0], t.split(" ")[0]])
        ]
        next_topic = not_discussed[0] if not_discussed else "seasonal crop management calendar"
        topic_instruction = (
            f"Answer ONLY about {next_topic} for {{crop}}.\n"
            f"BANNED topics — do NOT mention anything not directly related to {next_topic}.\n"
            f"Cover {next_topic} in full practical detail with exact numbers, product names, "
            f"and timings for {city_ref}."
        )

    topic_instruction = topic_instruction.format(
        crop=crop, city=city or "your region", state=state or "India"
    )

    prev_sentences = []
    for m in chat_history[-4:]:
        if m["role"] == "assistant":
            txt = m.get("content_en", m["content"])
            prev_sentences.append(txt[:300])
    already_covered = "\n---\n".join(prev_sentences) if prev_sentences else "Nothing yet."

    prompt = f"""You are a senior Indian agricultural scientist. Answer the farmer's question precisely.

CROP: {crop} | {location_line}
TOPIC: {primary_topic}
QUESTION: {user_query_en}

LIVE DATA:
{sources_block}

CITATIONS (only these are valid — do not invent others):
{citation_legend}

INSTRUCTIONS:
{topic_instruction}

ALREADY TOLD THIS FARMER (do not repeat):
{already_covered[:400]}

FORMAT: Write exactly 8 to 10 numbered points as complete sentences.
Each point MUST end with a citation tag and contain ≥1 hard number.
After the last point add a blank line then:
"💡 Recommendation: [1–2 specific, actionable sentences for this crop and location.]"

STRICT RULES:
1. Every point must be 100% about "{primary_topic}".
2. No fact may appear twice. No vague phrases — follow with a specific threshold.
3. Do NOT invent temperatures or misread NASA solar as temperature.
4. If location is "Not specified", do NOT write any city or state name.
5. Full sentences only. No "I" or "As a"."""

    def _token_stream():
        for chunk in llm.stream(prompt):
            if chunk.content:
                yield chunk.content

    return _token_stream(), docs


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN UI — HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="kisan-header">
  <div class="kisan-header-inner">
    <div class="kisan-title-block">
      <div class="kisan-title">&#x1F33E; Kisan AI</div>
      <div class="kisan-sub">Fused Farm Intelligence Portal</div>
    </div>
    <div class="kisan-badges">
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F324; Weather</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F6F8; NASA</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F331; Soil</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F4CA; Prices</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F41B; Pests</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F4CB; Schemes</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F9E0; RAG</span>
      <span class="kbadge"><span class="kbadge-dot"></span>&#x1F3A4; Voice</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

if "chat"      not in st.session_state: st.session_state.chat      = []
if "tts_cache" not in st.session_state: st.session_state.tts_cache = {}

if not st.session_state.chat:
    st.markdown("""
    <div class="welcome-card" style="position:relative;z-index:1;">
      <div class="welcome-icon">🌾</div>
      <div class="welcome-title">Namaste, Kisan!</div>
      <div class="welcome-text">
        Ask me anything about your crops — prices, weather, soil health,
        pest control, irrigation, or government schemes — in your language!
      </div>
      <div class="sample-chips">
        <span class="sample-chip">💬 "Price of onion in Chennai?"</span>
        <span class="sample-chip">🌧 "Should I irrigate today?"</span>
        <span class="sample-chip">🌱 "Best soil for tomato in Pune?"</span>
      </div>
    </div>""", unsafe_allow_html=True)

_last_asst_idx = max(
    (i for i, m in enumerate(st.session_state.chat) if m["role"] == "assistant"),
    default=-1
)

# Render chat history
for _idx, msg in enumerate(st.session_state.chat):
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and tts_on:
            ck = _tts_cache_key(_clean_for_tts(msg["content"], ls), ls)
            ab = st.session_state.tts_cache.get(ck)
            speak_text(msg["content"], lang_code, gtts_lang,
                       autoplay=(_idx == _last_asst_idx), audio_bytes=ab)

# ── Voice input ────────────────────────────────────────────────────────────────
if voice_on:
    st.components.v1.html(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500&display=swap');
    *{{box-sizing:border-box;margin:0;padding:0;}}
    body{{background:transparent;overflow:hidden;}}
    .vrow{{display:flex;align-items:center;gap:10px;padding:2px 0;}}
    .mb{{background:linear-gradient(135deg,#166534,#15803d);border:none;
        border-radius:12px;width:42px;height:42px;font-size:18px;
        cursor:pointer;color:white;box-shadow:0 3px 14px rgba(22,163,74,0.35);
        transition:all 0.2s ease;}}
    .mb:hover{{transform:scale(1.1);box-shadow:0 5px 20px rgba(22,163,74,0.5);}}
    .mb.rec{{background:linear-gradient(135deg,#dc2626,#b91c1c);
        animation:rp 1s ease infinite;}}
    @keyframes rp{{0%,100%{{box-shadow:0 0 0 0 rgba(220,38,38,0.6);}}
                   50%     {{box-shadow:0 0 0 10px rgba(220,38,38,0);}}}}
    #st{{color:rgba(74,222,128,0.55);font-size:12px;font-family:'Outfit',sans-serif;}}
    </style>
    <div class="vrow">
      <button class="mb" id="mb" onclick="tog()" title="Speak">🎤</button>
      <span id="st">Click 🎤 → speak → text appears in box below → press Send</span>
    </div>
    <script>
    let rec=null,going=false,ft="";
    function tog(){{
      if(!('webkitSpeechRecognition' in window)&&!('SpeechRecognition' in window)){{
        document.getElementById('st').innerText='❌ Use Chrome for voice input';return;}}
      if(going){{rec.stop();return;}}
      const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
      rec=new SR();rec.lang='{lang_code}';rec.continuous=false;rec.interimResults=true;
      rec.onstart=()=>{{going=true;ft='';
        document.getElementById('mb').classList.add('rec');
        document.getElementById('mb').innerText='⏹';
        document.getElementById('st').innerText='🔴 Listening... speak now';}};
      rec.onresult=(e)=>{{
        let interim='';
        for(let i=e.resultIndex;i<e.results.length;i++){{
          if(e.results[i].isFinal)ft+=e.results[i][0].transcript;
          else interim+=e.results[i][0].transcript;}}
        document.getElementById('st').innerText='🔴 Hearing: '+(ft||interim);
        const inputs=window.parent.document.querySelectorAll('input[type=text]');
        inputs.forEach(inp=>{{
          if(inp.placeholder&&inp.placeholder.includes('Type or speak')){{
            const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
            s.call(inp,ft||interim);
            inp.dispatchEvent(new Event('input',{{bubbles:true}}));
          }}}});}};
      rec.onend=()=>{{going=false;
        document.getElementById('mb').classList.remove('rec');
        document.getElementById('mb').innerText='🎤';
        if(ft){{
          const inputs=window.parent.document.querySelectorAll('input[type=text]');
          inputs.forEach(inp=>{{
            if(inp.placeholder&&inp.placeholder.includes('Type or speak')){{
              const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
              s.call(inp,ft);inp.dispatchEvent(new Event('input',{{bubbles:true}}));
            }}}});
          document.getElementById('st').innerText='✅ Text filled below — press Send ➤';
        }}else{{
          document.getElementById('st').innerText='❌ Nothing heard. Try again.';}}}};
      rec.onerror=(e)=>{{going=false;
        document.getElementById('mb').classList.remove('rec');
        document.getElementById('mb').innerText='🎤';
        document.getElementById('st').innerText='❌ Error: '+e.error;}};
      rec.start();
    }}
    </script>
    """, height=52)

# ── Input form ─────────────────────────────────────────────────────────────────
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([10, 1])
    with col1:
        user_input = st.text_input(
            label="query",
            placeholder="Type or speak your question here...",
            label_visibility="collapsed"
        )
    with col2:
        submitted = st.form_submit_button("➤", use_container_width=True)

user_msg = user_input.strip() if submitted and user_input.strip() else ""

# ══════════════════════════════════════════════════════════════════════════════
#  RESPONSE PIPELINE — STREAMING TEXT + OPTIMISED TTS
# ══════════════════════════════════════════════════════════════════════════════

if user_msg:
    st.chat_message("user").write(user_msg)

    if lang == "English":
        # ── ENGLISH PATH ─────────────────────────────────────────────────────
        # Data fetch (cached + parallel) runs inside get_fused_advisory.
        with st.spinner("🌾 Gathering farm intelligence…"):
            query_en = user_msg
            token_stream, docs = get_fused_advisory(query_en, st.session_state.chat)

        with st.chat_message("assistant"):
            if tts_on:
                # stream_with_tts_pipeline: renders text live with ▌ cursor AND
                # encodes each completed sentence via edge-tts/gTTS concurrently.
                # Audio is assembled within ~200 ms of the last token arriving.
                final_ans, tts_audio = stream_with_tts_pipeline(
                    token_stream, ls, voice_gender=voice_gender
                )
                if tts_audio:
                    ck = _tts_cache_key(_clean_for_tts(final_ans, ls), ls)
                    st.session_state.tts_cache[ck] = tts_audio
                speak_text(final_ans, lang_code, gtts_lang,
                           autoplay=True, audio_bytes=tts_audio)
            else:
                # TTS off — plain LLM stream
                final_ans = st.write_stream(token_stream)

            if docs:
                with st.expander("📚 Scientific Sources"):
                    for d in docs:
                        st.caption(d.page_content)

        final_en = final_ans

    else:
        # ── NON-ENGLISH PATH ─────────────────────────────────────────────────
        # Step 1: Translate query to English
        with st.spinner(f"🌐 Translating from {lang}…"):
            query_en = llm_translate.invoke(
                f"Translate this {lang} text to English accurately. "
                f"Return ONLY the translated text. Text: {user_msg}"
            ).content.strip()

        # Step 2: Collect EN advisory (must collect before translation)
        with st.spinner("🌾 Gathering farm intelligence…"):
            token_stream, docs = get_fused_advisory(query_en, st.session_state.chat)
            final_en = "".join(token_stream)

        # Step 3: Translate back to user's language
        with st.spinner(f"🌐 Translating to {lang}…"):
            final_ans = llm_translate.invoke(
                f"Translate to {lang} naturally like a native speaker. "
                f"Keep numbers and ₹ unchanged. No repetition. Max 300 words. "
                f"Return ONLY translation.\n\n{final_en}"
            ).content.strip()

        with st.chat_message("assistant"):
            # TTS starts generating in background thread (parallel chunked)
            # while the translated text soft-streams word-by-word on screen.
            # By the time the last word appears, TTS is already assembled.
            tts_result: dict = {}

            def _bg_tts():
                tts_result["audio"] = get_tts_audio_fast(
                    final_ans, gtts_lang, voice_gender=voice_gender
                )

            tts_thread = None
            if tts_on:
                tts_thread = threading.Thread(target=_bg_tts, daemon=True)
                tts_thread.start()

            # Soft word-by-word stream — user reads while TTS generates
            words    = final_ans.split()
            text_ph  = st.empty()
            shown    = ""
            for i, w in enumerate(words):
                shown += w + (" " if i < len(words) - 1 else "")
                text_ph.markdown(shown + " ▌")
                time.sleep(0.018)   # ~55 words/sec — natural reading pace
            text_ph.markdown(final_ans)   # final clean render

            if tts_on:
                tts_thread.join(timeout=12)
                tts_audio = tts_result.get("audio")
                if tts_audio:
                    ck = _tts_cache_key(_clean_for_tts(final_ans, ls), ls)
                    st.session_state.tts_cache[ck] = tts_audio
                speak_text(final_ans, lang_code, gtts_lang,
                           autoplay=True, audio_bytes=tts_audio)

            if docs:
                with st.expander("📚 Scientific Sources"):
                    for d in docs:
                        st.caption(d.page_content)

    # Append to chat history
    st.session_state.chat.append({
        "role": "user",
        "content": user_msg,
        "content_en": query_en
    })
    st.session_state.chat.append({
        "role": "assistant",
        "content": final_ans,
        "content_en": final_en
    })
    st.rerun()