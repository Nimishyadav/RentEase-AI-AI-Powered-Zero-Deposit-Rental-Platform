"""RentEase AI Streamlit frontend."""
import os
from pathlib import Path
from sqlalchemy.orm import selectinload
import streamlit as st
import pandas as pd
import altair as alt
from dotenv import load_dotenv
from backend.database import SessionLocal, init_database
from backend.models import Property, RentalAgreement, PaymentRecord, MoveOutRequest, DamageReport
from backend.services.calculator import calculate_rental
from ai.document_processor import process_pdf
from ai.rag_pipeline import answer_question, answer_policy_question
from ai.langgraph_workflow import run_workflow
from ai.llm_service import is_ai_available, generate_property_description
from frontend.components.ui import metric_card, money, property_card

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="RentEase AI", page_icon="🏠", layout="wide", initial_sidebar_state="expanded")
st.markdown((ROOT / "frontend" / "styles" / "theme.css").read_text(encoding="utf-8"), unsafe_allow_html=True)
init_database()

def get_properties():
    with SessionLocal() as db: return [{"id":p.id,"title":p.title,"location":p.location,"bedrooms":p.bedrooms,"rent":p.rent,"property_type":p.property_type,"amenities":p.amenities,"description":p.description,"image_url":p.image_url,"available":p.available} for p in db.query(Property).filter_by(available=True).all()]

def hero(title: str, description: str, eyebrow: str = "RENTEASE AI · RENTING, REIMAGINED"):
    st.markdown(f'<div class="hero"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p><span class="pill">✦ Zero-deposit concept</span><span class="pill">◈ AI-assisted</span><span class="pill">◎ Transparent estimates</span></div>', unsafe_allow_html=True)

def home():
    hero("A home should feel like a fresh start.", "Explore a new way to rent: no large upfront deposit, a predictable monthly contribution, and clearer numbers at every step.")
    st.write(""); st.markdown('<div class="notice">Educational prototype · All contributions, payments, damage reviews and refunds shown here are simulated. No money is collected and no refund is guaranteed.</div>', unsafe_allow_html=True)
    st.write("")
    a,b,c=st.columns(3)
    for col,(label,val,note) in zip((a,b,c),[("Properties to explore",str(len(get_properties())),"Across Bengaluru, Hyderabad, Mumbai & Pune"),("Upfront deposit", "₹0", "Illustrative platform concept"),("AI-powered", "3 tools", "Policy assistant · PDF analyzer · listing writer")]):
        with col: metric_card(label,val,note)
    st.write(""); st.markdown("#### Renting, made easier"); st.caption("A considered rental journey, from your first search to a simulated move-out.")
    steps=st.columns(3)
    for col,n,title,desc in zip(steps,["01","02","03"],["Find your place","See the whole picture","Move with clarity"],["Browse curated sample homes and find the right fit.","Use an illustrative calculator to understand monthly totals and potential contributions.","Track your rental journey and explore agreement clauses with grounded AI."]):
        with col:
            st.markdown(f"### {n} · {title}"); st.write(desc)
    st.write(""); st.markdown("#### Handpicked homes"); cols=st.columns(3)
    for col,prop in zip(cols,get_properties()[:3]):
        with col: property_card(prop, f"home_{prop['id']}")
    st.write(""); l,r=st.columns(2)
    with l:
        st.markdown("#### A clearer start for tenants"); st.write("• Replace a large upfront deposit concept with a smaller monthly illustration.\n\n• See the assumptions behind every estimate.\n\n• Keep agreement questions tied to document text.")
    with r:
        st.markdown("#### A simpler view for landlords"); st.write("• Manage a sample listing portfolio.\n\n• Review simulated tenant and move-out activity.\n\n• Draft descriptions from facts you provide.")
    st.markdown("#### Tools built around your rental journey")
    st.info("AI rental assistant · Agreement clause finder · Property description writer")

@st.dialog("Property details", width="large")
def property_details_dialog():
    selected = st.session_state.get("selected_property")
    if not selected:
        return
    st.image(selected["image_url"], use_container_width=True)
    st.markdown(f"### {money(selected['rent'])} / month · {selected['bedrooms']} bedrooms")
    st.write(selected["location"])
    st.write(selected["description"])
    st.caption(selected["amenities"])
    st.markdown("Simulated listing · Availability and terms are illustrative.")
    if st.button("Close details"):
        st.session_state.selected_property = None
        st.rerun()

def listings():
    hero("Find a place to call yours.","Thoughtful sample listings, searchable by city, budget and bedroom count.","PROPERTY COLLECTION")
    props=get_properties(); f1,f2,f3=st.columns([2,1,1])
    with f1: query=st.text_input("Search listings",placeholder="Try Bengaluru, balcony, studio…")
    with f2: city=st.selectbox("City",["All cities","Bengaluru","Hyderabad","Mumbai","Pune","Delhi"])
    with f3: beds=st.selectbox("Bedrooms",["Any",1,2,3])
    max_rent=st.slider("Maximum monthly rent",10000,60000,45000,1000,format="₹%d")
    filtered=[p for p in props if p["rent"]<=max_rent and (city=="All cities" or city.lower() in p["location"].lower()) and (beds=="Any" or p["bedrooms"]>=beds) and (not query or query.lower() in str(p).lower())]
    st.caption(f"{len(filtered)} homes match your search")
    cols=st.columns(3)
    for i,prop in enumerate(filtered):
        with cols[i%3]: property_card(prop, f"listing_{prop['id']}")
    if st.session_state.get("selected_property"):
        property_details_dialog()

def calculator_page():
    hero("Know your numbers before you move.","Explore a configurable, illustrative rental contribution estimate. Every calculation runs in Python.","RENT CONTRIBUTION ESTIMATOR")
    left,right=st.columns([1,1.2],gap="large")
    with left:
        st.markdown("### Set your assumptions")
        rent=st.number_input("Monthly rent (₹)",min_value=1,step=1000,value=12000)
        contribution=st.number_input("Monthly protection contribution (₹)",min_value=0,step=100,value=1000)
        duration=st.slider("Rental duration (months)",1,36,6)
        rate=st.slider("Illustrative refund rate",0,100,50,5,format="%d%%")/100
    result=calculate_rental(rent,contribution,duration,rate)
    with right:
        st.markdown("### Your illustrative summary")
        x,y=st.columns(2)
        with x: metric_card("Monthly total",money(result["monthly_total_payment"]),"Rent + contribution")
        with y: metric_card("Estimated refund",money(result["estimated_refund"]),f"At an illustrative {rate:.0%} rate")
        st.write("")
        chart=pd.DataFrame({"Category":["Total rent","Retained contribution","Estimated refund"],"Amount":[result["total_rent"],result["retained_contribution"],result["estimated_refund"]]})
        st.altair_chart(alt.Chart(chart).mark_bar(cornerRadiusEnd=6).encode(x=alt.X("Amount:Q",axis=alt.Axis(format="~s",title="₹")),y=alt.Y("Category:N",sort="-x",title=None),color=alt.Color("Category:N",scale=alt.Scale(domain=["Total rent","Retained contribution","Estimated refund"],range=["#173b68","#6f9ceb","#48b893"]),legend=None),tooltip=["Category",alt.Tooltip("Amount:Q",format=",")]).properties(height=180),use_container_width=True)
        st.write("")
        p,q,r=st.columns(3)
        for col,label,key in [(p,"Total rent","total_rent"),(q,"Contributions","total_contributions"),(r,"Total outflow after estimate","total_financial_outflow")]:
            with col: metric_card(label,money(result[key]),f"Over {duration} months")
    st.markdown('<div class="notice">Illustration only. This is not a payment quote, insurance product, refund entitlement or guarantee. No money is collected by this prototype.</div>',unsafe_allow_html=True)

def tenant_dashboard():
    hero("Your rental, at a glance.","A simple view of your sample agreement, monthly contributions and simulated payment activity.","TENANT DASHBOARD")
    with SessionLocal() as db:
        agreement=db.query(RentalAgreement).first(); payments=db.query(PaymentRecord).filter_by(agreement_id=agreement.id).order_by(PaymentRecord.created_at.desc()).all(); prop=agreement.property
    calc=calculate_rental(agreement.monthly_rent,agreement.monthly_contribution,agreement.duration_months,agreement.refund_rate)
    cols=st.columns(4)
    for col,label,val,note in zip(cols,["Monthly rent","Contribution / mo","Contributions to date","Estimated refund*"],[money(agreement.monthly_rent),money(agreement.monthly_contribution),money(agreement.monthly_contribution*len(payments)),money(calc["estimated_refund"])],[prop.title,"Simulated","Based on 4 demo records","Illustrative only"]):
        with col: metric_card(label,val,note)
    st.write(""); l,r=st.columns([1,1.2])
    with l:
        st.markdown("#### Rental agreement"); st.markdown(f"**{prop.title}** · {prop.location}"); st.write(f"Tenant: Aarav Mehta  ·  Status: 🟢 {agreement.status}"); st.write(f"Move-in: {agreement.start_date}  ·  Planned move-out: {agreement.end_date}"); st.write(f"Term: {agreement.duration_months} months  ·  Illustrative refund rate: {agreement.refund_rate:.0%}")
        if st.button("Submit simulated move-out request",key="tenant_moveout"):
            with SessionLocal() as db: db.add(MoveOutRequest(agreement_id=agreement.id,requested_date=agreement.end_date,status="Inspection pending")); db.commit()
            st.success("Move-out request recorded in the local demo database.")
    with r:
        st.markdown("#### Simulated payment history"); data=pd.DataFrame([{"Date":p.created_at.strftime("%b %d, %Y"),"Description":p.kind,"Amount":money(p.amount),"Status":p.status} for p in payments]); st.dataframe(data,use_container_width=True,hide_index=True)
    st.markdown('<div class="notice">*Estimated refund uses a configurable illustrative rule; it is not promised or payable. Demo transactions do not move money.</div>',unsafe_allow_html=True)

def landlord_dashboard():
    hero("Your properties, in one place.","Manage sample listings, review occupancy and keep move-out simulations organized.","LANDLORD DASHBOARD")
    with SessionLocal() as db:
        props=db.query(Property).options(selectinload(Property.agreements)).all(); active=db.query(RentalAgreement).filter_by(status="Active").count(); moves=db.query(MoveOutRequest).all(); damages=db.query(DamageReport).all()
    a,b,c=st.columns(3)
    for col,label,val,note in zip([a,b,c],["Listed properties","Active sample tenants","Move-out requests"],[str(len(props)),str(active),str(len(moves))],["Across 4 cities","Demo records","Inspection simulation"]):
        with col: metric_card(label,val,note)
    st.write(""); st.markdown("#### Listing portfolio")
    st.dataframe(pd.DataFrame([{"Property":p.title,"Location":p.location,"Rent / mo":money(p.rent),"Bedrooms":p.bedrooms,"Status":"Occupied" if p.agreements and any(a.status=="Active" for a in p.agreements) else "Available"} for p in props]),use_container_width=True,hide_index=True)
    with st.expander("＋ Create a property listing",expanded=False):
        with st.form("property_form"):
            title=st.text_input("Property name"); loc=st.text_input("Location"); typ=st.selectbox("Property type",["Apartment","Studio","Independent home"]); beds=st.number_input("Bedrooms",0,20,2); rent=st.number_input("Monthly rent (₹)",1000,1000000,25000,1000); amenities=st.text_input("Amenities","Balcony, parking"); generated=""
            if st.form_submit_button("Generate a description with AI"):
                try: generated=generate_property_description(loc,beds,rent,amenities,typ); st.session_state.generated_desc=generated
                except RuntimeError as e: st.warning(str(e))
            desc=st.text_area("Description",value=st.session_state.get("generated_desc",""),height=100)
            submitted=st.form_submit_button("Save listing")
            if submitted:
                if not title or not loc or not desc: st.error("Add a title, location and description.")
                else:
                    with SessionLocal() as db: db.add(Property(title=title,location=loc,property_type=typ,bedrooms=beds,rent=rent,amenities=amenities,description=desc)); db.commit()
                    st.success("Listing saved locally."); st.rerun()
    st.markdown("#### Move-out review queue")
    if moves:
        for move in moves: st.info(f"Request #{move.id} · Agreement #{move.agreement_id} · {move.requested_date} · {move.status}")
    else: st.caption("No move-out requests yet.")
    with st.expander("Record simulated inspection / damage report"):
        with st.form("damage_form"):
            move_id=st.number_input("Move-out request ID",min_value=1,step=1); damage=st.text_input("Inspection note"); cost=st.number_input("Estimated damage cost (₹)",min_value=0,step=500)
            if st.form_submit_button("Submit for simulated review"):
                with SessionLocal() as db:
                    if not db.get(MoveOutRequest,move_id): st.error("Move-out request not found.")
                    else: db.add(DamageReport(move_out_id=move_id,description=damage,estimated_cost=cost)); db.commit(); st.success("Report saved with pending review status.")
    if damages:
        st.dataframe(pd.DataFrame([{"Report":d.id,"Description":d.description,"Illustrative cost":money(d.estimated_cost),"Status":d.review_status} for d in damages]),use_container_width=True,hide_index=True)
    st.caption("Inspection and damage records are simulated. This prototype does not determine a binding claim or deduction.")

def assistant():
    hero("Answers grounded in the information we have.","Ask about the sample platform policy, or upload an agreement and explore its clauses with page references.","AI RENTAL ASSISTANT")
    if not is_ai_available(): st.info("Live Groq AI is not configured. Local retrieval still finds and shows matching policy or agreement text; generated explanations and descriptions require GROQ_API_KEY.")
    tab1,tab2=st.tabs(["Platform questions","Analyze an agreement PDF"])
    with tab1:
        q=st.text_input("Ask about RentEase",placeholder="How is an estimated refund calculated?")
        if st.button("Ask assistant",key="policy_ask") and q:
            result=answer_policy_question(q); st.markdown(result["answer"]); st.caption("Sources: "+(", ".join(f"{s['document']} · page {s['page']}" for s in result["sources"]) if result["sources"] else "No matching source found")+f" · {'Live AI' if result['ai_generated'] else 'Local retrieval'}")
        st.caption("The assistant answers only from the sample policy. It does not provide legal or financial advice.")
    with tab2:
        upload=st.file_uploader("Upload rental agreement (PDF, up to 10 MB)",type=["pdf"])
        if upload:
            if len(upload.getvalue())>10*1024*1024: st.error("PDF exceeds the 10 MB limit.")
            else:
                try:
                    processed=process_pdf(upload.getvalue()); st.success(f"Extracted {processed['page_count']} pages from {upload.name}."); st.session_state.agreement_text=processed["text"]; st.session_state.agreement_name=upload.name
                    with st.expander("Extracted text preview"): st.text(processed["text"][:5000])
                except ValueError as exc: st.error(str(exc))
        if st.session_state.get("agreement_text"):
            question=st.text_input("Ask about a clause",placeholder="What is the notice period?")
            if st.button("Find in agreement",key="doc_ask") and question:
                result=run_workflow(question,st.session_state.agreement_text); st.markdown(result["answer"])
                if result.get("sources"): st.caption("Page references: "+", ".join(str(x["page"]) for x in result["sources"]))

PAGES={"Home":home,"Explore homes":listings,"Rent calculator":calculator_page,"Tenant dashboard":tenant_dashboard,"Landlord dashboard":landlord_dashboard,"AI assistant":assistant}
with st.sidebar:
    st.markdown("# 🏠 RentEase AI"); st.caption("A more considered way to rent")
    page=st.radio("Navigation",list(PAGES),label_visibility="collapsed")
    st.divider(); st.markdown("**Your demo profile**"); st.write("Aarav Mehta · Tenant"); st.caption("Switch dashboards with the menu above.")
    st.markdown('<div class="notice">Prototype mode<br/>No real payments, protection or refunds.</div>',unsafe_allow_html=True)
PAGES[page]()
st.markdown("<div style='text-align:center;color:#8794a7;font-size:11px;padding:32px 0 12px'>RENTEASE AI · EDUCATIONAL PROTOTYPE · NO REAL MONEY OR FINANCIAL GUARANTEES</div>",unsafe_allow_html=True)




