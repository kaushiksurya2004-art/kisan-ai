import streamlit as st
import os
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

/* ── Hide chrome ── */
#MainMenu, footer, header, [data-testid="stDecoration"],
[data-testid="stStatusWidget"] { display: none !important; }

/* ── Animated mesh background ── */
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

/* ── Floating bokeh orbs ── */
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

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #010a04 0%, #041508 50%, #061a0a 100%) !important;
  border-right: 1px solid rgba(74,222,128,0.12) !important;
  box-shadow: 4px 0 40px rgba(0,0,0,0.6) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] > div { padding-top: 0 !important; }

/* ── Sidebar logo pulse ── */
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

/* ── Source chips ── */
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

/* ── Main title hero ── */
.hero {
  padding: 32px 0 20px; position: relative; z-index: 1;
}
.hero-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: clamp(2.4rem, 6vw, 4.5rem);
  font-weight: 800; line-height: 1.05;
  background: linear-gradient(135deg, #4ade80 0%, #f59e0b 40%, #4ade80 80%);
  background-size: 200% auto;
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  animation: heroShimmer 5s linear infinite;
}
@keyframes heroShimmer {
  from { background-position: 0% center; }
  to   { background-position: 200% center; }
}
.hero-sub {
  font-size: 0.8rem; letter-spacing: 5px; color: rgba(74,222,128,0.45);
  text-transform: uppercase; margin-top: 4px; font-weight: 300;
}
.hero-divider {
  height: 1px; margin: 20px 0;
  background: linear-gradient(90deg, transparent, rgba(74,222,128,0.3), rgba(245,158,11,0.2), transparent);
  animation: divPulse 3s ease infinite;
}
@keyframes divPulse {
  0%,100% { opacity:0.5; } 50% { opacity:1; }
}

/* ── Badge pills ── */
.badge-row { display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0; }
.badge {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 5px 14px; border-radius: 20px; font-size: 0.72rem;
  background: rgba(22,163,74,0.08);
  border: 1px solid rgba(74,222,128,0.2);
  color: #86efac; font-weight: 400;
  animation: badgePop 0.5s cubic-bezier(0.22,1,0.36,1) both;
  transition: all 0.25s ease; cursor: default;
}
.badge:hover {
  background: rgba(22,163,74,0.18);
  border-color: rgba(74,222,128,0.4);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(74,222,128,0.15);
}
@keyframes badgePop {
  from { opacity:0; transform:scale(0.8) translateY(6px); }
  to   { opacity:1; transform:scale(1) translateY(0); }
}

/* ── Welcome card ── */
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

/* ── Chat messages ── */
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

/* ── Typing indicator ── */
.typing-indicator {
  display: flex; gap: 5px; padding: 6px 0; align-items: center;
}
.typing-dot {
  width: 8px; height: 8px; border-radius: 50%; background: var(--glow);
  animation: typingBounce 1.2s ease infinite;
  box-shadow: 0 0 8px var(--glow);
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes typingBounce {
  0%,100% { transform:translateY(0); opacity:0.4; }
  50%      { transform:translateY(-6px); opacity:1; }
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
  background: transparent !important;
}
[data-testid="stChatInput"] textarea {
  background: rgba(6,18,9,0.9) !important;
  border: 1.5px solid rgba(74,222,128,0.2) !important;
  border-radius: 16px !important;
  color: var(--text) !important;
  font-family: 'Outfit', sans-serif !important;
  font-size: 0.95rem !important;
  padding: 14px 18px !important;
  transition: all 0.3s ease !important;
  box-shadow: 0 0 0 0 rgba(74,222,128,0) !important;
}
[data-testid="stChatInput"] textarea:focus {
  border-color: var(--glow) !important;
  box-shadow: 0 0 0 3px rgba(74,222,128,0.12), 0 0 25px rgba(74,222,128,0.08) !important;
}

/* ── Buttons ── */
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

/* ── Select, toggle ── */
[data-testid="stSelectbox"] > div > div {
  background: rgba(6,18,9,0.9) !important;
  border: 1px solid rgba(74,222,128,0.2) !important;
  border-radius: 10px !important; color: var(--text) !important;
}
[data-testid="stToggle"] { accent-color: var(--glow) !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
  background: rgba(6,18,9,0.7) !important;
  border: 1px solid rgba(74,222,128,0.15) !important;
  border-radius: 14px !important;
  backdrop-filter: blur(8px) !important;
}

/* ── Spinner ── */
[data-testid="stSpinner"] > div { border-top-color: var(--glow) !important; }

/* ── Form input styling ── */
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
  background: linear-gradient(135deg, #166534, #15803d);
  color: white; border: none; border-radius: 50%;
  width: 42px; height: 42px; font-size: 17px; cursor: pointer;
  box-shadow: 0 4px 16px rgba(22,163,74,0.3);
  transition: all 0.25s cubic-bezier(0.22,1,0.36,1);
  display: inline-flex; align-items: center; justify-content: center;
}
.vbtn:hover { transform: scale(1.12); box-shadow: 0 8px 24px rgba(22,163,74,0.45); }
.vbtn.rec {
  background: linear-gradient(135deg, #dc2626, #b91c1c);
  animation: recPulse 1s ease infinite;
}
@keyframes recPulse {
  0%,100% { box-shadow: 0 0 0 0 rgba(220,38,38,0.5); }
  50%      { box-shadow: 0 0 0 12px rgba(220,38,38,0); }
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(74,222,128,0.2); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(74,222,128,0.4); }

/* ── Section labels ── */
.sec-label {
  font-size: 0.65rem; letter-spacing: 3px; color: rgba(74,222,128,0.4);
  text-transform: uppercase; font-weight: 500; margin: 16px 8px 6px;
}
.sec-divider {
  height: 1px; margin: 12px 8px;
  background: linear-gradient(90deg, transparent, rgba(74,222,128,0.15), transparent);
}

/* ── FULL WIDTH LAYOUT — remove all streamlit gutters ── */
[data-testid="stMainBlockContainer"] {
  padding: 0 !important;
  max-width: 100% !important;
}
[data-testid="stMain"] {
  padding: 0 !important;
}
[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"]:first-child {
  padding: 0 !important;
}
/* Remove top padding from main content */
.main .block-container {
  padding-top: 0 !important;
  padding-left: 1rem !important;
  padding-right: 1rem !important;
  max-width: 100% !important;
}
/* Full-width top header bar */
.kisan-header {
  position: relative;
  width: 100%;
  margin: -1rem -1rem 0 -1rem;
  padding: 18px 24px 14px;
  background: linear-gradient(180deg, rgba(6,18,9,0.98) 0%, rgba(2,13,6,0.95) 100%);
  border-bottom: 1px solid rgba(74,222,128,0.15);
  box-shadow: 0 4px 30px rgba(0,0,0,0.4);
  z-index: 100;
}
.kisan-header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: nowrap;
}
.kisan-title-block { flex-shrink: 0; }
.kisan-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: clamp(1.6rem, 3vw, 2.6rem);
  font-weight: 800; line-height: 1;
  background: linear-gradient(135deg,#4ade80 0%,#f59e0b 50%,#4ade80 100%);
  background-size: 200% auto;
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  animation: heroShimmer 5s linear infinite;
  white-space: nowrap;
}
.kisan-sub {
  font-size: 0.6rem; letter-spacing: 4px; color: rgba(74,222,128,0.4);
  text-transform: uppercase; margin-top: 2px; font-weight: 300;
}
.kisan-badges {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  gap: 5px;
  align-items: center;
  overflow-x: auto;
  scrollbar-width: none;
  -ms-overflow-style: none;
  flex: 1;
  justify-content: flex-end;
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
  const container = document.getElementById('orbs');
  if(!container) return;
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

# ── Resources ──
@st.cache_resource
def init_resources():
    emb  = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
    vs   = FAISS.load_local("faiss_index", emb, allow_dangerous_deserialization=True)
    llm  = ChatGroq(model="llama-3.1-8b-instant",    temperature=0.0)
    llmt = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)
    return vs, llm, llmt

vectorstore, llm, llm_translate = init_resources()

LANG_CONFIG = {
    "English":   {"code":"en-IN"},
    "Tamil":     {"code":"ta-IN"},
    "Hindi":     {"code":"hi-IN"},
    "Telugu":    {"code":"te-IN"},
    "Malayalam": {"code":"ml-IN"},
    "Kannada":   {"code":"kn-IN"},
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

COMMON_CROPS  = [
    # Vegetables
    "amaranthus","beetroot","bitter_gourd","bottle_gourd","brinjal","broccoli",
    "cabbage","capsicum","carrot","cauliflower","cucumber","drumstick","french_bean",
    "ladies_finger","lettuce","okra","onion","onion_spice","potato","pumpkin",
    "radish","ridge_gourd","snake_gourd","spinach","sweet_potato","tomato","turnip",
    # Fruits
    "apple","banana","grapes","guava","lemon","mango","orange","papaya",
    "pineapple","pomegranate",
    # Cereals & Millets
    "banyard_millet","barley","finger_millet","foxtail_millet","little_millet",
    "maize","pearl_millet","rice","sorghum","wheat",
    # Pulses
    "black_gram","chickpea","green_gram","lentil","pigeon_pea","pulses","soybean",
    # Oilseeds & Fibre
    "cotton","groundnut","jute","mustard","oilseeds","sesame","sugarcane","sunflower","tobacco",
    # Spices
    "black_pepper","cardamom","chilli_dry","cinnamon","clove","coriander","coriander_seed",
    "cumin","fennel","fenugreek","fenugreek_seed","garlic","garlic_spice","ginger","nutmeg",
    "pepper","turmeric",
    # Plantation & Commercial
    "areca","cashew","coconut","coffee","rubber","tea",
]
COMMON_CITIES = list(CITY_TO_STATE.keys())

def detect_intent(q):
    q = q.lower(); i = set()
    # Weather/climate questions
    if any(w in q for w in ["weather","spray","rain","wind","cloud","temperature","humid",
                              "sow","plant","time to","climate","season","month","grow",
                              "suitable","condition","forecast"]): i.update(["weather","nasa"])
    # Irrigation — MUST include soil moisture data to be useful
    if any(w in q for w in ["irrigat","water","drip","how often","frequency","watering"]):
        i.update(["weather","nasa","soil"])
    # Soil/fertilizer questions
    if any(w in q for w in ["soil","moisture","soil moisture","soil temperature","soil type",
                              "fertil","npk","nitrogen","phosphorus","potassium","nutrient",
                              "manure","compost","fertiliz"]): i.update(["soil","weather","rag"])
    # Pest/disease questions
    if any(w in q for w in ["pest","insect","disease","fungus","virus","worm","protect",
                              "identify","symptom","solution","control","treatment",
                              "spray","fungicide","pesticide","neem"]): i.update(["pest","rag"])
    # Price/market questions
    if any(w in q for w in ["price","sell","market","mandi","rate","cost","buy","profit"]):
        i.add("price")
    # Scheme questions
    if any(w in q for w in ["scheme","subsid","government","support","loan","insurance",
                              "pm-kisan","help","benefit","yojana"]): i.add("schemes")
    # Full advice / cultivation guide — fetch everything
    if any(w in q for w in ["full","complete","all","everything","advise","guide",
                              "how to grow","cultivation","tips","suggest"]):
        i.update(["weather","nasa","price","pest","soil","schemes","rag"])
    # Always add RAG for science knowledge
    i.add("rag")
    # Default fallback: at minimum get weather + nasa
    if not i - {"rag"}: i.update(["weather","nasa"])
    return i

def extract_crop_city(query, history):
    crop="General"; city="Madurai"; q=query.lower()
    # First try to find crop and city in the current query
    for c in COMMON_CROPS:
        if c in q: crop=c.title(); break
    for c in COMMON_CITIES:
        if c in q: city=c.title(); break
    # If not found, check recent history (use content_en for English text)
    if crop=="General" or city=="Madurai":
        # Use English content from history for reliable crop/city detection
        h=" ".join([m.get("content_en", m["content"]).lower() for m in history[-6:]])
        if crop=="General":
            for c in COMMON_CROPS:
                if c in h: crop=c.title(); break
        if city=="Madurai":
            for c in COMMON_CITIES:
                if c in h: city=c.title(); break
    return crop, city

def voice_input_component(lang_code):
    lang_display = {
        "en-IN": "English", "ta-IN": "Tamil", "hi-IN": "Hindi",
        "te-IN": "Telugu", "ml-IN": "Malayalam", "kn-IN": "Kannada"
    }.get(lang_code, lang_code)
    html = f"""
    <div style="display:flex;align-items:center;gap:10px;margin:8px 0;">
      <button class="vbtn" id="micBtn" onclick="toggle()" title="Speak in {lang_display}" style="font-size:18px;">&#x1F3A4;</button>
      <span id="st" style="color:#4ade80;font-size:13px;font-family:'Outfit',sans-serif;">Click mic &#x2192; speak in {lang_display}</span>
    </div>
    <div id="tbox" style="display:none;margin-top:10px;">
      <div style="background:rgba(6,18,9,0.95);border:1px solid rgba(74,222,128,0.35);
                  padding:12px 16px;border-radius:14px;color:#f0fdf4;font-size:13px;
                  font-family:'Outfit',sans-serif;box-shadow:0 4px 20px rgba(0,0,0,0.4);">
        &#x1F5E3;&#xFE0F; <span id="tt"></span>
      </div>
      <div style="display:flex;gap:8px;margin-top:8px;">
        <button onclick="submit_()"
          style="background:linear-gradient(135deg,#166534,#15803d);color:white;border:none;
                 padding:8px 20px;border-radius:10px;cursor:pointer;font-size:13px;
                 font-family:'Outfit',sans-serif;box-shadow:0 4px 14px rgba(22,163,74,0.35);
                 transition:all 0.2s ease;">&#x2705; Submit</button>
        <button onclick="clear_()"
          style="background:rgba(255,255,255,0.06);color:#9ca3af;border:1px solid rgba(255,255,255,0.08);
                 padding:8px 20px;border-radius:10px;cursor:pointer;font-size:13px;
                 font-family:'Outfit',sans-serif;">&#x1F5D1; Clear</button>
      </div>
    </div>
    <input type="hidden" id="tout" value="">
    <script>
    let rec=null,recording=false,ft="";
    function toggle(){{
      if(!('webkitSpeechRecognition' in window)&&!('SpeechRecognition' in window)){{
        document.getElementById('st').innerText='Use Chrome/Edge for voice input.';return;}}
      if(recording){{rec.stop();return;}}
      const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
      rec=new SR();
      rec.lang='{lang_code}';
      rec.continuous=false;
      rec.interimResults=true;
      rec.maxAlternatives=1;
      rec.onstart=()=>{{recording=true;ft="";
        document.getElementById('micBtn').classList.add('rec');
        document.getElementById('micBtn').innerHTML='&#x23F9;';
        document.getElementById('st').innerText='Listening in {lang_display}... speak now';
        document.getElementById('tbox').style.display='none';}};
      rec.onresult=(e)=>{{
        let interim='';
        for(let i=e.resultIndex;i<e.results.length;i++){{
          if(e.results[i].isFinal)ft+=e.results[i][0].transcript;
          else interim+=e.results[i][0].transcript;}}
        document.getElementById('st').innerText='Hearing: '+(ft||interim);}};
      rec.onend=()=>{{recording=false;
        document.getElementById('micBtn').classList.remove('rec');
        document.getElementById('micBtn').innerHTML='&#x1F3A4;';
        if(ft){{document.getElementById('tt').innerText=ft;
          document.getElementById('tbox').style.display='block';
          document.getElementById('st').innerText='Review and submit:';
          document.getElementById('tout').value=ft;
          window.parent.postMessage({{type:'streamlit:setComponentValue',value:ft}},'*');
        }}else{{document.getElementById('st').innerText='Nothing heard. Try again in {lang_display}.';}}
      }};
      rec.onerror=(e)=>{{document.getElementById('st').innerText='Error: '+e.error+' — Try in {lang_display}';
        recording=false;document.getElementById('micBtn').classList.remove('rec');
        document.getElementById('micBtn').innerHTML='&#x1F3A4;';}};
      rec.start();
    }}
    function submit_(){{
      const text=document.getElementById('tout').value;
      if(!text)return;
      const inputs=window.parent.document.querySelectorAll('textarea');
      inputs.forEach(inp=>{{
        if(inp.placeholder&&inp.placeholder.includes('Type or use mic')){{
          const s=Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype,'value').set;
          s.call(inp,text);inp.dispatchEvent(new Event('input',{{bubbles:true}}));
          setTimeout(()=>inp.dispatchEvent(new KeyboardEvent('keydown',{{key:'Enter',keyCode:13,bubbles:true}})),100);
        }}}});clear_();
    }}
    function clear_(){{
      document.getElementById('tbox').style.display='none';
      document.getElementById('tout').value='';ft='';
      document.getElementById('st').innerText='Click mic to speak in {lang_display}';}}
    </script>"""
    st.components.v1.html(html, height=165)


@st.cache_data(show_spinner=False)
def _generate_gtts_audio(text, lang_short):
    """Cache gTTS audio by (text, lang) to avoid re-generating on every rerun."""
    import base64, io
    try:
        from gtts import gTTS
        tts_obj = gTTS(text=text, lang=lang_short, slow=False)
        buf = io.BytesIO()
        tts_obj.write_to_fp(buf)
        buf.seek(0)
        return base64.b64encode(buf.read()).decode("utf-8")
    except ImportError:
        return "ERROR:gtts not installed. Run: pip install gtts"
    except Exception as e:
        return f"ERROR:{str(e)}"


def speak_text(text, lang_code):
    """
    Server-side TTS using gTTS → base64 audio embedded in HTML.
    Supports all Indian languages (ta, te, ml, kn, hi, en).
    Requires: pip install gtts  (needs internet to call Google TTS API)
    Falls back to Web Speech API if gTTS is unavailable.
    """
    import re
    lang_short = lang_code.split("-")[0]   # ta, hi, te, ml, kn, en

    # Clean text for TTS: strip source tags, markdown, special chars
    clean_text = re.sub(r'\[.*?\]', '', text)        # remove [Weather], [Soil] etc.
    clean_text = re.sub(r'[#*_`>~|]', '', clean_text)  # remove markdown symbols
    clean_text = clean_text.replace("₹", " rupees ")
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    # Limit length — gTTS splits automatically but keep reasonable
    if len(clean_text) > 1800:
        clean_text = clean_text[:1797] + "."

    audio_b64 = _generate_gtts_audio(clean_text, lang_short)

    # Handle error string returned from cache function
    if audio_b64 and audio_b64.startswith("ERROR:"):
        err_msg = audio_b64[6:]
        audio_b64 = None

    if audio_b64:
        # Embed audio as base64 data URI — no CORS, no CDN, works everywhere
        html = f"""
        <style>
        .tts-row{{display:flex;align-items:center;gap:8px;margin:4px 0;font-family:sans-serif;}}
        .tts-btn{{border:none;border-radius:10px;width:32px;height:32px;font-size:14px;
                  cursor:pointer;display:inline-flex;align-items:center;justify-content:center;
                  transition:all 0.2s;}}
        .tts-play{{background:linear-gradient(135deg,#166534,#15803d);color:#fff;box-shadow:0 3px 10px rgba(22,163,74,0.35);}}
        .tts-stop{{background:rgba(255,255,255,0.07);color:#9ca3af;border:1px solid rgba(255,255,255,0.1);}}
        .tts-lbl{{color:rgba(74,222,128,0.5);font-size:11px;}}
        </style>
        <div class="tts-row">
          <button class="tts-btn tts-play" onclick="playAudio()" title="Play in {lang_code}">&#x1F50A;</button>
          <button class="tts-btn tts-stop" onclick="stopAudio()" title="Stop">&#x23F9;</button>
          <span class="tts-lbl" id="lbl">&#x1F50A; {lang_code} (click to listen)</span>
        </div>
        <script>
        var _aud = null;
        function playAudio(){{
          stopAudio();
          _aud = new Audio("data:audio/mp3;base64,{audio_b64}");
          document.getElementById("lbl").innerText = "Playing ({lang_code})...";
          _aud.onended = function(){{ document.getElementById("lbl").innerText = "Done."; }};
          _aud.onerror = function(){{ document.getElementById("lbl").innerText = "Audio error."; }};
          _aud.play().catch(function(e){{
            document.getElementById("lbl").innerText = "Click play to hear.";
          }});
        }}
        function stopAudio(){{
          if(_aud){{ _aud.pause(); _aud.currentTime=0; _aud=null; }}
          document.getElementById("lbl").innerText = "Stopped.";
        }}
        </script>
        """
    else:
        # Fallback: Web Speech API with JS (works for English/Hindi in Chrome)
        clean_js = (clean_text.replace("\\","").replace("`","'")
                              .replace('"','\"').replace("\n"," "))
        html = f"""
        <style>
        .tts-row{{display:flex;align-items:center;gap:8px;margin:4px 0;font-family:sans-serif;}}
        .tts-btn{{border:none;border-radius:10px;width:32px;height:32px;font-size:14px;
                  cursor:pointer;display:inline-flex;align-items:center;justify-content:center;
                  transition:all 0.2s;}}
        .tts-play{{background:linear-gradient(135deg,#166534,#15803d);color:#fff;box-shadow:0 3px 10px rgba(22,163,74,0.35);}}
        .tts-stop{{background:rgba(255,255,255,0.07);color:#9ca3af;border:1px solid rgba(255,255,255,0.1);}}
        .tts-lbl{{color:rgba(74,222,128,0.5);font-size:11px;}}
        .tts-warn{{color:rgba(245,158,11,0.7);font-size:10px;margin-top:2px;}}
        </style>
        <div class="tts-row">
          <button class="tts-btn tts-play" onclick="doSpeak()" title="Play">&#x1F50A;</button>
          <button class="tts-btn tts-stop" onclick="doStop()" title="Stop">&#x23F9;</button>
          <span class="tts-lbl" id="lbl">&#x1F50A; {lang_code}</span>
        </div>
        <div class="tts-warn">&#x26A0; Install gtts for full {lang_code} support: <code>pip install gtts</code></div>
        <script>
        var TXT = "{clean_js}";
        function doSpeak(){{
          window.speechSynthesis.cancel();
          var u = new SpeechSynthesisUtterance(TXT);
          u.lang = "{lang_code}"; u.rate = 0.85;
          var vl = window.speechSynthesis.getVoices();
          var v = vl.find(function(x){{ return x.lang.startsWith("{lang_short}"); }});
          if(v) u.voice = v;
          u.onstart = function(){{ document.getElementById("lbl").innerText = "Speaking..."; }};
          u.onend   = function(){{ document.getElementById("lbl").innerText = "Done."; }};
          window.speechSynthesis.speak(u);
        }}
        function doStop(){{
          window.speechSynthesis.cancel();
          document.getElementById("lbl").innerText = "Stopped.";
        }}
        </script>
        """

    st.components.v1.html(html, height=52)



# ── SIDEBAR ──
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

    st.markdown('<div class="sec-divider"></div><div class="sec-label">🎙 Voice</div>', unsafe_allow_html=True)
    voice_on = st.toggle("Voice Input",  value=True)
    tts_on   = st.toggle("Voice Output", value=True)

    st.markdown('<div class="sec-divider"></div><div class="sec-label">📡 Data Sources</div>', unsafe_allow_html=True)
    sources = [("🌤","Live Weather"),("🛸","NASA Climate"),("🌱","Soil Data"),
               ("📊","Market Prices"),("🐛","Pest Alerts"),("📋","Govt Schemes"),("🧠","AI Knowledge")]
    for i,(icon,name) in enumerate(sources):
        st.markdown(f"""
        <div class="src-chip" style="animation-delay:{i*0.08}s">
          <div class="dot"></div>
          <span>{icon} {name}</span>
          <span style="margin-left:auto;font-size:0.65rem;color:rgba(74,222,128,0.5);">LIVE</span>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sec-divider"></div>', unsafe_allow_html=True)
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat = []
        st.rerun()

def get_fused_advisory(user_query_en, chat_history):
    history_text = "\n".join([f"{m['role'].upper()}: {m.get('content_en', m['content'])}" for m in chat_history[-6:]]) if chat_history else "None."
    crop, city = extract_crop_city(user_query_en, chat_history)
    state  = CITY_TO_STATE.get(city.lower(), "Unknown") if city else "Unknown"
    city_ref = f"{city}, {state}" if city else "your region"
    location_line = f"LOCATION: {city}, {state}" if city else "LOCATION: Not specified (answer from agronomic knowledge only)"
    intents = detect_intent(user_query_en)

    wt=nt=st_=pt=pst=sct=rg="Unavailable"; docs=[]; rg="Not fetched."
    weather=None
    if "weather" in intents or "nasa" in intents or "soil" in intents:
        weather=get_weather_data(city)
        if weather: wt=f"{weather['temp']}°C,{weather['desc']},Wind:{weather['wind']}km/h,Humidity:{weather['humidity']}%"

    if weather:
        lat,lon=weather.get("lat"),weather.get("lon")
        if "nasa" in intents:
            n=get_nasa_data(lat,lon)
            if n: nt=(f"NASA POWER 10-day average — "
                      f"Rainfall: {n['rainfall_mm']} mm/day | "
                      f"Solar radiation: {n['solar_mj']} MJ/m² (NOT temperature) | "
                      f"Relative humidity: {n['humidity']}% | "
                      f"Air temp range: {n['min_temp']}°C min to {n['max_temp']}°C max")
        if "soil" in intents:
            s=get_soil_data(lat,lon)
            if s: st_=(f"Soil sensor data — "
                       f"Surface moisture (0-7cm): {s['moisture']} m³/m³ (dry<0.2, optimal 0.3-0.5, wet>0.6) | "
                       f"Deep moisture (7-28cm): {s['moisture_deep']} m³/m³ | "
                       f"Soil temperature: {s['temp']}°C")

    if "price"   in intents: pt  = get_market_price(crop, state=state)
    if "pest"    in intents: pst = get_pest_alerts(crop)
    if "schemes" in intents: sct = get_govt_schemes(crop)
    if "rag"     in intents:
        docs = vectorstore.similarity_search(user_query_en, k=3)
        rg   = "\n\n".join([d.page_content for d in docs])

    # Build source citation list for the prompt
    source_list = []
    if wt != "Unavailable":       source_list.append(f"[SOURCE: OpenWeatherMap] {wt}")
    if nt != "Unavailable":       source_list.append(f"[SOURCE: NASA POWER] {nt}")
    if st_ != "Unavailable":      source_list.append(f"[SOURCE: Open-Meteo Soil] {st_}")
    if pt not in ("Unavailable","No price data found for 'General'. Please check your local market."):
                                   source_list.append(f"[SOURCE: AgMarkNet Mandi Prices] {pt}")
    if pst != "Unavailable":      source_list.append(f"[SOURCE: Pest Alert System] {pst}")
    if sct != "Unavailable":      source_list.append(f"[SOURCE: Govt Scheme Database] {sct}")
    if rg not in ("Unavailable","Not fetched."): source_list.append(f"[SOURCE: Agricultural Science RAG] {rg[:400]}")
    sources_block = "\n".join(source_list) if source_list else "No live data available."

    # Only include sources that are RELEVANT to the detected intents
    relevant_sources = []
    if wt != "Unavailable" and any(x in intents for x in ["weather","nasa","soil"]):
        relevant_sources.append(f"[Weather] {wt}")
    if nt != "Unavailable" and "nasa" in intents:
        relevant_sources.append(f"[NASA] {nt}")
    if st_ != "Unavailable" and "soil" in intents:
        relevant_sources.append(f"[Soil] {st_}")
    if pt not in ("Unavailable","No price data found for 'General'. Please check your local market.") and "price" in intents:
        relevant_sources.append(f"[AgMarkNet] {pt}")
    if pst != "Unavailable" and "pest" in intents:
        relevant_sources.append(f"[Pest Alert] {pst}")
    if sct != "Unavailable" and "schemes" in intents:
        relevant_sources.append(f"[Govt Schemes] {sct}")
    if rg not in ("Unavailable","Not fetched."):
        relevant_sources.append(f"[Science/RAG] {rg[:600]}")
    
    sources_block = "\n".join(relevant_sources) if relevant_sources else "No specific data available for this query."
    
    # Identify what the question is actually about
    topic_map = {
        "weather": "weather/climate conditions",
        "nasa": "rainfall and climate data",
        "soil": "soil health and moisture",
        "price": "market prices",
        "pest": "pest and disease management",
        "schemes": "government schemes and subsidies",
        "rag": "agricultural science"
    }
    relevant_topics = [topic_map[i] for i in intents if i in topic_map]
    question_topics = ", ".join(relevant_topics) if relevant_topics else "general farming"

    # ── Determine what topic the question is about ──
    q_lower = user_query_en.lower()
    
    # Detect the PRIMARY topic of this specific question
    if any(w in q_lower for w in ["irrigat","irritat","irrig","how often","drip","flood",
                                        "sprinkler","frequency","watering","how much water",
                                        "water plan","irrigation plan","when to water",
                                        "water my plant","water the plant",
                                        "should i water","can i water"]):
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
Every point MUST end with [Science] or [RAG] — no uncited points allowed.
Cover in this order:
- Exact days to maturity from transplanting/sowing for {crop} (give range, e.g. 70-85 days) [Science]
- Variety-specific maturity difference in days if applicable (early vs late varieties) [Science]
- Visual and physical signs that {crop} is ready to harvest: colour change (specify colour), firmness test (kg pressure or squeeze result), weight range in grams [Science]
- Best time of day to harvest {crop} — use the actual temperature range from live data if present, or state the ideal range from agronomy; do NOT invent a specific hour temperature not in the data [Science]
- Post-harvest handling: exact pre-cooling temperature (°C) and time window (hours), washing method [Science]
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
- Current temperature and humidity from weather data and whether they are within optimal range for {crop} (ONLY if weather data present)
- Current soil moisture and temperature from soil data and whether they support germination (ONLY if soil data present)
- NASA rainfall and solar radiation data and what it means for transplanting success (ONLY if NASA data present)
- Recommended variety for this season and location with reason
- Ideal planting date window: sow within the next X days or wait Y weeks
- One preparation step to do before planting (bed preparation, soil amendment)"""

    elif any(w in q_lower for w in ["rain","rainfall","will it rain","forecast","will there be",
                                      "expect rain","chance of rain","monsoon","drizzle","shower",
                                      "storm","thunderstorm","weather today","weather forecast",
                                      "how is the weather","what is the weather"]):
        primary_topic = "WEATHER & RAINFALL FORECAST"
        topic_instruction = """Answer ONLY about current weather conditions and rainfall outlook for {city}.
BANNED topics — do NOT mention even once: fertilizers, pest sprays, market prices, staking, mulching.
Cover in this order:
- Current temperature and humidity and what they mean for {crop} growth today (ONLY if weather data present)
- Current rainfall amount or absence, and NASA-derived rainfall trend in mm/day (ONLY if NASA data present)
- Wind speed and cloud cover and their effect on {crop} (ONLY if weather data present)
- Whether conditions favour fungal disease risk for {crop} today (temperature + humidity combination)
- Recommended action for {crop} based on today's weather (e.g. delay spray, irrigate, harvest now)
- 3-5 day outlook: what weather pattern to expect and how to prepare"""

    else:
        primary_topic = "GENERAL FARMING ADVICE"
        hist_lower = history_text.lower()
        not_discussed = [t for t in ["variety selection","plant spacing","mulching","staking and support","harvesting maturity signs","post-harvest storage","intercropping","weed management"]
                        if not any(d in hist_lower for d in [t.split("/")[0], t.split(" ")[0]])]
        next_topic = not_discussed[0] if not_discussed else "seasonal crop management calendar"
        topic_instruction = f"""Answer ONLY about {next_topic} for {{crop}}.
BANNED topics — do NOT mention anything not directly related to {next_topic}.
Cover {next_topic} in full practical detail with exact numbers, product names, and timings for {city_ref}."""

    topic_instruction = topic_instruction.format(crop=crop, city=city or "your region", state=state or "India")

    # ── Extract previous answers to avoid repetition ──
    prev_sentences = []
    for m in chat_history[-4:]:
        if m["role"] == "assistant":
            txt = m.get("content_en", m["content"])
            # Extract key facts already mentioned
            import re as _re
            numbers = _re.findall(r'\d+\.?\d*\s*(?:days?|times?|kg|g|ml|L|mm|°C|%|MJ|rupees?|litres?)', txt, _re.IGNORECASE)
            prev_sentences.append(txt[:300])  # first 300 chars of each previous answer
    already_covered = "\n---\n".join(prev_sentences) if prev_sentences else "Nothing yet."



    # Build citation legend — only list sources actually fetched
    available_citations = []
    if wt != "Unavailable":  available_citations.append("[Weather] = OpenWeatherMap live data shown above")
    if nt != "Unavailable":  available_citations.append("[NASA]    = NASA POWER climate data shown above")
    if st_ != "Unavailable": available_citations.append("[Soil]    = Open-Meteo soil sensor data shown above")
    if pt not in ("Unavailable", "No price data found for 'General'. Please check your local market.", f"No location specified — please mention your city for local market prices."):
        available_citations.append("[AgMarkNet] = mandi price data shown above")
    if pst != "Unavailable": available_citations.append("[Pest]    = pest alert system data shown above")
    if sct != "Unavailable": available_citations.append("[Schemes] = government scheme database shown above")
    available_citations.append("[Science] = established agronomic science / research literature")
    if rg not in ("Unavailable", "Not fetched."): available_citations.append("[RAG]     = agricultural knowledge base retrieved above")
    citation_legend = "\n".join(available_citations)

    prompt = f"""You are a senior Indian agricultural scientist. A farmer has asked a specific question. Answer it directly, precisely, and only about the asked topic.

━━━ CONTEXT ━━━
CROP: {crop}
{location_line}
TOPIC YOU MUST ANSWER: {primary_topic}
FARMER'S QUESTION: {user_query_en}

━━━ LIVE DATA — READ CAREFULLY ━━━
{sources_block if sources_block.strip() and sources_block != "No specific data available for this query." else "⚠ No live API data available for this query. Use agronomic science only."}

━━━ CITATION RULES ━━━
You may ONLY use these citation tags. Do not invent other tags:
{citation_legend}
If a data source is NOT listed above, you CANNOT cite it. Citing [AgMarkNet] when no price data was fetched is WRONG.

━━━ WHAT THIS ANSWER MUST COVER ━━━
{topic_instruction}

━━━ WHAT YOU ALREADY TOLD THIS FARMER (DO NOT REPEAT ANY OF THIS) ━━━
{already_covered}

━━━ HOW TO FORMAT YOUR ANSWER ━━━
Write exactly 8 to 10 numbered points as complete sentences.
After the last numbered point, add a blank line then write:
"💡 Recommendation: [1-2 sentences giving a direct, actionable final recommendation summarising the best course of action for this farmer based on everything above.]"
The recommendation must be specific to the crop, location, and live data — not generic.

STRICT RULES — check each rule before writing every single point:
1. TOPIC LOCK: Every point must be 100% about "{primary_topic}". If a point is about fertilizers, pests, or variety selection and the topic is not those things — DELETE it.
2. CITATION MANDATORY: Every numbered point MUST end with a citation tag in square brackets. No exceptions. Use only tags from the CITATION RULES above. Points without a citation are wrong.
3. NO INTERNAL REPETITION: If a fact already appeared in an earlier point of THIS answer, skip it entirely and write a fresh point on a different sub-topic.
4. NUMBERS REQUIRED: Every point must have at least one hard number. "Gently", "slightly", "moderate", "adequate", "sufficient" without a number are INVALID.
5. NO INVENTED TEMPERATURES: The live data shows a temperature RANGE (min/max). You may state this range. You may NOT invent a specific time-of-day temperature (e.g., "morning temperature is 18°C") unless that exact figure appears in the live data above.
6. NO DATA MISREADING: NASA solar radiation (MJ/m²) is NOT a temperature. Soil moisture (m³/m³) is NOT a percentage humidity. Do not misread units.
7. LOCATION HONEST: If location is "Not specified" in context above, do NOT write any city name or state name.
8. NO VAGUENESS: "monitor regularly", "handle gently", "water as needed", "take necessary action" must each be followed by a specific number or threshold. If you cannot give a number, rephrase so you do.
9. SENTENCE STYLE: Full sentences only. No "I" or "As a". No bullet sub-fragments within a numbered point."""


    return llm.invoke(prompt).content.strip(), docs

# ── MAIN UI — Full-width header bar ──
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


if "chat" not in st.session_state:
    st.session_state.chat = []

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

for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and tts_on:
            speak_text(msg["content"], lang_code)

# ── INPUT: st.form (reliable) + voice capture via URL params ──
if "voice_query" not in st.session_state:
    st.session_state.voice_query = ""
if "submit_query" not in st.session_state:
    st.session_state.submit_query = ""

mic_lang = lang_code  # ✅ must be defined before f-string below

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
      rec=new SR();rec.lang='{mic_lang}';rec.continuous=false;rec.interimResults=true;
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
        // Fill the Streamlit text_input in parent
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
          // Fill input box with final transcript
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

# ── Simple reliable form with text input + send button ──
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

if user_msg:
    st.chat_message("user").write(user_msg)
    with st.spinner("🌾 Consulting farm intelligence..."):
        if lang == "English":
            query_en = user_msg
        else:
            query_en = llm_translate.invoke(
                f"Translate this {lang} text to English accurately. "
                f"Return ONLY the translated text. Text: {user_msg}"
            ).content.strip()

        final_en, docs = get_fused_advisory(query_en, st.session_state.chat)

        if lang == "English":
            final_ans = final_en
        else:
            final_ans = llm_translate.invoke(
                f"Translate to {lang} naturally like a native speaker. "
                f"Keep numbers and ₹ unchanged. No repetition. Max 300 words. "
                f"Return ONLY translation.\n\n{final_en}"
            ).content.strip()

    with st.chat_message("assistant"):
        st.write(final_ans)
        if tts_on:
            speak_text(final_ans, lang_code)
        if docs:
            with st.expander("📚 Scientific Sources"):
                for d in docs:
                    st.caption(d.page_content)

    st.session_state.chat.append({"role": "user",      "content": user_msg,   "content_en": query_en})
    st.session_state.chat.append({"role": "assistant", "content": final_ans,  "content_en": final_en})
    st.rerun()