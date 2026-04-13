import requests
import streamlit as st
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# =============================
# WEATHER
# =============================
def get_weather_data(city):
    api_key = st.secrets["WEATHER_API_KEY"]
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            res = response.json()
            return {
                "temp": res['main']['temp'],
                "desc": res['weather'][0]['description'],
                "wind": res['wind']['speed'],
                "humidity": res['main']['humidity'],
                "lat": res['coord']['lat'],
                "lon": res['coord']['lon']
            }
    except Exception as e:
        print(f"Weather Error: {e}")
    return None


# =============================
# AGMARKNET MARKET PRICE
# =============================
def get_market_price(commodity, state="Tamil Nadu"):
    api_key = st.secrets["AGMARKNET_API_KEY"]
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(total=2, backoff_factor=2)))

    name_map = {
        "onion":          ["Onion", "Big Onion", "Small Onion"],
        "onion_spice":    ["Small Onion", "Onion(Bulb)"],
        "tomato":         ["Tomato", "Tomato(Hybrid)"],
        "potato":         ["Potato", "Potato(Deshi)"],
        "rice":           ["Rice", "Rice (Common)", "Paddy(Deshaj)"],
        "banana":         ["Banana", "Banana(Robusta)", "Banana(Poovan)"],
        "chilli":         ["Green Chilli", "Chilli"],
        "chilli_dry":     ["Chilli Dry", "Dry Chilly"],
        "garlic":         ["Garlic", "Garlic(Wet)"],
        "garlic_spice":   ["Garlic", "Garlic(Wet)"],
        "mango":          ["Mango", "Mango (Totapuri)"],
        "wheat":          ["Wheat", "Wheat(Dara)"],
        "maize":          ["Maize"],
        "sugarcane":      ["Sugarcane"],
        "cotton":         ["Cotton", "Cotton(Unginned)"],
        "groundnut":      ["Groundnut", "Groundnut (with shell)"],
        "turmeric":       ["Turmeric", "Turmeric(Dry)"],
        "ginger":         ["Ginger(Dry)", "Ginger(Green)"],
        "brinjal":        ["Brinjal"],
        "capsicum":       ["Capsicum"],
        "cabbage":        ["Cabbage"],
        "cauliflower":    ["Cauliflower"],
        "carrot":         ["Carrot"],
        "cucumber":       ["Cucumber"],
        "pumpkin":        ["Pumpkin"],
        "papaya":         ["Papaya"],
        "guava":          ["Guava"],
        "pomegranate":    ["Pomegranate"],
        "lemon":          ["Lemon", "Lime"],
        "orange":         ["Orange", "Sweet Orange"],
        "pineapple":      ["Pineapple"],
        "grapes":         ["Grapes", "Grapes(Black)"],
        "apple":          ["Apple"],
        "radish":         ["Radish"],
        "spinach":        ["Spinach"],
        "okra":           ["Bhindi(Ladies Finger)", "Ladies Finger"],
        "ladies_finger":  ["Bhindi(Ladies Finger)", "Ladies Finger"],
        "drumstick":      ["Drumstick"],
        "bitter_gourd":   ["Bitter Gourd"],
        "bottle_gourd":   ["Bottle Gourd"],
        "ridge_gourd":    ["Ridge Gourd"],
        "snake_gourd":    ["Snake Gourd"],
        "sweet_potato":   ["Sweet Potato"],
        "soybean":        ["Soyabean"],
        "lentil":         ["Lentil", "Masoor(Whole)"],
        "chickpea":       ["Chick Pea", "Gram(Whole)"],
        "black_gram":     ["Black Gram (Whole)", "Urad Dal"],
        "pigeon_pea":     ["Arhar (Tur/Red Gram)(Whole)"],
        "green_gram":     ["Green Gram(Whole)", "Moong Dal"],
        "french_bean":    ["French Beans"],
        "pearl_millet":   ["Bajra(Pearl Millet/Cumbu)"],
        "sorghum":        ["Jowar(Sorghum)"],
        "barley":         ["Barley"],
        "mustard":        ["Mustard"],
        "sesame":         ["Sesamum(Sesame/Til)"],
        "sunflower":      ["Sunflower Seed"],
        "coriander":      ["Coriander(Leaves)"],
        "coriander_seed": ["Coriander Seed"],
        "cumin":          ["Cumin Seed (Jeera)"],
        "fennel":         ["Fennel Seed"],
        "fenugreek":      ["Methi(Fenugreek Leaves)"],
        "fenugreek_seed": ["Fenugreek Seed"],
        "cardamom":       ["Cardamom"],
        "pepper":         ["Black Pepper"],
        "cinnamon":       ["Cinnamon"],
        "clove":          ["Cloves"],
        "nutmeg":         ["Nutmeg"],
        "coconut":        ["Coconut", "Coconut(Dry)"],
        "rubber":         ["Rubber"],
        "tobacco":        ["Tobacco"],
        "jute":           ["Jute"],
        "amaranthus":     ["Amaranthus"],
        "lettuce":        ["Lettuce"],
        "beetroot":       ["Beetroot"],
        "turnip":         ["Turnip"],
        "pulses":         ["Pulses"],
        "oilseeds":       ["Oilseeds"],
        "lemon":          ["Lemon"],
        "areca":          ["Arecanut"],
        "cashew":         ["Cashew Nut"],
        "coffee":         ["Coffee"],
        "tea":            ["Tea"],
    }
    variants = name_map.get(commodity.lower().strip(), [commodity.title()])
    resource_ids = [
        "35985678-0d79-46b4-9ed6-6f13308a1d24",
        "9ef84268-d588-465a-a308-a864a43d0070",
    ]
    for resource_id in resource_ids:
        url = f"https://api.data.gov.in/resource/{resource_id}"
        for variant in variants:
            records = _agmark_fetch(session, url, api_key, variant, state, 5)
            if records:
                return _agmark_format(records[:3], "Live price")
            records = _agmark_fetch(session, url, api_key, variant, state, 100)
            if records:
                return _agmark_format(_sort_by_date(records)[:3], f"Last recorded in {state}")
            records = _agmark_fetch(session, url, api_key, variant, None, 100)
            if records:
                return _agmark_format(_sort_by_date(records)[:3], "Last recorded All India")
    return f"No price data found for '{commodity}'. Please check your local market."


def _agmark_fetch(session, url, api_key, commodity, state=None, limit=5):
    params = {"api-key": api_key, "format": "json", "filters[Commodity]": commodity, "limit": limit}
    if state:
        params["filters[State]"] = state
    try:
        r = session.get(url, params=params, timeout=60, verify=False)
        if r.status_code == 200:
            records = r.json().get("records", [])
            return records if records else None
    except Exception as e:
        print(f"AgMarkNet fetch error: {e}")
    return None


def _sort_by_date(records):
    return sorted(records, key=lambda x: x.get("Arrival_Date", x.get("arrival_date", "")), reverse=True)


def _agmark_format(records, label):
    lines = []
    for r in records:
        lines.append(
            f"[{label}] {r.get('Commodity','')} at "
            f"{r.get('Market','Local Mandi')}, "
            f"{r.get('District','')}, {r.get('State','')} "
            f"(Date: {r.get('Arrival_Date','')}): "
            f"Min Rs.{r.get('Min_Price','N/A')} | "
            f"Max Rs.{r.get('Max_Price','N/A')} | "
            f"Modal Rs.{r.get('Modal_Price','N/A')} per quintal."
        )
    return "\n".join(lines)


# =============================
# NASA POWER
# =============================
def get_nasa_data(lat, lon):
    from datetime import datetime, timedelta
    end   = datetime.now().strftime("%Y%m%d")
    start = (datetime.now() - timedelta(days=7)).strftime("%Y%m%d")
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        "parameters": "PRECTOTCORR,ALLSKY_SFC_SW_DWN,RH2M,T2M_MAX,T2M_MIN",
        "community": "AG", "longitude": lon, "latitude": lat,
        "start": start, "end": end, "format": "JSON"
    }
    try:
        r = requests.get(url, params=params, timeout=20)
        if r.status_code == 200:
            data = r.json()["properties"]["parameter"]
            def safe_avg(values):
                valid = [v for v in values.values() if v is not None and v > -100]
                return round(sum(valid)/len(valid), 2) if valid else 0
            return {
                "rainfall_mm": safe_avg(data["PRECTOTCORR"]),
                "solar_mj":    safe_avg(data["ALLSKY_SFC_SW_DWN"]),
                "humidity":    safe_avg(data["RH2M"]),
                "max_temp":    safe_avg(data["T2M_MAX"]),
                "min_temp":    safe_avg(data["T2M_MIN"]),
            }
    except Exception as e:
        print(f"NASA POWER Error: {e}")
    return None


# =============================
# SOIL DATA
# =============================
def get_soil_data(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat, "longitude": lon,
        "hourly": "soil_moisture_0_to_1cm,soil_moisture_1_to_3cm,soil_temperature_0cm,soil_temperature_6cm",
        "forecast_days": 1
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            h = r.json()["hourly"]
            return {
                "moisture":      round(h["soil_moisture_0_to_1cm"][12], 3),
                "moisture_deep": round(h["soil_moisture_1_to_3cm"][12], 3),
                "temp":          round(h["soil_temperature_0cm"][12], 1),
                "temp_deep":     round(h["soil_temperature_6cm"][12], 1),
                "soil_type":     "N/A"
            }
    except Exception as e:
        print(f"Soil Error: {e}")
    return None


# =============================
# PEST & DISEASE ALERTS — ALL 78 CROPS
# =============================
def get_pest_alerts(crop=None):
    try:
        r = requests.get(
            "https://empres-i.apps.fao.org/api/observations",
            params={"countryname": "India", "limit": 5}, timeout=10
        )
        if r.status_code == 200:
            alerts = r.json().get("observation", [])
            if alerts:
                return "\n".join([
                    f"WARNING: {a.get('disease','Unknown')} in {a.get('region','Unknown')} on {a.get('reportingDate','N/A')}"
                    for a in alerts[:3]
                ])
    except Exception as e:
        print(f"Pest Alert Error: {e}")

    PESTS = {
        # ── Vegetables ──
        "amaranthus":      "Leaf Webber: spray Chlorpyrifos 2ml/L. Flea Beetle: dust Carbaryl 10%. Damping Off seedlings: drench Captan 2g/L.",
        "beetroot":        "Cercospora Leaf Spot: spray Mancozeb 2g/L every 10 days. Aphids: apply Dimethoate 2ml/L. Damping Off: drench Thiram 3g/L at nursery.",
        "bitter_gourd":    "Fruit Fly (Bactrocera cucurbitae): use protein bait + Malathion 2ml/L traps. Mosaic Virus via aphids: control with Imidacloprid 0.3ml/L. Downy Mildew: spray Metalaxyl 2g/L.",
        "bottle_gourd":    "Fruit Fly: install cue-lure traps at field boundary. Powdery Mildew: spray Wettable Sulphur 2g/L. Mosaic Virus: remove infected plants, control aphid vector with Imidacloprid.",
        "brinjal":         "Shoot and Fruit Borer (Leucinodes orbonalis): install pheromone traps + spray Spinosad 0.5ml/L. Little Leaf Phytoplasma: rogue infected plants immediately. Red Spider Mite: spray Dicofol 2ml/L in dry weather.",
        "cabbage":         "Diamond Back Moth: spray Bacillus thuringiensis (Bt) 1g/L. Black Rot (Xanthomonas): copper-based bactericide. Cabbage Looper: apply NSKE 5%. Aphids: Dimethoate 2ml/L.",
        "capsicum":        "Thrips transmitting TSWV virus: spray Spinosad 0.5ml/L + yellow sticky traps. Anthracnose: apply Carbendazim 0.5g/L. Bacterial Wilt: soil drench Streptomycin 0.5g/L.",
        "carrot":          "Alternaria Leaf Blight: spray Iprodione 1.5g/L. Cavity Spot (Pythium): improve drainage + Metalaxyl drench. Carrot Fly: use yellow sticky traps at field edge.",
        "cauliflower":     "Downy Mildew: spray Metalaxyl 2g/L. Aphids: apply Dimethoate 2ml/L. Diamond Back Moth: use Bt spray (Bacillus thuringiensis) 1g/L.",
        "cucumber":        "Downy Mildew: spray Cymoxanil + Mancozeb 3g/L. Fruit Fly (Bactrocera): use methyl eugenol traps. Powdery Mildew: apply Carbendazim 0.5g/L.",
        "drumstick":       "Bud Worm: spray Carbaryl 2g/L. Bark-eating Caterpillar: apply Chlorpyrifos paste on stem. Leaf Curl Mite in dry weather: spray Dicofol 2ml/L.",
        "ladies_finger":   "Yellow Vein Mosaic Virus via whitefly: apply Imidacloprid 0.3ml/L, use resistant varieties. Shoot and Fruit Borer: pheromone traps + Spinosad 0.5ml/L. Jassid: spray Profenophos 2ml/L.",
        "lettuce":         "Downy Mildew: spray Mancozeb 2g/L. Aphids: apply Imidacloprid 0.3ml/L. Grey Mould (Botrytis): avoid overhead irrigation, apply Iprodione 1g/L.",
        "okra":            "Yellow Vein Mosaic Virus via whitefly: Imidacloprid 0.3ml/L, use resistant varieties (Arka Anamika). Shoot and Fruit Borer: Spinosad 0.5ml/L. Jassids: Dimethoate 2ml/L.",
        "onion":           "Thrips (Thrips tabaci): spray Spinosad 0.5ml/L or Profenophos 2ml/L. Purple Blotch fungus: apply Mancozeb 2g/L at 10-day intervals. Basal rot (Fusarium): drench Carbendazim 1g/L at planting.",
        "onion_spice":     "Thrips: spray Profenophos 2ml/L. Purple Blotch: Mancozeb 2g/L. White Rot (Sclerotium): soil drench Carbendazim 1g/L.",
        "potato":          "Late Blight (Phytophthora infestans): spray Metalaxyl-M 2g/L every 7 days. Aphids transmitting PVY virus: Thiamethoxam 0.2g/L. Potato Tuber Moth: pheromone traps in storage.",
        "pumpkin":         "Fruit Fly: yellow sticky traps + Malathion bait spray. Powdery Mildew: Wettable Sulphur 3g/L. Red Pumpkin Beetle: dust Carbaryl 10% or spray Chlorpyrifos 2ml/L.",
        "radish":          "Alternaria Leaf Spot: spray Mancozeb 2g/L. Aphids: apply Thiamethoxam 0.2g/L. Downy Mildew: use Metalaxyl 2g/L.",
        "ridge_gourd":     "Fruit Fly: protein hydrolysate bait traps. Downy Mildew: apply Copper Oxychloride 3g/L. Leaf Miner: spray Abamectin 0.5ml/L.",
        "snake_gourd":     "Fruit Fly: install cue-lure traps at field boundary. Powdery Mildew: spray Carbendazim 0.5g/L. Aphids: apply Neem Oil 5ml/L.",
        "spinach":         "Downy Mildew: spray Metalaxyl 2g/L. Leaf Miner: apply Abamectin 0.5ml/L. Damping Off: drench Thiram 3g/L at nursery.",
        "sweet_potato":    "Sweet Potato Weevil (Cylas formicarius): use pheromone traps, rotate crops. Alternaria Leaf Spot: spray Mancozeb 2g/L. Scurf (Monilochaetes): use disease-free planting material.",
        "tomato":          "Tomato Leaf Curl Virus via whitefly: yellow sticky traps + Imidacloprid 0.3ml/L. Early Blight (Alternaria): spray Chlorothalonil 2g/L. Fruit Borer (Helicoverpa): pheromone traps + Spinosad 0.5ml/L.",
        "turnip":          "Clubroot (Plasmodiophora): apply lime to raise soil pH above 7. Diamond Back Moth: spray Bt. Aphids: apply Dimethoate 2ml/L.",
        # ── Fruits ──
        "apple":           "Apple Scab (Venturia inaequalis): spray Captan 2g/L at green tip stage. Codling Moth: pheromone traps + Carbaryl 2g/L. Woolly Apple Aphid: apply Chlorpyrifos 2ml/L.",
        "banana":          "Panama Wilt (Fusarium oxysporum cubense): Trichoderma enriched FYM, rogue infected plants. Sigatoka Leaf Spot: spray Propiconazole 0.1% every 3 weeks. Banana Stem Weevil: apply Chlorpyrifos 5ml/L at base of pseudostem.",
        "grapes":          "Downy Mildew (Plasmopara viticola): spray Mancozeb 2g/L + Metalaxyl 2g/L alternately. Powdery Mildew: Wettable Sulphur 3g/L fortnightly. Thrips: Spinosad 0.5ml/L.",
        "guava":           "Fruit Fly (Bactrocera dorsalis): methyl eugenol traps + Malathion bait spray. Guava Wilt (Fusarium solani): Carbendazim soil drench. Bark-eating Caterpillar: Chlorpyrifos paste on stem.",
        "lemon":           "Citrus Psylla (vector of Greening disease): spray Imidacloprid 0.3ml/L on new flushes. Citrus Canker (Xanthomonas): apply Copper Oxychloride 3g/L. Leaf Miner: Abamectin 0.5ml/L on new growth.",
        "mango":           "Mango Hopper (Idioscopus nitidulus): spray Imidacloprid 0.3ml/L before flowering. Powdery Mildew: Wettable Sulphur 2g/L at flowering. Anthracnose (Colletotrichum): Carbendazim 0.5g/L pre-harvest.",
        "orange":          "Citrus Canker: Streptomycin Sulphate 0.5g/L + Copper Oxychloride 3g/L. Citrus Greening via Psylla: Dimethoate 2ml/L on new growth. Mealybug causing Sooty Mould: horticultural mineral oil spray.",
        "papaya":          "Papaya Ring Spot Virus via aphids: mineral oil spray 1%, remove infected plants immediately. Powdery Mildew: Wettable Sulphur 3g/L. Mealybugs: apply Buprofezin 1ml/L.",
        "pineapple":       "Mealybug Wilt Virus via mealybugs: Chlorpyrifos 2ml/L at planting. Heart Rot (Phytophthora): drench Metalaxyl 2g/L. Scale Insects: Dimethoate 2ml/L.",
        "pomegranate":     "Pomegranate Butterfly (Deudorix isocrates): pheromone traps + Carbaryl 2g/L. Leaf and Fruit Spot (Cercospora): Copper Oxychloride 3g/L. Thrips: Spinosad 0.5ml/L.",
        # ── Cereals & Millets ──
        "banyard_millet":  "Smut disease: treat seed with Thiram 3g/kg before sowing. Leaf Spot: spray Mancozeb 2g/L. Aphids: apply Dimethoate 2ml/L.",
        "barley":          "Powdery Mildew: spray Triadimefon 0.1% at boot stage. Loose Smut: treat seed with Carboxin. Aphids: apply Dimethoate 2ml/L.",
        "finger_millet":   "Blast (Pyricularia grisea) most damaging: spray Tricyclazole 0.6g/L at tillering. Foot Rot: improve drainage, drench Carbendazim 1g/L. Shoot Fly: apply Carbofuran 3G.",
        "foxtail_millet":  "Shoot Fly: apply Carbofuran 3G granules at 2 weeks. Smut: treat seed with Thiram 3g/kg. Leaf Blast: spray Tricyclazole 0.6g/L.",
        "little_millet":   "Smut disease: treat seed with Thiram 3g/kg. Blast: spray Tricyclazole 0.6g/L. Aphids: apply Neem Oil 5ml/L.",
        "maize":           "Fall Armyworm (Spodoptera frugiperda): inspect whorl daily, apply Chlorpyrifos 2ml/L into whorl. Stem Borer: Carbofuran 3G granules into whorl at 15 days. Turcicum Leaf Blight: spray Mancozeb 2g/L.",
        "pearl_millet":    "Downy Mildew (Sclerospora graminicola): use resistant varieties, treat seed with Metalaxyl. Blast (Pyricularia): spray Tricyclazole 0.6g/L. Stem Borer: apply Carbofuran 3G at 2 weeks.",
        "rice":            "Brown Plant Hopper (BPH): drain field for 3 days, spray Buprofezin 1ml/L. Blast disease (Pyricularia oryzae): Tricyclazole 0.6g/L at tillering and panicle initiation. Sheath Blight: Validamycin 2ml/L.",
        "sorghum":         "Shoot Fly (Atherigona soccata): Carbofuran 3G at 2 weeks, use resistant varieties. Stem Borer: spray Chlorpyrifos 2ml/L. Downy Mildew: Metalaxyl-treated seed.",
        "wheat":           "Yellow Rust (Puccinia striiformis): spray Propiconazole 0.1% at first sign. Aphids transmitting BYDV: Dimethoate 2ml/L. Loose Smut: use Carboxin-treated seed.",
        # ── Pulses ──
        "black_gram":      "Yellow Mosaic Virus via whitefly: use resistant varieties, spray Imidacloprid 0.3ml/L. Cercospora Leaf Spot: Mancozeb 2g/L. Thrips: Dimethoate 2ml/L.",
        "chickpea":        "Helicoverpa Pod Borer: spray Indoxacarb 0.75ml/L or Chlorpyrifos 2ml/L. Fusarium Wilt: use resistant varieties + Trichoderma harzianum seed treatment. Ascochyta Blight: Mancozeb 2g/L in cool weather.",
        "french_bean":     "Bean Common Mosaic Virus: control aphid vector with Imidacloprid 0.3ml/L. Rust (Uromyces): spray Mancozeb 2g/L. Pod Borer: apply Chlorpyrifos 2ml/L.",
        "green_gram":      "Yellow Mosaic Virus: resistant varieties, Imidacloprid for whitefly. Cercospora Leaf Spot: Mancozeb 2g/L. Aphids: Dimethoate 2ml/L.",
        "lentil":          "Rust (Uromyces fabae): spray Propiconazole 0.1%. Aphids: Dimethoate 2ml/L. Stemphylium Blight: Iprodione 1g/L.",
        "pigeon_pea":      "Pod Fly (Melanagromyza obtusa): spray Dimethoate 2ml/L at pod formation. Fusarium Wilt: resistant varieties (ICPL 87119). Helicoverpa Pod Borer: pheromone traps + Chlorpyrifos 2ml/L.",
        "pulses":          "Pod Borers: pheromone traps + Chlorpyrifos 2ml/L. Fusarium Wilt: Trichoderma seed treatment. Aphids: Dimethoate 2ml/L. Yellow Mosaic Virus: Imidacloprid for whitefly control.",
        "soybean":         "Stem Fly: apply Carbofuran 3G. Girdle Beetle: Chlorpyrifos 2ml/L. Yellow Mosaic Virus via whitefly: resistant varieties + Thiamethoxam.",
        # ── Oilseeds ──
        "cotton":          "Pink Bollworm (Pectinophora gossypiella): pheromone traps + Chlorpyrifos 2ml/L. Whitefly (Bemisia tabaci): Spiromesifen 0.75ml/L. Bollworm (Helicoverpa): Bt spray or Indoxacarb 0.75ml/L.",
        "groundnut":       "Tikka Leaf Spot (Phaeoisariopsis): Mancozeb 2g/L or Chlorothalonil 2g/L. Collar Rot (Aspergillus): treat seed with Thiram + Carbendazim. Spodoptera: pheromone traps + Profenophos 2ml/L.",
        "jute":            "Stem Rot (Macrophomina): avoid waterlogging, apply Carbendazim 0.5g/L. Semilooper Caterpillar: spray Quinalphos 2ml/L. Yellow Mite: apply Dicofol 2ml/L.",
        "mustard":         "Aphids (Lipaphis erysimi): spray Dimethoate 2ml/L or Thiamethoxam 0.2g/L. White Rust (Albugo candida): Mancozeb 2g/L. Alternaria Blight: Iprodione 1g/L.",
        "oilseeds":        "Aphids: Dimethoate 2ml/L. Alternaria Blight: Mancozeb 2g/L. White Rust: Metalaxyl + Mancozeb. Monitor for pod borers at flowering stage.",
        "sesame":          "Phyllody (Phytoplasma): rogue infected plants, control leafhopper vector. Cercospora Leaf Spot: Mancozeb 2g/L. Gall Fly: Dimethoate 2ml/L at bud stage.",
        "sunflower":       "Downy Mildew: resistant hybrids, Metalaxyl seed treatment. Head Rot (Sclerotinia): Carbendazim 0.5g/L. Capitulum Borer: Chlorpyrifos 2ml/L.",
        "tobacco":         "Tobacco Caterpillar (Spodoptera litura): pheromone traps + Chlorpyrifos 2ml/L. Mosaic Virus: remove infected plants, control aphids with Imidacloprid. Frog Eye Spot (Cercospora): Mancozeb 2g/L.",
        # ── Spices & Aromatics ──
        "cardamom":        "Katte Mosaic Virus: rogue infected clumps immediately, control thrips vector with Dimethoate. Rhizome Rot (Pythium): improve drainage, drench Metalaxyl 2g/L. Thrips and Mites: Dimethoate 2ml/L.",
        "cinnamon":        "Leaf Spot (Colletotrichum): Copper Oxychloride 3g/L. Bark Borer: Chlorpyrifos paste on stems. Die Back: prune and apply Bordeaux paste on cuts.",
        "clove":           "Sumatra Disease (Pseudomonas syzygii): rogue infected trees, no chemical cure. Stem Borer: inject Monocrotophos 5ml diluted in borer holes. Leaf Spot: Copper Oxychloride 3g/L.",
        "coriander":       "Powdery Mildew: Wettable Sulphur 3g/L. Stem Gall (Protomyces macrosporus): Triadimefon 0.1%. Aphids: Dimethoate 2ml/L.",
        "coriander_seed":  "Powdery Mildew: Wettable Sulphur 3g/L. Wilt (Fusarium): Carbendazim 2g/kg seed treatment. Aphids: Imidacloprid 0.3ml/L.",
        "cumin":           "Blight (Alternaria): Mancozeb 2g/L. Wilt (Fusarium): Trichoderma harzianum seed treatment. Aphids: Dimethoate 2ml/L.",
        "fennel":          "Powdery Mildew: Triadimefon 0.1%. Aphids and Thrips: Imidacloprid 0.3ml/L. Cercospora Leaf Spot: Mancozeb 2g/L.",
        "fenugreek":       "Downy Mildew: Metalaxyl 2g/L. Powdery Mildew: Wettable Sulphur 3g/L. Root Rot: treat seed with Thiram 3g/kg.",
        "fenugreek_seed":  "Downy Mildew: Metalaxyl 2g/L. Cercospora Leaf Spot: Mancozeb 2g/L. Root Rot: Carbendazim drench 1g/L.",
        "garlic":          "Purple Blotch (Alternaria porri): Mancozeb 2g/L or Iprodione 1g/L. Thrips: Profenophos 2ml/L. Stemphylium Blight: Chlorothalonil 2g/L.",
        "garlic_spice":    "Purple Blotch: Mancozeb 2g/L. Thrips: Profenophos 2ml/L. White Rot (Sclerotium): soil drench Carbendazim 1g/L.",
        "ginger":          "Soft Rot (Pythium aphanidermatum): drench Metalaxyl 2g/L, improve drainage urgently. Bacterial Wilt (Ralstonia): disease-free seed + Streptomycin 0.5g/L drench. Shoot Borer: Chlorpyrifos 2ml/L.",
        "nutmeg":          "Thread Blight (Marasmius): Copper Oxychloride 3g/L. Stem Borer: Chlorpyrifos paste on stem. Anthracnose: Carbendazim 0.5g/L.",
        "pepper":          "Phytophthora Foot Rot (Quick Wilt): drench Bordeaux mixture 1% at collar region. Pollu Beetle (Longicorn): Carbaryl 2g/L. Stunt disease virus: remove infected vines, control nematodes with Carbofuran.",
        "turmeric":        "Rhizome Rot (Pythium/Fusarium): treat rhizomes with Mancozeb 3g/L before planting. Leaf Blotch (Taphrina): Mancozeb 2g/L in wet season. Shoot Borer: Malathion 2ml/L.",
        "black_pepper":    "Phytophthora Foot Rot (Quick Wilt): drench Bordeaux mixture 1% at collar. Pollu Beetle (Longicorn): spray Carbaryl 2g/L. Stunt virus: rogue infected vines, control nematodes with Carbofuran 3G.",
        "broccoli":        "Diamond Back Moth: spray Bacillus thuringiensis (Bt) 1g/L. Downy Mildew: apply Metalaxyl 2g/L. Aphids: Dimethoate 2ml/L. Clubroot: lime soil to raise pH above 7.",
        "chilli_dry":      "Thrips and Mites: spray Profenophos 2ml/L or Dicofol 2ml/L. Anthracnose/Die Back (Colletotrichum): apply Carbendazim 0.5g/L. Leaf Curl Virus via thrips: Imidacloprid 0.3ml/L.",
        # ── Plantation crops ──
        "areca":           "Bud Rot (Phytophthora): Bordeaux mixture 1% in crown, improve drainage. Koleroga (Phytophthora areacae): Copper Oxychloride 3g/L. Inflorescence Caterpillar: Quinalphos 2ml/L.",
        "cashew":          "Tea Mosquito Bug (Helopeltis antonii): Dimethoate 2ml/L during flushing. Stem and Root Rot (Ganoderma): Trichoderma + neem cake soil application. Cashew Fruit Borer: Chlorpyrifos 2ml/L.",
        "coconut":         "Rhinoceros Beetle (Oryctes rhinoceros): Carbaryl 10% dust in crown funnel + light traps. Red Palm Weevil (Rhynchophorus ferrugineus): pheromone traps 1 per 5 trees + inject Monocrotophos 5ml diluted. Coconut Mite causing button shedding: Wettable Sulphur 2g/L spray. Eriophyid Mite in dry weather: NSKE 5% or Dicofol 2ml/L.",
        "coffee":          "White Stem Borer (Xylotrechus quadripes): Chlorpyrifos paste on stem. Coffee Berry Borer (CBD): Beauveria bassiana 5g/L. Leaf Rust (Hemileia vastatrix): Copper Oxychloride 3g/L after rains.",
        "rubber":          "Phytophthora Bark Canker: Bordeaux paste on bark. Abnormal Leaf Fall (Phytophthora meadii): Bordeaux mixture 1% at refoliation. Scale Insects: Dimethoate 2ml/L.",
        "sugarcane":       "Early Shoot Borer (Chilo infuscatellus): Carbofuran 3G at 15-20 days. Red Rot (Colletotrichum falcatum): disease-free sets + Carbendazim treatment. Pyrilla planthopper: Malathion 50EC 2ml/L.",
        "tea":             "Tea Mosquito Bug (Helopeltis): Imidacloprid 0.3ml/L on new flushes. Blister Blight (Exobasidium): Hexaconazole 0.5ml/L every 7 days. Red Spider Mite: Dicofol 2ml/L.",
    }

    key = (crop.lower().strip() if crop else "").replace(" ", "_")
    if key in PESTS:
        return PESTS[key]
    # Partial match
    for k, v in PESTS.items():
        if k in key or key in k:
            return v
    return (
        "No specific pest alert data for this crop in our database.\n"
        "General advisory: Monitor for aphids, whitefly, leaf spots, and root rots.\n"
        "Contact your nearest KVK (Krishi Vigyan Kendra) for crop-specific pest guidance."
    )


# =============================
# GOVERNMENT SCHEMES — ALL 78 CROPS
# =============================
def get_govt_schemes(crop=None):
    GENERAL = [
        "PM-KISAN: Rs.6,000/year direct income support — apply at pmkisan.gov.in",
        "PMFBY Crop Insurance: 1.5-5% premium — apply through bank or Common Service Centre (CSC)",
        "Kisan Credit Card (KCC): Revolving crop loan up to Rs.3 lakh at 4% interest — apply at any nationalized bank",
        "PM Krishi Sinchayee Yojana (PMKSY): 55-75% subsidy on drip/sprinkler irrigation — apply at district agriculture office",
        "Soil Health Card Scheme: Free soil testing every 2 years — visit nearest Krishi Vigyan Kendra (KVK)",
        "e-NAM (National Agriculture Market): Online mandi for better price — register at enam.gov.in",
        "NABARD Agricultural Loans: Long-term investment loans at 7-9% — contact nearest NABARD office",
        "Paramparagat Krishi Vikas Yojana: Rs.50,000/hectare for organic farming over 3 years",
    ]

    SCHEMES = {
        # ── Vegetables ──
        "amaranthus":     ["National Horticulture Mission (NHM): Leafy vegetable development scheme — seed subsidy up to 50%.",
                           "State horticulture department: Vegetable cluster development programme."],
        "beetroot":       ["NHM Root Vegetable Development: Seed and input subsidy.",
                           "NHM Micro-irrigation: 55% drip subsidy for root vegetable cultivation."],
        "bitter_gourd":   ["NHM Vegetable Development: Hybrid seed and drip irrigation subsidy.",
                           "PMKSY Drip Irrigation: 55-75% subsidy for cucurbit crops."],
        "bottle_gourd":   ["NHM Vegetable Development: Seed subsidy and IPM demonstration support.",
                           "PMKSY: Drip irrigation subsidy for gourd crops."],
        "brinjal":        ["NHM Hybrid Seed Subsidy: 50% on certified hybrid brinjal seeds.",
                           "NHM Protected Cultivation: Shade net and poly tunnel subsidy for off-season cultivation."],
        "cabbage":        ["NHM Hybrid Seed Subsidy: 50% for cabbage hybrid seeds.",
                           "NHM IPM Demonstration: Subsidy on bio-pesticides and yellow sticky traps."],
        "capsicum":       ["NHM Protected Cultivation: Poly house subsidy (50%) for capsicum — high value crop.",
                           "APEDA Export Support: Market development for capsicum exporters.",
                           "NHM Drip Irrigation: 75% subsidy for marginal capsicum farmers."],
        "carrot":         ["NHM Root Crop Development: Seed subsidy + cold chain support.",
                           "NHM Post-Harvest: 35% subsidy on cool chamber and pack house."],
        "cauliflower":    ["NHM Hybrid Seed Subsidy: 50% on certified hybrid cauliflower seeds.",
                           "NHM Protected Cultivation: Shade net subsidy for off-season production."],
        "cucumber":       ["NHM Protected Cultivation: Poly house/shade net 50% subsidy for cucumber.",
                           "PMKSY Drip: 55-75% subsidy for micro-irrigation."],
        "drumstick":      ["NHM Moringa Plantation: Rs.25,000/ha for drumstick (moringa) cultivation.",
                           "APEDA Export Support: Moringa powder/leaves — high EU/USA demand, certification subsidy.",
                           "Tamil Nadu Moringa Mission: State-specific support for moringa growers and exporters."],
        "french_bean":    ["NHM Vegetable Development: Hybrid seed and poly house subsidy.",
                           "APEDA Export Support: French bean is a major export vegetable to EU — certification assistance."],
        "green_gram":     ["MSP for Moong (Green Gram) 2024-25: Rs.8,682/quintal guaranteed minimum price.",
                           "NFSM Pulses: Seed replacement + cluster demonstrations.",
                           "PM-AASHA: Price deficiency payment if market price falls below MSP."],
        "ladies_finger":  ["NHM Hybrid Seed Subsidy: 50% for bhindi/okra hybrid seeds.",
                           "APEDA Export Support: Ladies finger (bhindi) is a major Gulf export — registration support."],
        "lettuce":        ["NHM Protected Cultivation: Poly house (50%) for lettuce — premium crop for hotels.",
                           "APEDA Specialty Vegetable Export: Certification support for lettuce exporters."],
        "okra":           ["NHM Hybrid Seed Subsidy: 50% on certified okra seeds.",
                           "APEDA Export: Bhindi is among top exported vegetables — RCMC certification support."],
        "onion":          ["Price Stabilization Fund (PSF): Govt buffer stock purchase to prevent price crash.",
                           "Operation Greens TOP: 50% subsidy on transport + cold storage for onion.",
                           "Market Intervention Scheme (MIS): Govt direct purchase when price is below cost.",
                           "PMFBY Onion Insurance: Available under horticulture component in Maharashtra/Karnataka."],
        "onion_spice":    ["Price Stabilization Fund (PSF): Govt price support for small onion.",
                           "Operation Greens: 50% transport and storage subsidy.",
                           "NHM Small Onion Development: Seed subsidy for shallot/small onion cultivation."],
        "potato":         ["Operation Greens TOP: 50% transport and cold storage subsidy for potato.",
                           "NHM Certified Seed Potato: 50% subsidy on certified seed potato.",
                           "NHM Cold Storage Subsidy: 35% on cold storage construction.",
                           "PM-AASHA: Price support when market price falls below cost."],
        "pumpkin":        ["NHM Vegetable Development: Seed subsidy and drip irrigation support.",
                           "NHM Post-Harvest: Pack house subsidy for pumpkin storage."],
        "radish":         ["NHM Root Vegetable Development: Seed and input subsidy.",
                           "PMKSY: Drip subsidy for root crop cultivation."],
        "ridge_gourd":    ["NHM Vegetable Development: Hybrid seed subsidy.",
                           "PMKSY Drip Irrigation: 55-75% subsidy."],
        "snake_gourd":    ["NHM Vegetable Development: Seed subsidy.",
                           "PMKSY: Drip/sprinkler irrigation subsidy."],
        "spinach":        ["NHM Leafy Vegetable Development: Seed subsidy up to 50%.",
                           "State horticulture scheme: Protected net house for year-round spinach production."],
        "sweet_potato":   ["NHM Tuber Crop Development: Planting material subsidy.",
                           "Nutrition Mission: Sweet potato included in nutrition security programmes — support for tribal/hilly areas."],
        "tomato":         ["Operation Greens TOP: 50% transport and cold storage subsidy for tomato.",
                           "NHM Hybrid Seed Subsidy: 50% on certified hybrid tomato seeds.",
                           "NHM Protected Cultivation: Poly house subsidy for off-season tomato."],
        "turnip":         ["NHM Root Vegetable Development: Seed subsidy.",
                           "PMKSY: Drip/sprinkler irrigation support."],
        # ── Fruits ──
        "apple":          ["NHM High Density Apple Plantation: Rs.1,00,000/ha for HD planting in HP, J&K, Uttarakhand.",
                           "Anti-Hail Net Subsidy: 50% on hail protection nets in hill states.",
                           "APEDA Apple Export: Cold chain and market development assistance.",
                           "PM Krishi Sinchayee Yojana: Drip irrigation in apple orchards."],
        "banana":         ["NHM Banana Plantation: Rs.25,000/ha for new banana cultivation.",
                           "Operation Greens SAMPADA: 50% subsidy on transport and cold/ripening chamber.",
                           "NHM Post-Harvest Infrastructure: 35% subsidy on pack house.",
                           "PMFBY Banana Insurance: Available under horticulture crop insurance."],
        "grapes":         ["NHM Grape Vineyard: Rs.1,00,000/ha for new vineyard establishment (Nashik/Sangli).",
                           "APEDA Grape Export Promotion: Certification, cold chain, logistics for EU/USA exports.",
                           "NHM Drip Irrigation: 75% for marginal grape farmers on micro-irrigation."],
        "guava":          ["NHM Guava Orchard: Rs.25,000/ha for orchard establishment.",
                           "NHM Processing Support: Subsidy on guava pulp and jam processing units.",
                           "PMKSY: Drip irrigation subsidy for guava orchards."],
        "lemon":          ["NHM Citrus Orchard Development: Rs.25,000/ha for new citrus planting.",
                           "NHM Rejuvenation: Rs.20,000/ha for old citrus orchard rejuvenation.",
                           "PMKSY Drip Irrigation: 75% for marginal citrus farmers."],
        "mango":          ["NHM Mango Orchard: Rs.25,000/ha for new planting, Rs.20,000/ha rejuvenation.",
                           "NHM Post-Harvest: 35% subsidy on pack house, cold storage, reefer van.",
                           "APEDA Mango Export: Certification support for Alphonso, Dasheri, Kesar.",
                           "GI Tag Premium: Alphonso/Dasheri/Kesar/Langra receive higher market prices."],
        "orange":         ["NHM Citrus Development: Rs.25,000/ha for orange orchard.",
                           "Nagpur Orange GI Protection: Premium pricing + APEDA export certification.",
                           "NHM Post-Harvest: Cold storage and pack house 35% subsidy."],
        "papaya":         ["NHM Papaya Cultivation: Rs.15,000-20,000/ha support.",
                           "NHM Micro-irrigation: 55% drip subsidy for papaya.",
                           "Operation Greens: Transport subsidy for papaya to distant markets."],
        "pineapple":      ["NHM Pineapple Cultivation: Rs.30,000/ha in NE India and Kerala.",
                           "NHM Tissue Culture Suckers: 50% subsidy on TC planting material.",
                           "PMKSY Drip Irrigation: 75% for marginal pineapple farmers."],
        "pomegranate":    ["NHM Pomegranate Plantation: Rs.37,500/ha (drip-based cultivation required).",
                           "APEDA Export Support: Market development assistance for pomegranate exporters.",
                           "NHM Drip Irrigation: 75% subsidy — essential for pomegranate in dry areas."],
        # ── Cereals & Millets ──
        "banyard_millet":  ["Millet Mission (Sree Anna): Rs.300 crore national programme — barnyard millet included.",
                            "NFSM Coarse Cereals: Seed and cultivation input subsidy."],
        "barley":          ["MSP for Barley 2024-25: Rs.1,735/quintal guaranteed minimum price.",
                            "NFSM Oilseeds and Pulses: Extension and certified seed subsidy."],
        "finger_millet":   ["MSP for Ragi 2024-25: Rs.4,290/quintal — one of highest MSP among millets.",
                            "Millet Mission (Sree Anna): Processing, value addition, and export promotion for ragi.",
                            "Karnataka/TN Ragi Mission: State-specific seed subsidy and farmer support."],
        "foxtail_millet":  ["Millet Mission (Sree Anna): Support for foxtail millet production and value addition.",
                            "NFSM Coarse Cereals: Seed subsidy and extension support."],
        "little_millet":   ["Millet Mission (Sree Anna): Support for minor millets including little millet.",
                            "NFSM Coarse Cereals: Certified seed distribution."],
        "maize":           ["MSP for Maize 2024-25: Rs.2,090/quintal.",
                            "NFSM Maize: Hybrid seed subsidy, cluster demo, IPM support.",
                            "Ethanol Blending Programme: Higher demand and income for maize used in ethanol."],
        "pearl_millet":    ["MSP for Bajra 2024-25: Rs.2,625/quintal.",
                            "Millet Mission (Sree Anna): Rs.300 crore — pearl millet processing and export support.",
                            "NFSM Coarse Cereals: Seed and input subsidies."],
        "rice":            ["MSP for Paddy 2024-25: Rs.2,300/quintal (Common Grade).",
                            "PM-AASHA Paddy Procurement: Direct govt purchase at MSP through FCI.",
                            "Paramparagat Krishi Vikas: Rs.50,000/ha for organic rice over 3 years.",
                            "SRI (System of Rice Intensification): State subsidy on SRI implements.",
                            "NFSM Rice: Seed subsidy and micronutrient support in low-productivity districts."],
        "sorghum":         ["MSP for Jowar (Hybrid) 2024-25: Rs.3,371/quintal.",
                            "Millet Mission (Sree Anna): Rs.300 crore for sorghum promotion and value addition.",
                            "NFSM Coarse Cereals: Seed production and demonstration subsidy."],
        "wheat":           ["MSP for Wheat 2024-25: Rs.2,275/quintal.",
                            "FCI Wheat Procurement: Direct MSP purchase — register through state cooperative.",
                            "NFSM Wheat: Seed replacement, micronutrient demo, and mechanization subsidy."],
        # ── Pulses ──
        "black_gram":      ["MSP for Urad (Black Gram) 2024-25: Rs.7,400/quintal.",
                            "NFSM Pulses: Seed subsidy and extension demonstrations.",
                            "PM-AASHA: Price support if market price falls below MSP."],
        "chickpea":        ["MSP for Gram (Chickpea) 2024-25: Rs.5,440/quintal.",
                            "NFSM Pulses: Seed subsidy, IPM, and micronutrient support.",
                            "PM-AASHA: Price deficiency payment through NAFED/state agencies."],
        "french_bean":     ["NHM Vegetable Development: Hybrid seed and poly house subsidy.",
                            "APEDA Export Support: French bean to EU — registration and certification assistance."],
        "lentil":          ["MSP for Masoor (Lentil) 2024-25: Rs.6,425/quintal.",
                            "NFSM Pulses: Certified seed distribution + micronutrient demo."],
        "pigeon_pea":      ["MSP for Arhar/Tur 2024-25: Rs.7,550/quintal.",
                            "NFSM Pulses: Cluster demonstration and seed production subsidy.",
                            "NAFED Procurement: Direct purchase at MSP when market price is low."],
        "pulses":          ["NFSM Pulses: General seed and input subsidy for pulse crops.",
                            "MSP support available for all notified pulse varieties.",
                            "PM-AASHA: Price support for pulses if market price falls below MSP."],
        "soybean":         ["MSP for Soybean (Yellow) 2024-25: Rs.4,892/quintal.",
                            "NFSM Oilseeds: Seed and IPM subsidy.",
                            "PM-AASHA: Price deficiency payment through state agencies."],
        # ── Oilseeds ──
        "cotton":          ["MSP for Cotton (Medium Staple) 2024-25: Rs.7,121/quintal.",
                            "MSP for Cotton (Long Staple) 2024-25: Rs.7,521/quintal.",
                            "Technology Mission on Cotton (TMC): Subsidy on HDP cultivation, micro-irrigation, IPM.",
                            "Cotton Corporation of India (CCI): Direct MSP procurement in all cotton states."],
        "groundnut":       ["MSP for Groundnut (in-shell) 2024-25: Rs.6,783/quintal.",
                            "NFSM Oilseeds: Certified seed, IPM, and micronutrient subsidy.",
                            "PM-AASHA: NAFED groundnut procurement at MSP in notified states.",
                            "Oil Seeds Mission: Certified seed village and production incentive."],
        "jute":            ["MSP for Jute 2024-25: Rs.5,335/quintal (TD-5 grade).",
                            "National Jute Board: Diversified jute product development and market support.",
                            "JMDC Jute Technology Mission: Retting improvement and post-harvest subsidy."],
        "mustard":         ["MSP for Rapeseed/Mustard 2024-25: Rs.5,650/quintal.",
                            "NFSM Oilseeds: Seed replacement and cluster demonstration.",
                            "PM-AASHA: Price deficiency payment through state agencies."],
        "oilseeds":        ["NFSM Oilseeds: General support — seed, IPM, and micronutrient subsidies.",
                            "MSP applicable for all notified oilseed varieties.",
                            "Oil Seeds Mission: Production incentive and certified seed village programme."],
        "sesame":          ["MSP for Sesamum 2024-25: Rs.9,267/quintal.",
                            "NFSM Oilseeds: Seed production village and demonstration support.",
                            "APEDA Export: Sesame is a major export — certification support available."],
        "sunflower":       ["MSP for Sunflower Seed 2024-25: Rs.7,280/quintal.",
                            "NFSM Oilseeds: Hybrid seed subsidy and demonstration plots.",
                            "PM-AASHA: Price support through state procurement agencies."],
        # ── Spices ──
        "cardamom":        ["Spices Board Cardamom Replanting: Rs.30,000/ha subsidy for old unproductive plantations.",
                            "Spices Board GI Tag Support: GI-tagged Cardamom (Idukki, Coorg) gets premium prices.",
                            "NHM Spices: Post-harvest curing unit and quality certification subsidy.",
                            "Spices Board Export: Market development assistance for certified cardamom exporters."],
        "cinnamon":        ["Spices Board India: Organic certification and quality upgradation subsidy.",
                            "NHM Spice Crop Development: Plantation establishment support.",
                            "Spices Board Export: Market development for cinnamon exporters."],
        "clove":           ["Spices Board India: Plantation development and quality certification.",
                            "NHM Spice Crop: Establishment subsidy for clove in suitable areas.",
                            "Spices Board Export: Market development assistance for clove exporters."],
        "coriander":       ["Spices Board: Quality certification and export promotion for coriander.",
                            "NHM Seed Subsidy: 50% for coriander cultivation.",
                            "Rajasthan/MP State Mission: Special subsidy for coriander in major producing states."],
        "coriander_seed":  ["Spices Board India: Export quality certification and market development.",
                            "NHM Seed Subsidy: Support for coriander seed production.",
                            "APEDA: Market development for certified coriander seed exporters."],
        "cumin":           ["Spices Board: Export quality certification for cumin (jeera).",
                            "NHM Seed Subsidy: For cumin cultivation in Rajasthan/Gujarat.",
                            "GI Protection for Rajasthan Cumin: Premium pricing and export market support.",
                            "Rajasthan State Mission: Special subsidy for cumin growers."],
        "fennel":          ["Spices Board: Export promotion for fennel (saunf).",
                            "NHM Seed Subsidy: For fennel cultivation.",
                            "Gujarat/Rajasthan State Schemes: Special support for fennel-growing districts."],
        "fenugreek":       ["NHM Seed Subsidy: 50% for fenugreek (methi) cultivation.",
                            "Spices Board: Quality certification for fenugreek seed export.",
                            "Rajasthan State Scheme: Special subsidy for fenugreek in Nagaur district."],
        "fenugreek_seed":  ["Spices Board India: Export certification and market development.",
                            "NHM Seed Production Support: Subsidy for certified fenugreek seed production.",
                            "APEDA: Export market development assistance."],
        "garlic":          ["NHM Seed Garlic Subsidy: 50% on certified seed garlic.",
                            "NHM Cold Storage: 35% subsidy on cold storage construction for garlic.",
                            "Price Stabilization Fund (PSF): Market intervention when garlic prices crash.",
                            "MP/Rajasthan State Scheme: Special support for garlic in major producing districts."],
        "garlic_spice":    ["NHM Seed Garlic Subsidy: 50% on certified seed.",
                            "Spices Board: Export quality certification for garlic.",
                            "Operation Greens: Storage and transport subsidy."],
        "ginger":          ["NHM Seed Rhizome Subsidy: 50% on certified ginger seed rhizomes.",
                            "Spices Board Organic Ginger: Certification and export promotion support.",
                            "APEDA Export: Market development for organic ginger exporters.",
                            "Kerala/NE India State Schemes: Special ginger plantation support."],
        "nutmeg":          ["Spices Board: Plantation support and organic certification subsidy.",
                            "NHM Spice Crop: Establishment subsidy in Kerala/Karnataka coastal areas.",
                            "Spices Board Export: Market development for nutmeg and mace exporters."],
        "pepper":          ["Spices Board India: Replanting subsidy for old/unproductive pepper vines.",
                            "Spices Board Export: Market development for GI-tagged Malabar Pepper.",
                            "GI-tagged Malabar Pepper: Premium prices + dedicated export support.",
                            "Kerala Pepper Mission: State-specific replanting and revival scheme."],
        "turmeric":        ["NHM Planting Material Subsidy: Quality rhizome subsidy.",
                            "Spices Board: Post-harvest management + quality certification support.",
                            "Spices Board Export: Market development for organic turmeric exporters.",
                            "Erode/Nizamabad Turmeric GI: Premium prices for GI-tagged turmeric.",
                            "Tamil Nadu Turmeric Mission: State-specific cultivation and processing support."],
        "black_pepper":    ["Spices Board India: Replanting subsidy for old/unproductive pepper vines.",
                            "Spices Board Export: Market development for GI-tagged Malabar Black Pepper.",
                            "GI-tagged Malabar Pepper: Premium prices and dedicated export support.",
                            "Kerala Pepper Mission: State-specific replanting and revival scheme."],
        "broccoli":        ["NHM Protected Cultivation: Poly house (50%) for broccoli — premium export vegetable.",
                            "APEDA Export Support: Broccoli and exotic vegetables — certification assistance.",
                            "NHM Hybrid Seed Subsidy: 50% on certified hybrid broccoli seeds."],
        "chilli_dry":      ["Spices Board India: Export quality upgradation and certification subsidy for dry chilli.",
                            "NHM Hybrid Seed Subsidy: 50% on certified hybrid chilli seeds.",
                            "APEDA Export: Market development for Guntur/Byadagi/Kashmiri chilli to international buyers.",
                            "Operation Greens: Storage and transport subsidy for dry chilli."],
        # ── Plantation Crops ──
        "areca":           ["NHM Arecanut Development: Replanting and rejuvenation subsidy.",
                            "Areca Nut Board (Karnataka): Price support and market intervention scheme.",
                            "NABARD Processing Loans: Subsidy on arecanut value-added product units.",
                            "PMKSY Drip Irrigation: 75% for marginal arecanut farmers."],
        "cashew":          ["Cashew Export Promotion Council (CEPC): Export subsidy and market development.",
                            "NHM Cashew Plantation: Rs.20,000/ha for cashew cultivation in coastal areas.",
                            "NABARD Processing Unit Loans: 25% capital subsidy on cashew processing machinery.",
                            "Goa/Kerala/Maharashtra State Schemes: Special cashew plantation support."],
        "coconut":         ["Coconut Development Board (CDB) Replanting: Rs.15,750/ha for old/senile trees.",
                            "CDB Coconut Palm Insurance: Low-cost insurance — premium only Rs.9/palm/year.",
                            "CDB Technology Mission (TMC): Subsidy on drip irrigation, intercropping, and inputs.",
                            "CDB Processing Unit: 25-30% subsidy on coconut oil, neera, shell charcoal units.",
                            "NHM New Plantation: Rs.15,000-25,000/ha for new coconut plantations.",
                            "Neera Tapping Scheme (TN/Kerala/Karnataka): Equipment and licence subsidy.",
                            "Tamil Nadu Coconut Growers Welfare Fund: Rs.2,000/month pension for registered growers.",
                            "TNAU Hybrid Seedling: 50% subsidy on certified Chowghat Orange Dwarf/D×T seedlings."],
        "coffee":          ["Coffee Board India: Plantation development, rejuvenation, quality certification subsidies.",
                            "Coffee Board Export Promotion: Market development assistance for exporters.",
                            "NHM Spice-Coffee Intercropping: Subsidy on intercropping with cardamom/pepper.",
                            "Coffee Board Water Conservation: Drip irrigation subsidy for coffee estates."],
        "rubber":          ["Rubber Board Replanting Subsidy: Rs.12,000-16,000/ha for old rubber gardens.",
                            "Rubber Board New Planting: Rs.14,000/ha in non-traditional states (NE India).",
                            "Rubber Plantation Development Scheme (RPDS): Production incentive Rs.3.5/kg.",
                            "Rubber Price Stabilisation Fund: Price support when rubber falls below notified price."],
        "sugarcane":       ["Fair and Remunerative Price (FRP) 2024-25: Rs.340/quintal at 10.25% recovery.",
                            "State Advised Price (SAP): UP Rs.370, Punjab Rs.391, Haryana Rs.380/quintal.",
                            "Sugar Development Fund: Concessional loans for cane development activities.",
                            "Ethanol Blending Programme: Additional income from ethanol production from cane.",
                            "PMFBY Sugarcane Insurance: Crop insurance available in major sugarcane states."],
        "tea":             ["Tea Board India: Replanting, rejuvenation, and quality upgradation subsidies.",
                            "Tea Board Export Promotion: Market development assistance for quality teas.",
                            "Tea Board Replanting Subsidy: Rs.24,000/ha for replanting old tea gardens.",
                            "Tea Board Labour Welfare: Housing, health, and education schemes for plantation workers."],
        "tobacco":         ["Tobacco Board (Guntur): Licensing, auction system, and registered grower support.",
                            "Tobacco Board Export Promotion: Market development for FCV tobacco exporters.",
                            "Govt Alternative Crop Scheme: Incentives for tobacco farmers switching to other crops.",
                            "PM-KISAN: Direct income support of Rs.6,000/year applicable to tobacco farmers."],
        # ── Other ──
        "lentil":          ["MSP for Masoor (Lentil) 2024-25: Rs.6,425/quintal.",
                            "NFSM Pulses: Certified seed + micronutrient demonstration support."],
        "grapes":          ["NHM Grape Vineyard: Rs.1,00,000/ha for new vineyard.",
                            "APEDA Grape Export: Certification, cold chain, logistics for EU/USA markets.",
                            "NHM Drip Irrigation: 75% subsidy for marginal grape growers."],
    }

    result = GENERAL.copy()
    if crop:
        key = crop.lower().strip().replace(" ", "_")
        specific = SCHEMES.get(key)
        if not specific:
            for k, v in SCHEMES.items():
                if k in key or key in k:
                    specific = v
                    break
        if specific:
            result.append(f"\nSpecific Government Schemes for {crop.title()} Farmers:")
            result.extend(specific)
        else:
            result.append(f"\nNo crop-specific scheme data found for '{crop.title()}' in our database.")
            result.append("Please contact: District Agriculture Office | KVK | State Horticulture Department")
            result.append("Also check: agricoop.nic.in | hortnet.gov.in | spicesboard.gov.in | enam.gov.in")
    return "\n".join(result)