import streamlit as st
import streamlit.components.v1 as components
import json
import os
import base64
import random
import time
import hmac
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
import requests
from cryptography.fernet import Fernet, InvalidToken

# ==========================================
# 1. SEITEN-KONFIGURATION & ZEITZONE
# ==========================================
st.set_page_config(
    page_title="S-Life",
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
# 2. ÜBERGEORDNETES DESIGN (PASTELL-TÜRKIS & GOLD)
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;1,600&family=Quicksand:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Quicksand', sans-serif;
}

/* Smartphone Container Optimierung */
.block-container {
    max-width: 480px !important;
    padding-top: 1.2rem !important;
    padding-bottom: 4rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}

/* Pastell Türkis Hintergrund */
.stApp {
    background: linear-gradient(180deg, #D8F3F0 0%, #E6F8F6 100%);
}

/* Header mit S-Life oben links & Gold-Unterstrich */
.slife-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    border-bottom: 2px solid #D4AF37;
    padding-bottom: 8px;
    margin-bottom: 14px;
}
.slife-logo {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    font-weight: 700;
    color: #B8860B;
    letter-spacing: 1px;
    text-shadow: 0 1px 2px rgba(212, 175, 55, 0.25);
}
.slife-date {
    font-size: 0.85rem;
    color: #4A7C77;
    font-weight: 600;
}

/* Goldene Karten / Rahmen */
.gold-card {
    background: rgba(255, 255, 255, 0.88);
    border: 2px solid #D4AF37;
    border-radius: 16px;
    padding: 18px 16px;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(212, 175, 55, 0.15);
}

/* Spruch des Tages in Gold zentriert */
.quote-label {
    text-align: center;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #C59B27;
    margin-bottom: 6px;
    font-weight: 700;
}
.quote-text {
    font-family: 'Playfair Display', serif;
    font-style: italic;
    text-align: center;
    font-size: 1.18rem;
    line-height: 1.5;
    color: #B8860B;
    font-weight: 600;
}

/* Überschriften mit goldenem Unterstrich */
.gold-section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.25rem;
    color: #1D3C3A;
    border-bottom: 2px solid #D4AF37;
    display: inline-block;
    padding-bottom: 3px;
    margin-top: 8px;
    margin-bottom: 14px;
}

/* Navigation Tabs / Radio Styling im Header */
div[role="radiogroup"] {
    display: flex;
    justify-content: space-between;
    background: rgba(255, 255, 255, 0.75);
    border: 1.5px solid #D4AF37;
    border-radius: 12px;
    padding: 4px;
    margin-bottom: 18px;
}
div[role="radiogroup"] > label {
    flex: 1;
    text-align: center;
    justify-content: center;
    padding: 6px 4px !important;
    border-radius: 9px;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
}

/* Anschaffungen Karten */
.wish-selected {
    background: linear-gradient(135deg, #FFFDF5 0%, #FFF8DC 100%);
    border: 3px solid #D4AF37;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 10px;
    box-shadow: 0 0 15px rgba(212, 175, 55, 0.4);
}
.wish-disabled {
    background: rgba(235, 240, 240, 0.6);
    border: 1.5px dashed #B0BEC5;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 10px;
    color: #8E9E9C;
    opacity: 0.6;
}
.wish-active {
    background: #FFFFFF;
    border: 1.5px solid #D4AF37;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 10px;
}

/* Buttons */
.stButton > button, .stFormSubmitButton > button {
    border: 1.5px solid #D4AF37 !important;
    border-radius: 10px !important;
    background: linear-gradient(135deg, #FFFDF5 0%, #F9EFAF 100%) !important;
    color: #5C4305 !important;
    font-weight: 700 !important;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    box-shadow: 0 0 10px rgba(212, 175, 55, 0.5) !important;
}

/* Goldenes Funkeln Overlay beim Abhaken */
@keyframes sparkleBurst {
    0% { transform: translate(-50%, -50%) scale(0.3); opacity: 1; }
    50% { transform: translate(-50%, -50%) scale(1.2); opacity: 1; }
    100% { transform: translate(-50%, -50%) scale(1.8); opacity: 0; }
}
.sparkle-banner {
    position: fixed;
    top: 40%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 9999;
    pointer-events: none;
    text-align: center;
    animation: sparkleBurst 1.3s ease-out forwards;
}
.sparkle-stars {
    font-size: 3.2rem;
    text-shadow: 0 0 18px #FFD700, 0 0 32px #D4AF37;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. PASSWORTSCHUTZ & SCHLÜSSEL-PRÜFUNG
# ==========================================
def check_password() -> bool:
    if st.session_state.get("authenticated"):
        return True

    st.markdown("""
    <div class="gold-card" style="text-align:center; margin-top: 2rem;">
        <div class="slife-logo" style="margin-bottom: 6px;">✨ S-Life ✨</div>
        <div style="color:#4A7C77; font-size:0.95rem;">Dein persönlicher Begleiter.<br>Bitte gib dein Passwort ein:</div>
    </div>
    """, unsafe_allow_html=True)

    secret_pwd = st.secrets.get("APP_PASSWORD", "")
    if not secret_pwd:
        st.error("Bitte hinterlege `APP_PASSWORD` in den Streamlit Secrets, um den Login zu aktivieren.")
        return False

    with st.form("login_form"):
        pwd_input = st.text_input("Passwort / PIN", type="password", placeholder="Passwort eingeben...")
        submit_login = st.form_submit_button("Entsperren ✨", use_container_width=True)
        if submit_login:
            if hmac.compare_digest(pwd_input, str(secret_pwd)):
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("Das Passwort ist leider nicht korrekt.")
    return False

if not check_password():
    st.stop()

# Prüfe, ob ein gültiger Fernet-Verschlüsselungsschlüssel hinterlegt ist
def get_cipher() -> Fernet:
    raw_key = st.secrets.get("ENCRYPTION_KEY", "")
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
# 4. ALLE 200 SPRÜCHE FÜR SOPHIE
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

def get_quote_of_the_day() -> tuple[int, str]:
    # Startdatum: Heiligabend (24.12.2026), aktualisiert täglich um 00:00 Uhr deutscher Zeit
    anchor = date(2026, 12, 24)
    delta_days = (get_today() - anchor).days
    idx = delta_days % len(QUOTES)
    return idx + 1, QUOTES[idx]

# ==========================================
# 5. VERSCHLÜSSELTE DATENSPEICHERUNG (GITHUB + LOKAL)
# ==========================================
DATA_FILE = "slife_data.enc"

DEFAULT_DATA = {
    "todos": [],
    "journal": {},
    "dog": {
        "is_sick": False,
        "recovery_streak": 0,
        "last_checked_date": "",
        "today_trick": "toy"
    },
    "wishlist": []
}

def encrypt_payload(data: dict) -> str:
    raw_bytes = json.dumps(data, ensure_ascii=False).encode("utf-8")
    return CIPHER.encrypt(raw_bytes).decode("utf-8")

def decrypt_payload(token_str: str) -> dict:
    decrypted_bytes = CIPHER.decrypt(token_str.strip().encode("utf-8"))
    return json.loads(decrypted_bytes.decode("utf-8"))

def load_data() -> dict:
    # 1. Aus GitHub laden (verschlüsselt)
    if "GITHUB_TOKEN" in st.secrets and "GITHUB_REPO" in st.secrets:
        token = st.secrets["GITHUB_TOKEN"]
        repo = st.secrets["GITHUB_REPO"]
        url = f"https://api.github.com/repos/{repo}/contents/{DATA_FILE}"
        headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
        try:
            r = requests.get(url, headers=headers, timeout=8)
            if r.status_code == 200:
                encrypted_str = base64.b64decode(r.json()["content"]).decode("utf-8")
                st.session_state["gh_sha"] = r.json()["sha"]
                data = decrypt_payload(encrypted_str)
                for k, v in DEFAULT_DATA.items():
                    data.setdefault(k, v)
                return data
        except InvalidToken:
            st.error("Entschlüsselungsfehler: Der `ENCRYPTION_KEY` passt nicht zur gespeicherten Datei `slife_data.enc`.")
            st.stop()
        except Exception:
            pass

    # 2. Lokaler Fallback (verschlüsselt)
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = decrypt_payload(f.read())
                for k, v in DEFAULT_DATA.items():
                    data.setdefault(k, v)
                return data
        except InvalidToken:
            st.error("Entschlüsselungsfehler bei lokaler Datei `slife_data.enc`.")
            st.stop()
        except Exception:
            pass

    return json.loads(json.dumps(DEFAULT_DATA))

def save_data(data: dict):
    st.session_state["app_data"] = data
    encrypted_str = encrypt_payload(data)

    # Lokal verschlüsselt ablegen
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            f.write(encrypted_str)
    except Exception:
        pass

    # Auf GitHub verschlüsselt synchronisieren
    if "GITHUB_TOKEN" in st.secrets and "GITHUB_REPO" in st.secrets:
        token = st.secrets["GITHUB_TOKEN"]
        repo = st.secrets["GITHUB_REPO"]
        url = f"https://api.github.com/repos/{repo}/contents/{DATA_FILE}"
        headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
        encoded = base64.b64encode(encrypted_str.encode("utf-8")).decode("utf-8")
        payload = {
            "message": f"Sync encrypted S-Life state ({get_today_str()})",
            "content": encoded
        }
        sha = st.session_state.get("gh_sha")
        if not sha:
            try:
                r_get = requests.get(url, headers=headers, timeout=5)
                if r_get.status_code == 200:
                    sha = r_get.json().get("sha")
            except Exception:
                pass
        if sha:
            payload["sha"] = sha
        try:
            r_put = requests.put(url, headers=headers, json=payload, timeout=8)
            if r_put.status_code in (200, 201):
                st.session_state["gh_sha"] = r_put.json()["content"]["sha"]
        except Exception:
            pass

if "app_data" not in st.session_state:
    st.session_state["app_data"] = load_data()

data = st.session_state["app_data"]

# ==========================================
# 6. LOGIK-CHECKS: HUND & ANSCHAFFUNGSLISTE
# ==========================================
def evaluate_dog_health(data: dict):
    """Wird 3 Tage in Folge kein Tagebuch gemacht -> Hund wird krank.
    Dann braucht es 5 Tage in Folge Einträge, damit er wieder gesund wird."""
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
    """Entfernt Gegenstände automatisch, die 3 Monate nicht ausgewählt wurden."""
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

# Goldenes Funkeln abspielen, falls gerade abgehakt
if st.session_state.get("trigger_sparkle"):
    st.markdown("""
    <div class="sparkle-banner">
        <div class="sparkle-stars">✨🌟✨<br>💛✨💛</div>
    </div>
    """, unsafe_allow_html=True)
    st.session_state["trigger_sparkle"] = False

# ==========================================
# 7. HEADER & LAYER-NAVIGATION
# ==========================================
today_formatted = get_today().strftime("%d.%m.%Y")
st.markdown(f"""
<div class="slife-header">
    <div class="slife-logo">S-Life</div>
    <div class="slife-date">✨ {today_formatted}</div>
</div>
""", unsafe_allow_html=True)

layer = st.radio(
    "Navigation",
    ["✨ Startseite", "🐶 3-Min Tagebuch", "🛍️ Anschaffungen"],
    horizontal=True,
    label_visibility="collapsed"
)

# ==========================================
# LAYER 1: STARTSEITE (SPRUCH & NOTIZENLISTE)
# ==========================================
if layer == "✨ Startseite":
    q_num, q_text = get_quote_of_the_day()
    st.markdown(f"""
    <div class="gold-card">
        <div class="quote-label">✨ Spruch des Tages #{q_num} ✨</div>
        <div class="quote-text">„{q_text}“</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="gold-section-title">Meine Aufgaben & Notizen</div>', unsafe_allow_html=True)

    with st.expander("➕ Neue Aufgabe (mit Teilaufgaben) hinzufügen", expanded=False):
        with st.form("add_todo_form", clear_on_submit=True):
            task_title = st.text_input("Hauptaufgabe", placeholder="z. B. Weihnachtsgeschenke einpacken")
            subtasks_raw = st.text_area(
                "Teilaufgaben (optional – eine pro Zeile)",
                placeholder="Geschenkpapier besorgen\nSchleifenband schneiden\nKarten schreiben",
                height=90
            )
            submitted = st.form_submit_button("Zur Liste hinzufügen ✨")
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
        st.info("Alles erledigt! Füge oben eine neue Aufgabe hinzu. ✨")
    else:
        for todo in list(data["todos"]):
            with st.container():
                col_text, col_check = st.columns([0.84, 0.16])
                with col_text:
                    st.markdown(f"**🔸 {todo['title']}**")
                with col_check:
                    if st.checkbox("✓", key=f"chk_{todo['id']}", label_visibility="collapsed"):
                        data["todos"] = [t for t in data["todos"] if t["id"] != todo["id"]]
                        save_data(data)
                        st.session_state["trigger_sparkle"] = True
                        st.rerun()

                for sub in list(todo.get("subtasks", [])):
                    scol_text, scol_check = st.columns([0.84, 0.16])
                    with scol_text:
                        st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;↳ *{sub['text']}*")
                    with scol_check:
                        if st.checkbox("✓", key=f"chk_{sub['id']}", label_visibility="collapsed"):
                            todo["subtasks"] = [s for s in todo["subtasks"] if s["id"] != sub["id"]]
                            save_data(data)
                            st.session_state["trigger_sparkle"] = True
                            st.rerun()

                st.markdown("<hr style='margin:6px 0 12px 0; border:0; border-top:1px solid #D4AF37; opacity:0.4;'>", unsafe_allow_html=True)

# ==========================================
# LAYER 2: 3-MINUTEN TAGEBUCH & ANIMIERTER HUND
# ==========================================
elif layer == "🐶 3-Min Tagebuch":
    today_str = get_today_str()
    has_entry_today = today_str in data["journal"]
    is_sick = data["dog"].get("is_sick", False)
    rec_streak = data["dog"].get("recovery_streak", 0)
    just_fed = st.session_state.pop("just_fed_dog", False)

    if is_sick:
        if just_fed or has_entry_today:
            dog_mode = "sick_half_bone"
        else:
            dog_mode = "sick_sad"
    else:
        if just_fed:
            dog_mode = "eat_and_play"
        elif has_entry_today:
            dog_mode = data["dog"].get("today_trick", "toy")
        else:
            dog_mode = "excited_greet"

    trick_choice = data["dog"].get("today_trick", "toy")

    dog_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{
            margin: 0; padding: 0; background: transparent;
            font-family: 'Quicksand', sans-serif;
            display: flex; justify-content: center;
        }}
        .dog-stage {{
            width: 100%; max-width: 430px; height: 185px;
            background: linear-gradient(180deg, #FFFDF7 0%, #F3FBF9 100%);
            border: 2px solid #D4AF37; border-radius: 18px;
            position: relative; overflow: hidden;
            display: flex; flex-direction: column;
            align-items: center; justify-content: center;
            box-sizing: border-box;
            box-shadow: 0 4px 12px rgba(212,175,55,0.18);
        }}
        .status-text {{
            font-size: 13px; font-weight: 700; color: #1D3C3A;
            margin-top: 6px; text-align: center; padding: 0 12px;
        }}
        .sub-badge {{
            font-size: 11px; color: #B8860B; margin-top: 2px; font-weight: 600;
        }}
        @keyframes wagFast {{
            0%, 100% {{ transform: rotate(-22deg); }}
            50% {{ transform: rotate(24deg); }}
        }}
        @keyframes happyBounce {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-8px); }}
        }}
        @keyframes spinTail {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        @keyframes standUp {{
            0%, 100% {{ transform: translateY(0) rotate(0deg); }}
            50% {{ transform: translateY(-10px) rotate(-12deg); }}
        }}
        @keyframes breatheSlow {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.03); }}
        }}
        @keyframes munchBone {{
            0%, 100% {{ transform: scale(1) rotate(0deg); }}
            50% {{ transform: scale(0.85) rotate(-8deg); }}
        }}
        .tail-happy {{
            transform-origin: 65px 72px;
            animation: wagFast 0.28s infinite ease-in-out;
        }}
        .dog-bounce {{ animation: happyBounce 0.55s infinite ease-in-out; }}
        .dog-chase {{ transform-origin: 100px 68px; animation: spinTail 1.3s infinite linear; }}
        .dog-maennchen {{ transform-origin: 100px 90px; animation: standUp 1.1s infinite ease-in-out; }}
        .dog-sleep {{ animation: breatheSlow 2.4s infinite ease-in-out; }}
        .bone-anim {{ animation: munchBone 0.45s infinite ease-in-out; transform-origin: center; }}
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

        function getDogSVG(state) {{
            let bodyClass = "";
            let tailClass = "tail-happy";
            let eyeMarkup = '<circle cx="114" cy="46" r="3.5" fill="#2C221E"/><circle cx="128" cy="46" r="3.5" fill="#2C221E"/><circle cx="115" cy="45" r="1.2" fill="#FFF"/>';
            let mouthMarkup = '<path d="M 117 56 Q 122 62 127 56" stroke="#2C221E" stroke-width="2" fill="none"/><path d="M 120 59 Q 122 66 125 59" fill="#FF8A9B"/>';
            let earLeft = '<ellipse cx="103" cy="45" rx="7" ry="13" transform="rotate(15 103 45)" fill="#C68B59"/>';
            let extraProps = '';
            let dogColor = "#E6B17E";

            if (state === "excited") {{
                bodyClass = "dog-bounce";
                extraProps = '<text x="142" y="32" font-size="16">💛</text><text x="42" y="36" font-size="14">✨</text>';
            }} else if (state === "eating") {{
                bodyClass = "dog-bounce";
                extraProps = '<g class="bone-anim"><rect x="142" y="64" width="22" height="7" rx="3" fill="#FFF8E7" stroke="#C59B27" stroke-width="1.5"/><circle cx="141" cy="64" r="4.5" fill="#FFF8E7" stroke="#C59B27" stroke-width="1.5"/><circle cx="141" cy="71" r="4.5" fill="#FFF8E7" stroke="#C59B27" stroke-width="1.5"/><circle cx="165" cy="64" r="4.5" fill="#FFF8E7" stroke="#C59B27" stroke-width="1.5"/><circle cx="165" cy="71" r="4.5" fill="#FFF8E7" stroke="#C59B27" stroke-width="1.5"/></g>';
            }} else if (state === "toy") {{
                bodyClass = "dog-bounce";
                extraProps = '<circle cx="154" cy="80" r="10" fill="#FF6F91" stroke="#D4AF37" stroke-width="2"/><path d="M 147 75 Q 154 85 161 75" stroke="#FFF" stroke-width="1.5" fill="none"/>';
            }} else if (state === "sleep") {{
                bodyClass = "dog-sleep";
                tailClass = "";
                eyeMarkup = '<path d="M 110 47 Q 114 50 118 47" stroke="#2C221E" stroke-width="2" fill="none"/><path d="M 124 47 Q 128 50 132 47" stroke="#2C221E" stroke-width="2" fill="none"/>';
                mouthMarkup = '<path d="M 118 56 Q 122 58 126 56" stroke="#2C221E" stroke-width="2" fill="none"/>';
                extraProps = '<text x="142" y="34" font-size="14" fill="#B8860B" font-weight="bold">Zzz...</text>';
            }} else if (state === "chase") {{
                bodyClass = "dog-chase";
                extraProps = '<text x="148" y="35" font-size="15">🌀</text>';
            }} else if (state === "maennchen") {{
                bodyClass = "dog-maennchen";
                extraProps = '<text x="145" y="30" font-size="16">🐾✨</text>';
            }} else if (state === "sick_sad" || state === "sick_half_bone") {{
                tailClass = "";
                dogColor = "#D7C4B0";
                earLeft = '<ellipse cx="101" cy="51" rx="6" ry="14" transform="rotate(5 101 51)" fill="#A98467"/>';
                eyeMarkup = '<circle cx="114" cy="48" r="3" fill="#2C221E"/><circle cx="128" cy="48" r="3" fill="#2C221E"/><path d="M 109 42 L 118 45" stroke="#2C221E" stroke-width="1.8"/><path d="M 133 42 L 124 45" stroke="#2C221E" stroke-width="1.8"/>';
                mouthMarkup = '<path d="M 116 60 Q 122 54 128 60" stroke="#2C221E" stroke-width="2" fill="none"/>';
                extraProps = '<text x="138" y="34" font-size="15">🤒💧</text>';
                if (state === "sick_half_bone") {{
                    extraProps += '<g><rect x="144" y="76" width="13" height="6" rx="2" fill="#FFF8E7" stroke="#A89F91" stroke-width="1.5"/><circle cx="143" cy="76" r="4" fill="#FFF8E7" stroke="#A89F91" stroke-width="1.5"/><circle cx="143" cy="82" r="4" fill="#FFF8E7" stroke="#A89F91" stroke-width="1.5"/></g>';
                }}
            }}

            return `
            <svg width="210" height="105" viewBox="0 0 210 105">
                <ellipse cx="100" cy="92" rx="52" ry="7" fill="rgba(212,175,55,0.18)"/>
                <g class="${{bodyClass}}">
                    <path class="${{tailClass}}" d="M 65 70 Q 46 52 52 42" stroke="#C68B59" stroke-width="7" stroke-linecap="round" fill="none"/>
                    <ellipse cx="90" cy="72" rx="28" ry="17" fill="${{dogColor}}"/>
                    <rect x="70" y="82" width="8" height="12" rx="4" fill="#C68B59"/>
                    <rect x="82" y="83" width="8" height="11" rx="4" fill="${{dogColor}}"/>
                    <rect x="102" y="83" width="8" height="11" rx="4" fill="#C68B59"/>
                    <rect x="112" y="82" width="8" height="12" rx="4" fill="${{dogColor}}"/>
                    <path d="M 105 60 Q 116 68 124 59" stroke="#D4AF37" stroke-width="4" fill="none"/>
                    <circle cx="120" cy="48" r="18" fill="${{dogColor}}"/>
                    ${{earLeft}}
                    <ellipse cx="136" cy="45" rx="6" ry="12" transform="rotate(-15 136 45)" fill="#C68B59"/>
                    ${{eyeMarkup}}
                    <ellipse cx="122" cy="52" rx="4" ry="2.8" fill="#2C221E"/>
                    ${{mouthMarkup}}
                </g>
                ${{extraProps}}
            </svg>`;
        }}

        const scene = document.getElementById("scene-svg");
        const caption = document.getElementById("caption");
        const badge = document.getElementById("badge");

        const trickLabels = {{
            "toy": "Er hat seinen Knochen verputzt und spielt vergnügt mit seinem Spielzeugball! 🎾",
            "sleep": "Satt und glücklich macht er jetzt ein gemütliches Nickerchen. 💤",
            "chase": "Voller Energie jagt er fröhlich seinen eigenen Schwanz! 🌀",
            "maennchen": "Er macht stolz Männchen für dich! 🐾"
        }};

        if (mode === "excited_greet") {{
            scene.innerHTML = getDogSVG("excited");
            caption.innerText = "Dein kleiner Begleiter freut sich riesig, dich zu sehen! 🐶💛";
            badge.innerText = "Schreib deinen heutigen Eintrag, um ihm seinen Knochen zu geben.";
        }} else if (mode === "eat_and_play") {{
            scene.innerHTML = getDogSVG("eating");
            caption.innerText = "Mmmh, Knochen-Zeit! Er verputzt genüsslich seine Belohnung... 🦴✨";
            badge.innerText = "Danke für deinen heutigen Eintrag!";
            setTimeout(() => {{
                scene.innerHTML = getDogSVG(trick);
                caption.innerText = trickLabels[trick] || trickLabels["toy"];
            }}, 3200);
        }} else if (["toy", "sleep", "chase", "maennchen"].includes(mode)) {{
            scene.innerHTML = getDogSVG(mode);
            caption.innerText = trickLabels[mode];
            badge.innerText = "Heutiger Eintrag gespeichert ✨";
        }} else if (mode === "sick_sad") {{
            scene.innerHTML = getDogSVG("sick_sad");
            caption.innerText = "Oh nein... dein kleiner Hund ist krank und schaut ganz traurig. 🥺";
            badge.innerText = `Pflege ihn gesund: ${{recStreak}} / 5 Tage in Folge Tagebuch geschrieben`;
        }} else if (mode === "sick_half_bone") {{
            scene.innerHTML = getDogSVG("sick_half_bone");
            caption.innerText = "Er hat seinen Knochen heute nur halb aufgegessen und ruht sich aus... 🥺🦴";
            badge.innerText = `Genesung läuft: ${{recStreak}} / 5 Tage in Folge geschafft!`;
        }}
    </script>
    </body>
    </html>
    """
    components.html(dog_html, height=200)

    existing = data["journal"].get(today_str, {})

    st.markdown('<div class="gold-section-title">Mein Morgen-Journal</div>', unsafe_allow_html=True)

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

        save_journal = st.form_submit_button("✨ Eintrag speichern & Knochen füttern 🦴")

        if save_journal:
            if not any([g1.strip(), g2.strip(), g3.strip(), dankbar.strip(), stolz.strip(), ziel.strip()]):
                st.warning("Bitte fülle mindestens ein Feld aus, bevor du speicherst.")
            else:
                was_already_saved = today_str in data["journal"]
                data["journal"][today_str] = {
                    "grund_1": g1.strip(),
                    "grund_2": g2.strip(),
                    "grund_3": g3.strip(),
                    "dankbar": dankbar.strip(),
                    "stolz": stolz.strip(),
                    "ziel": ziel.strip()
                }
                if not was_already_saved:
                    data["dog"]["today_trick"] = random.choice(["toy", "sleep", "chase", "maennchen"])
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
            label_prefix = "📅 Aktueller Monat: " if ym == current_ym else "📖 "
            with st.expander(f"{label_prefix}{format_month_de(ym)} ({len(dates_in_month)} Einträge)", expanded=False):
                for d_key in dates_in_month:
                    entry = data["journal"][d_key]
                    d_nice = date.fromisoformat(d_key).strftime("%d.%m.%Y")
                    st.markdown(f"""
                    <div class="gold-card" style="padding:12px 14px; margin-bottom:10px;">
                        <div style="color:#B8860B; font-weight:700; margin-bottom:6px;">✨ {d_nice}</div>
                        <div><b>Schöner Tag weil:</b> 1) {entry.get('grund_1','-')} | 2) {entry.get('grund_2','-')} | 3) {entry.get('grund_3','-')}</div>
                        <div><b>Dankbar für:</b> {entry.get('dankbar','-')}</div>
                        <div><b>Stolz auf gestern:</b> {entry.get('stolz','-')}</div>
                        <div><b>Tagesziel:</b> {entry.get('ziel','-')}</div>
                    </div>
                    """, unsafe_allow_html=True)

# ==========================================
# LAYER 3: LISTE FÜR ANSCHAFFUNGEN
# ==========================================
elif layer == "🛍️ Anschaffungen":
    st.markdown('<div class="gold-section-title">Meine Wunsch- & Anschaffungsliste</div>', unsafe_allow_html=True)
    st.caption("Gönn dir jeden Monat genau eine besondere Sache. Nicht ausgewählte Wünsche verschwinden nach 3 Monaten automatisch.")

    with st.form("wishlist_form", clear_on_submit=True):
        col_name, col_price = st.columns([0.65, 0.35])
        with col_name:
            w_name = st.text_input("Was möchtest du dir kaufen?", placeholder="z. B. Neuer Kuschelpullover")
        with col_price:
            w_price = st.number_input("Preis (€)", min_value=0.0, step=1.0, format="%.2f")
        add_wish = st.form_submit_button("➕ Auf die Liste setzen")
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
        st.success(f"✨ Du hast dir für **{format_month_de(curr_month)}** bereits deinen Wunsch erfüllt! Im nächsten Monat werden die übrigen Wünsche wieder freigeschaltet.")

    if not data["wishlist"]:
        st.info("Deine Wunschliste ist aktuell leer.")
    else:
        for item in data["wishlist"]:
            created_date = date.fromisoformat(item["created_at"])
            days_left = max(0, 92 - (get_today() - created_date).days)
            price_str = f"{item['price']:.2f} €".replace(".", ",")

            if item.get("chosen_month") == curr_month:
                st.markdown(f"""
                <div class="wish-selected">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:700; font-size:1.08rem; color:#B8860B;">👑 {item['name']}</span>
                        <span style="font-weight:700; color:#B8860B;">{price_str}</span>
                    </div>
                    <div style="font-size:0.8rem; color:#8A6D1C; margin-top:4px;">✨ Deine Wahl für {format_month_de(curr_month)}!</div>
                </div>
                """, unsafe_allow_html=True)
            elif chosen_this_month is not None:
                st.markdown(f"""
                <div class="wish-disabled">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:600;">🔒 {item['name']}</span>
                        <span>{price_str}</span>
                    </div>
                    <div style="font-size:0.75rem; margin-top:4px;">Wieder wählbar ab nächstem Monat (noch {days_left} Tage auf der Liste)</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="wish-active">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:700; color:#1D3C3A;">✨ {item['name']}</span>
                        <span style="font-weight:700; color:#B8860B;">{price_str}</span>
                    </div>
                    <div style="font-size:0.75rem; color:#5C7A77; margin-top:3px;">Verfällt automatisch in {days_left} Tagen</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"💛 Diesen Monat gönnen: {item['name']}", key=f"buy_{item['id']}", use_container_width=True):
                    item["chosen_month"] = curr_month
                    save_data(data)
                    st.session_state["trigger_sparkle"] = True
                    st.rerun()
