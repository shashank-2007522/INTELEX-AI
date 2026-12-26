import base64
import html
import re
import sqlite3
from pathlib import Path

import streamlit as st

import catalogue_v2 as catalogue

LABELS = {
    "ear_shape": "Ear shape", "ear_folds": "Ear folds",
    "left_ear_tear_hole": "Left ear cut, tear or hole",
    "right_ear_tear_hole": "Right ear cut, tear or hole",
    "scars": "Scars", "tail_condition": "Tail condition", "tusk_status": "Tusk status",
}
VIEWS = {"left_image": "LEFT", "right_image": "RIGHT", "front_image": "FRONT"}
PAGES = ["Home", "Add Elephant Record", "View Elephant Record", "Manage Records"]
BADGE = '<span class="badge">SIMULATED DATA</span>'
RECORD_BADGE = '<span class="rec">SIMULATED RECORD</span>'
OUTLINE = {f: f"out_{v.lower()}.webp" for f, v in VIEWS.items()}

st.set_page_config(page_title="INTELEX AI", page_icon="🐘", layout="wide")


@st.cache_data
def asset(name):
    data = (Path(__file__).parent / "assets" / name).read_bytes()
    kind = "jpeg" if name.endswith("jpg") else name.rsplit(".", 1)[1]
    return f"data:image/{kind};base64," + base64.b64encode(data).decode()


def markup(text):
    st.markdown(text, unsafe_allow_html=True)


def pic(name, css="", alt=""):
    return f'<img class="{css}" src="{asset(name)}" alt="{alt}">'


def section(text):
    markup(f'<div class="section">{text}</div>')


def heading(title, line, small):
    markup(f'<div class="heading"><h1>{title}</h1><p>{line}</p><small>{small}</small></div>')


def go(page):
    st.session_state.page = page


def view_details(elephant_id):
    st.session_state.update(page=PAGES[2], viewing=elephant_id, picked=elephant_id, lookup="")


def slot(column, field, value):
    name = f"{VIEWS[field]} VIEW"
    if catalogue.is_missing(value):
        body = f'<div class="empty">{pic(OUTLINE[field])}<span>Not Available</span></div>'
    elif catalogue.is_valid_image(value):
        body = f'<img class="shot" src="{html.escape(value)}" alt="{VIEWS[field]} reference image">'
    else:
        body = '<div class="empty"><span>Image could not be read</span></div>'
    column.markdown(f'<div class="slot"><b>{name}</b>{body}</div>', unsafe_allow_html=True)


def home():
    left, right = st.columns([5, 7], vertical_alignment="center")
    with left:
        markup(pic("wordmark.webp", "title", "INTELEX AI") +
               '<p class="team">Developed by Team Beyond Vision</p>'
               '<h2 class="headline">Smarter Identification.<br>Stronger Conservation.</h2>'
               '<p>Preserving the Asian Elephant • Powered by Technology</p>')
        st.button("Get Started", on_click=go, args=(PAGES[1],), type="primary", key="start")
    right.markdown(f'<div class="hero">{pic("hero.webp", alt="Asian elephant in a forest (decorative)")}'
                   '<div class="ring"></div><div class="ring two"></div></div>',
                   unsafe_allow_html=True)
    cards = [(PAGES[1], "Add a new elephant record to the catalogue.", "Add Record →"),
             (PAGES[2], "View existing elephant records.", "View Records →"),
             (PAGES[3], "Delete or manage existing records.", "Manage Records →")]
    for i, (column, (page, text, action)) in enumerate(zip(st.columns(3), cards)):
        with column.container(key=f"card{i}"):
            markup(f'<div class="card">{pic(f"card{i+1}.webp")}<div><small>Card 0{i+1}</small>'
                   f'<strong>{page}</strong><span>{text}</span></div></div>')
            st.button(action, key=f"go{i}", on_click=go, args=(page,))


def add():
    heading(PAGES[1], "Create a new simulated elephant catalogue record.",
            "Document individual elephant characteristics for structured conservation records.")
    with st.container(key="panel"):
        section("01 — Elephant Details")
        a, b = st.columns(2)
        elephant_id = a.text_input("Elephant ID", placeholder="ELE-SIM-001", key="new_id")
        a.caption("Enter a unique Elephant ID. Duplicate IDs will not be accepted.")
        dates = b.text_area("Sighting Dates", placeholder="2026-12-20", key="dates", height=68)
        b.caption("Fictional dates only, YYYY-MM-DD, one per line.")
        section("02 — Reference Image Slots")
        images, problems = {}, []
        for column, (field, view) in zip(st.columns(3), VIEWS.items()):
            with column.container(key=f"ref_{field}"):
                upload = st.file_uploader(f"{view} VIEW (optional, PNG or JPEG, 2 MB)",
                                          type=["png", "jpg", "jpeg"], key=f"up_{field}")
                images[field] = catalogue.MISSING
                if upload:
                    try:
                        images[field] = catalogue.encode_image(upload.getvalue())
                    except ValueError as error:
                        problems.append(f"{view}: {error}")
                        st.error(str(error))
                slot(st, field, images[field])
        section("03 — Coded Elephant Attributes")
        st.caption("Use Unknown or Not visible when the feature cannot be determined.")
        fields, chosen = list(LABELS), {}
        for column, group in zip(st.columns(2, gap="large"), (fields[:4], fields[4:])):
            for field in group:
                chosen[field] = column.selectbox(
                    LABELS[field], list(catalogue.CODES[field]), index=None,
                    format_func=catalogue.CODES[field].get,
                    placeholder="Choose a value", key=field)
        section("04 — Save Record")
        with st.container(key="savebar"):
            if st.button("Save Record", type="primary", key="save"):
                try:
                    if problems:
                        raise ValueError(" ".join(problems))
                    new_id = catalogue.add_elephant({
                        "elephant_id": elephant_id, **chosen, **images,
                        "sighting_dates": [d for d in re.split(r"[,\s]+", dates) if d],
                        "record_type": "SIMULATED DATA"})
                    st.success(f"Record saved successfully. Elephant ID: {new_id}")
                except (ValueError, sqlite3.Error) as error:
                    st.error(f"Record not saved. {error}")
            st.caption("This catalogue currently uses simulated records. Reference images are optional.")


def view():
    heading(PAGES[2], "Discover and review existing elephant catalogue records.",
            "Structured information for individual elephant documentation.")
    ids = catalogue.list_ids()
    if not ids:
        st.info("No records yet. Add one on Add Elephant Record.")
        return
    with st.container(key="search"):
        section("01 — Record Search")
        a, b, c = st.columns([4, 3, 2], vertical_alignment="bottom")
        picked = a.selectbox("Select Elephant ID", ids, key="picked")
        typed = b.text_input("Or enter an Elephant ID", key="lookup").strip()
        if c.button("View Record", type="primary", key="show"):
            st.session_state.viewing = typed or picked
    wanted = st.session_state.get("viewing")
    if not wanted:
        return
    record = catalogue.get_elephant(wanted)
    if record is None:
        st.warning(f"No record found for {wanted}.")
        return
    with st.container(key="panel"):
        section("02 — Elephant Record Profile")
        markup(f'<h3>Elephant ID: {html.escape(record["elephant_id"])} {RECORD_BADGE}</h3>')
        gallery, traits, sightings = st.columns([5, 3, 2], gap="medium")
        with gallery:
            markup("<b>Reference image gallery</b>")
            for column, field in zip(st.columns(3), VIEWS):
                slot(column, field, record[field])
            st.caption("Simulated demonstration images. Not real identification results.")
        traits.markdown("<b>Coded Attributes</b>" + "".join(
            f'<div class="attr"><span>{label}</span>'
            f'<span>{catalogue.CODES[field][record[field]]}</span></div>'
            for field, label in LABELS.items()), unsafe_allow_html=True)
        days = [d for d in record["sighting_dates"].split(",") if d]
        sightings.markdown("<b>Sighting Information</b>" + "".join(
            f'<div class="attr">📅 {html.escape(d)}</div>' for d in days)
            or "No dates recorded.", unsafe_allow_html=True)


def unconfirm():
    st.session_state.confirm = False


def cancel():
    unconfirm()
    st.session_state.flash = "Cancelled. The record was not changed."


def delete(elephant_id):
    if st.session_state.get("confirm"):
        try:
            found = catalogue.delete_elephant(elephant_id)
            st.session_state.flash = (f"Record {elephant_id} deleted." if found
                                      else f"No record found for {elephant_id}.")
        except sqlite3.Error:
            st.session_state.flash = "The record could not be deleted. Try again."
    unconfirm()


def manage():
    a, b = st.columns([3, 2])
    a.markdown(f'<div class="heading left"><h1>{PAGES[3]}</h1>'
               '<p>Safely manage existing simulated elephant catalogue records.</p>'
               '<small>Review a record before permanently removing it from the catalogue.</small></div>',
               unsafe_allow_html=True)
    b.markdown(pic("holo.webp", "holo"), unsafe_allow_html=True)
    if "flash" in st.session_state:
        st.info(st.session_state.pop("flash"))
    ids = catalogue.list_ids()
    if not ids:
        st.info("No records to manage.")
        return
    left, right = st.columns(2)
    with left.container(key="panel"):
        section("01 — Select a Record")
        picked = st.selectbox("Elephant ID", ids, key="managed", on_change=unconfirm)
        record = catalogue.get_elephant(picked)
        count = sum(not catalogue.is_missing(record[f]) for f in VIEWS)
        st.button("View Record Details", type="primary", key="details",
                  on_click=view_details, args=(picked,))
        rows = [("Elephant ID", html.escape(picked)), ("Status", RECORD_BADGE),
                ("Reference images", f"{count} available"),
                ("Sighting dates", f"{len(record['sighting_dates'].split(','))} recorded")]
        markup("<b>Record Summary</b>" + "".join(
            f'<div class="attr"><span>{k}</span><span>{v}</span></div>' for k, v in rows))
    with right.container(key="danger"):
        section("DELETE ELEPHANT RECORD")
        st.error("**Danger Zone: Permanent Deletion**\n\nThis action permanently removes the "
                 "selected record and cannot be undone. Please verify the elephant ID and record "
                 "details before continuing.", icon="⚠️")
        sure = st.checkbox("I understand that this record will be permanently deleted.", key="confirm")
        x, y = st.columns(2)
        x.button("Cancel", key="cancel", on_click=cancel, width="stretch")
        y.button("Delete Record", key="delete", type="primary", disabled=not sure,
                 on_click=delete, args=(picked,), width="stretch")


for key in ("new_id", "dates", *LABELS):  # keep the draft when changing pages
    if key in st.session_state:
        st.session_state[key] = st.session_state[key]
markup("<style>" + (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
       .replace("FOREST", asset("forest.jpg")).replace("LOGO", asset("logo_main.webp")) + "</style>")
intro = st.empty()
if not st.session_state.get("intro_done"):
    st.session_state.intro_done = True
    with intro.container():
        markup(f'<div class="intro"><div class="stage"><div class="mark">{pic("logo_main.webp", alt="INTELEX AI")}'
               f'<i></i></div>{pic("logo_team.webp", "by", "Developed by Team Beyond Vision")}</div></div>')
        st.button("Skip intro", key="skip")
with st.container(key="top"):
    brand, nav, badge = st.columns([3, 7, 2], vertical_alignment="center")
    brand.markdown(f'<div class="brand">{pic("emblem.webp")}<div>{pic("wordmark.webp", alt="INTELEX AI")}'
                   '<small>INDIVIDUAL ASIAN ELEPHANT IDENTIFICATION</small></div></div>',
                   unsafe_allow_html=True)
    nav.radio("Page", PAGES, key="page", horizontal=True, label_visibility="collapsed")
    badge.markdown(BADGE, unsafe_allow_html=True)
try:
    catalogue.create_catalogue()
    number = PAGES.index(st.session_state.page)
    with st.container(key=f"pg_{number}"):
        (home, add, view, manage)[number]()
except sqlite3.Error:
    st.error("The catalogue database could not be read. Back up the database file and check it.")
markup('<footer><b>Together for a Greener Tomorrow</b><br>'
       'Elephant Conservation • AI Innovation • A Sustainable Future</footer>')
