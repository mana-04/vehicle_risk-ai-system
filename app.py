import base64
import os
from datetime import datetime

import joblib
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Riskal | Used-car assessment", page_icon="🚘", layout="wide")

with open("background.jpg", "rb") as f:
    BG = base64.b64encode(f.read()).decode()

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,300..700&display=swap');
.stApp,p,label,li,button,input,h1,h2,h3{font-family:'Archivo',Arial,sans-serif}
.stApp{background:linear-gradient(105deg,rgba(7,9,13,.97) 0%,rgba(7,9,13,.86) 38%,rgba(7,9,13,.18) 100%),url(data:image/jpeg;base64,BGDATA) center/cover fixed #07090D}
[data-testid="stHeader"],[data-testid="stBottom"]>div{background:transparent}
.block-container{max-width:1140px;padding-top:2.5rem}
h1,h2,h3{font-stretch:115%;font-weight:600}
.logo{font:700 1.7rem 'Archivo',sans-serif;font-stretch:125%;letter-spacing:.3em;color:#fff}
.st-key-page{border-bottom:1px solid rgba(255,255,255,.25);margin-bottom:28px}
.st-key-page [role="radiogroup"]{gap:34px}
.st-key-page [data-testid="stRadioOption"]>div>div:first-child:not([data-testid="stMarkdownContainer"]){display:none}
.st-key-page label{position:relative;padding:10px 0;cursor:pointer}
.st-key-page label p{color:#fff}
.st-key-page label::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:#E0243F;transform:scaleX(0);transform-origin:left;transition:transform .4s cubic-bezier(.2,.8,.2,1)}
.st-key-page label:hover::after,.st-key-page label:has(input:checked)::after{transform:scaleX(1)}
.stButton button,[data-testid="stFormSubmitButton"] button{min-height:3.1rem;border:1px solid #111418;border-radius:2px;background:linear-gradient(90deg,#C8102E 50%,#111418 50%) 100% 0/201% 100%;transition:background-position .45s cubic-bezier(.2,.8,.2,1),transform .2s,box-shadow .3s}
.stButton button p,[data-testid="stFormSubmitButton"] button p{color:#fff;font-weight:600}
.stButton button:hover,[data-testid="stFormSubmitButton"] button:hover{background-position:0 0;border-color:#C8102E;transform:translateY(-2px);box-shadow:0 10px 24px rgba(0,0,0,.28)}
.stButton button:active,[data-testid="stFormSubmitButton"] button:active{transform:translateY(1px)}
.st-key-hero_cta button{border-color:#fff;background-image:linear-gradient(90deg,#C8102E 50%,#fff 50%)}
.st-key-hero_cta button p{color:#111418;transition:color .3s}
.st-key-hero_cta button:hover p{color:#fff}
.st-key-sheet,.st-key-cards{background:#F6F6F4;padding:30px;border-radius:4px;box-shadow:0 24px 60px rgba(0,0,0,.45);animation:rise .55s cubic-bezier(.2,.8,.2,1)}
@keyframes rise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
.hero{min-height:44vh;display:flex;flex-direction:column;justify-content:center;max-width:35rem}
.hero h1{color:#fff;font-size:clamp(2.3rem,5vw,4rem);line-height:1.05}
.hero p{color:#E3E6EA;font-size:1.1rem}
.sticker{background:#fff;border-top:8px solid #C8102E;padding:22px 26px;box-shadow:0 8px 24px rgba(0,0,0,.12)}
.sticker h3{color:#111418;margin:0;padding:0 0 10px}
.row{display:flex;justify-content:space-between;gap:16px;padding:9px 0;border-top:1px solid #ddd;color:#111418}
.row b{text-align:right}
.note{color:#555;font-size:.85rem;margin-top:10px}
.foot{margin-top:40px;color:#C9CDD2;font-size:.85rem}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>""".replace("BGDATA", BG), unsafe_allow_html=True)

PAGES = ["Home", "AI Prediction", "AI Assistant", "Data Analysis", "About"]
NAMES = {"AI Prediction": "Assess a car", "AI Assistant": "Ask the assistant", "Data Analysis": "Analyze a CSV"}


def go_to(page):
    st.session_state.page = page


def sticker(title, rows, note):
    body = "".join(f'<div class="row"><span>{k}</span><b>{v}</b></div>' for k, v in rows)
    return f'<div class="sticker"><h3>{title}</h3>{body}<div class="note">{note}</div></div>'


def get_key(name):
    try:
        value = st.secrets[name]
    except Exception:
        value = os.environ.get(name, "")
    return str(value).strip().strip("\"'")


st.markdown('<div class="logo">RISKAL</div>', unsafe_allow_html=True)
st.radio("Navigation", PAGES, key="page", horizontal=True, label_visibility="collapsed",
         format_func=lambda p: NAMES.get(p, p))
page = st.session_state.page

with st.container(key="plain" if page == "Home" else "sheet"):
    if page == "Home":
        st.markdown('<div class="hero"><h1>Know the car before you talk price</h1>'
                    '<p>A risk group, a suggested next step and straight answers for used-car dealers and buyers.</p></div>',
                    unsafe_allow_html=True)
        st.columns([1, 3])[0].button("Assess a car", key="hero_cta", on_click=go_to, args=("AI Prediction",), use_container_width=True)

        with st.container(key="cards"):
            st.header("Three tools for one decision")
            cards = [("AI Prediction", "Enter a car's details to get its group, model confidence and a suggested sales approach."),
                     ("AI Assistant", "Ask what to inspect, what mileage means or what to ask a seller."),
                     ("Data Analysis", "Upload your stock list as a CSV to preview it, find gaps and read summary statistics.")]
            for col, (target, text) in zip(st.columns(3, gap="large"), cards):
                with col:
                    st.subheader(NAMES[target])
                    st.write(text)
                    st.button(f"Open {NAMES[target].lower()}", key=target, on_click=go_to, args=(target,), use_container_width=True)

            st.header("How it works")
            st.markdown("1. **Enter the vehicle details.**\n2. **Read the assigned group** and its probabilities.\n"
                        "3. **Ask follow-up questions** in the assistant.\n4. **Check your own data** with the CSV tool.")

    elif page == "AI Prediction":
        st.title("Assess a car")
        st.write("Fill in the details, then run the assessment.")

        @st.cache_resource
        def load_models():
            import tensorflow as tf
            return (joblib.load("vehicle_preprocessor.pkl"), joblib.load("vehicle_gmm.pkl"),
                    tf.keras.models.load_model("vehicle_encoder.h5"))

        files = ["vehicle_preprocessor.pkl", "vehicle_gmm.pkl", "vehicle_encoder.h5"]
        if not all(os.path.exists(f) for f in files):
            st.error("The model files are missing. Add " + ", ".join(files) + " to the same repository as app.py.")
        else:
            try:
                preprocessor, gmm, encoder = load_models()
                with st.form("assessment"):
                    c1, c2 = st.columns(2, gap="large")
                    with c1:
                        vehicle_age = st.slider("Vehicle age (years)", 0, 20, 5)
                        mileage = st.number_input("Mileage", min_value=0, value=50000, step=1000)
                        owner_count = st.slider("Previous owners", 1, 5, 1)
                        engine_hp = st.number_input("Engine horsepower (HP)", min_value=1, value=150, step=10)
                    with c2:
                        condition = st.selectbox("Condition", ["Poor", "Fair", "Good", "Excellent"])
                        fuel_type = st.selectbox("Fuel type", ["Petrol", "Diesel", "Electric", "Hybrid"])
                        transmission = st.selectbox("Transmission", ["Manual", "Automatic"])
                        body_type = st.selectbox("Body type", ["Sedan", "SUV", "Hatchback", "Truck", "Van"])
                        seller_type = st.selectbox("Seller type", ["Dealer", "Private"])
                    submitted = st.form_submit_button("Run assessment", use_container_width=True)

                if submitted:
                    mileage_per_year = mileage / (vehicle_age + 1)
                    mileage_stress = mileage / (vehicle_age * 12000 + 1)
                    wear = 0.5 * vehicle_age + 0.3 * mileage_per_year + 0.2 * owner_count
                    input_df = pd.DataFrame([{
                        "vehicle_age": vehicle_age, "mileage_per_year": mileage_per_year,
                        "price_deviation_ratio": 0.0, "mileage_stress": mileage_stress,
                        "vehicle_wear_index": wear, "engine_hp": engine_hp,
                        "condition_score": {"Poor": 0, "Fair": 1, "Good": 2, "Excellent": 3}[condition],
                        "fuel_type": fuel_type, "transmission": transmission,
                        "body_type": body_type, "seller_type": seller_type}])
                    with st.spinner("Assessing..."):
                        encoded = encoder.predict(preprocessor.transform(input_df), verbose=0)
                        cluster = int(gmm.predict(encoded)[0])
                        probs = gmm.predict_proba(encoded)[0]
                    risk, action, strategy = {
                        0: ("Low Risk", "Standard Follow-up", "Quick Close"),
                        1: ("Medium Risk", "Reminder Required", "Information-Oriented"),
                        2: ("High Risk", "Strong Confirmation Needed", "Reassurance & Negotiation")}[cluster]
                    st.markdown(sticker("Assessment report", [
                        ("Risk group", risk), ("Assigned cluster", f"Cluster {cluster}"),
                        ("Model confidence", f"{float(probs.max()):.0%}"), ("Vehicle wear index", f"{wear:.1f}"),
                        ("Recommended action", action), ("Buyer strategy", strategy)],
                        "A model-derived grouping, not a mechanical safety inspection."), unsafe_allow_html=True)
                    st.subheader("Cluster probabilities")
                    st.bar_chart(pd.DataFrame({"Probability": [float(p) for p in probs]},
                                 index=[f"Cluster {i}" for i in range(len(probs))]), color="#E5332A")
            except Exception as exc:
                st.error(f"The models could not be loaded or run: {exc}")
                st.info("Check that the model files and package versions match the training environment.")

    elif page == "AI Assistant":
        st.title("Ask the assistant")
        st.caption("Answers come from an AI model and can be wrong. It cannot inspect a car.")
        groq_key, gemini_key = get_key("GROQ_API_KEY"), get_key("GEMINI_API_KEY")
        if groq_key:
            api_key, model = groq_key, "openai/gpt-oss-20b"
            url = "https://api.groq.com/openai/v1/chat/completions"
        else:
            api_key, model = gemini_key, "gemini-3.5-flash-lite"
            url = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        if not api_key:
            st.error("No API key found. Add GROQ_API_KEY or GEMINI_API_KEY under Settings, then Secrets.")
        else:
            st.session_state.setdefault("messages", [])
            st.button("Clear conversation", on_click=lambda: st.session_state.messages.clear())
            pending = None
            if not st.session_state.messages:
                suggestions = ["What should I check before buying a used car?", "How can mileage affect a vehicle assessment?",
                               "What does model confidence mean?", "What questions should I ask a car seller?"]
                cols = st.columns(2)
                for i, s in enumerate(suggestions):
                    if cols[i % 2].button(s, use_container_width=True):
                        pending = s
            for m in st.session_state.messages:
                with st.chat_message(m["role"]):
                    st.markdown(m["content"])
            prompt = st.chat_input("Ask about buying or selling a vehicle") or pending
            if prompt:
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)
                try:
                    with st.chat_message("assistant"):
                        with st.spinner("Writing a reply..."):
                            response = requests.post(
                                url,
                                headers={"Authorization": f"Bearer {api_key}"},
                                json={"model": model,
                                      "messages": [{"role": "system", "content": "You are a vehicle buying assistant. Help users understand vehicle risk, pricing, and buying decisions. Be clear that you do not perform physical inspections and that model outputs are not mechanical safety diagnoses."},
                                                   *st.session_state.messages]},
                                timeout=60)
                            if not response.ok:
                                raise RuntimeError(f"Chat service error {response.status_code}: {response.text[:300]}")
                            reply = response.json()["choices"][0]["message"]["content"]
                        st.markdown(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                except Exception as exc:
                    st.error(f"The assistant could not respond: {exc}")

    elif page == "Data Analysis":
        st.title("Analyze a CSV")
        st.write("Upload a file to preview records, check data quality and read summary statistics.")
        uploaded = st.file_uploader("CSV file", type=["csv"])
        if uploaded is not None:
            try:
                df = pd.read_csv(uploaded)
                for col, (label, value) in zip(st.columns(3), [("Records", len(df)), ("Columns", df.shape[1]),
                                                               ("Missing values", int(df.isna().sum().sum()))]):
                    col.metric(label, f"{value:,}")
                t1, t2, t3, t4 = st.tabs(["Preview", "Data quality", "Column types", "Statistics"])
                with t1:
                    st.dataframe(df.head(100), use_container_width=True, hide_index=True)
                    st.caption("Showing up to 100 rows.")
                t2.dataframe(pd.DataFrame({"Column": df.columns, "Missing values": df.isna().sum().values,
                             "Missing (%)": (df.isna().mean().values * 100).round(2)}), use_container_width=True, hide_index=True)
                t3.dataframe(pd.DataFrame({"Column": df.columns, "Data type": df.dtypes.astype(str).values}),
                             use_container_width=True, hide_index=True)
                t4.dataframe(df.describe(include="all").transpose(), use_container_width=True)
            except Exception as exc:
                st.error(f"The CSV file could not be read: {exc}")

    else:
        st.title("About Riskal")
        st.write("Riskal brings a machine-learning vehicle assessment, an AI assistant and a CSV analysis tool into one place.")
        a, b = st.columns(2, gap="large")
        a.subheader("For dealers")
        a.write("Use the groups as one extra input when planning follow-ups and sales conversations.")
        b.subheader("For buyers")
        b.write("Understand the model's category and prepare better questions before you pay.")
        st.info("Riskal is a student prototype. Its categories are not independently validated inspections, financial advice or guarantees of vehicle quality.")

st.markdown(f'<div class="foot">© {datetime.now().year} Riskal. An educational project prototype. Background image: Freepik.</div>', unsafe_allow_html=True)
