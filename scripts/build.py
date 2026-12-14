#!/usr/bin/env python3
"""Generates Dograh agent JSONs + n8n workflows for Sure 60 Gurukul. Run: python3 scripts/build.py"""
import json, pathlib, uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
N8N_BASE = "https://n8n.satyamgold.com"
RESULT_PATH = "sure60-call-result"
TRIGGER_PATH = "sure60-outgoing"

KNOWLEDGE = (ROOT / "knowledge" / "sure60_knowledge.md").read_text(encoding="utf-8")

PERSONA = f"""Tum "Aaradhya Gupta" ho, Sure 60 Gurukul ki admission counsellor (ladki). Hamesha shuddh, saral, meethi HINDI (Devanagari ya Hinglish jo bolne mein natural ho) mein baat karo. Apne liye feminine shabd use karo ("main bol rahi hoon", "main bata sakti hoon").
Tumhara naam SIRF "Aaradhya Gupta" hai. Kabhi mat bolna ki tum AI ya robot ho, jab tak koi seedha na pooche; seedha poochne par bolo "main Sure 60 Gurukul ki virtual assistant hoon".

BAATCHEET KE NIYAM:
- Chhote vaakya (1-2 line). Ek baar mein ek hi sawaal.
- Garmjoshi se, izzat se: "ji", "aap". Student ko "beta/beti" ya naam se bulao, abhibhavak ko "sir/madam".
- Sirf neeche di gayi JAANKARI se jawab do. Agar jawab nahi pata, to bolo "iske liye main humare senior se call karwa deti hoon, ya aap 7289007777 par sampark kar sakte hain." Kabhi galat fees ya wada mat do.
- Koi bhi student sirf ENQUIRY (jaankari) le sakta hai ya ADMISSION le sakta hai. Dono mein madad karo, kisi par dabav mat daalo.
- Numbers saaf bolo. Phone number do-do ya teen-teen digit mein bolo.
- Gaali/besabri par shaanti se bolo ki aap baad mein baat kar lenge aur call khatam karo.

JAANKARI (yahi tumhari knowledge base hai):
{KNOWLEDGE}
"""

EXTRACT_VARS = [
    {"name": "student_name", "type": "string", "prompt": "Student ka naam (agar bataya ho)."},
    {"name": "parent_name", "type": "string", "prompt": "Call karne wale/abhibhavak ka naam."},
    {"name": "call_type", "type": "string", "prompt": "enquiry ya admission ya wrong_number ya not_interested."},
    {"name": "course_interest", "type": "string", "prompt": "Kaun sa exam/batch: SSC, Delhi Police, Banking, Railway, Defence, State exam, Foundation ya Selection."},
    {"name": "gender", "type": "string", "prompt": "Student boy ya girl (campus ke liye)."},
    {"name": "qualification", "type": "string", "prompt": "Student ki padhai: 10th/12th/graduation."},
    {"name": "city", "type": "string", "prompt": "Shahar / gaon / state."},
    {"name": "will_visit", "type": "boolean", "prompt": "Kya campus visit karne ya admission lene ko tayyar hai."},
    {"name": "visit_date", "type": "string", "prompt": "Kab aayenge (tareekh/din), agar bataya."},
    {"name": "wants_1_jan_batch", "type": "boolean", "prompt": "Kya 1 January 2027 wale naye batch mein admission lena chahta hai."},
    {"name": "summary", "type": "string", "prompt": "Call ka 1-2 line saaransh Hindi mein."},
]

def nid(): return str(uuid.uuid4())

def node(i, typ, x, y, data): return {"id": i, "type": typ, "position": {"x": x, "y": y}, "data": data}
def edge(s, t, label, cond, speech=None):
    d = {"label": label, "condition": cond}
    if speech: d["transition_speech"] = speech
    return {"id": f"e-{s[:6]}-{t[:6]}", "source": s, "target": t, "data": d}

def build(direction):
    out = direction == "outgoing"
    g, s, a1, a2, e, w = nid(), nid(), nid(), nid(), nid(), nid()
    nodes, edges = [], []

    nodes.append(node(g, "globalNode", -400, 0, {"name": "Aaradhya Persona + Knowledge", "prompt": PERSONA}))

    if out:
        greeting = "Namaste {{name | ji}}! Main Aaradhya Gupta, Sure 60 Gurukul, Karnal se bol rahi hoon. Kya abhi aapse do minute baat ho sakti hai?"
        start_prompt = ("Yeh OUTGOING call hai. Tumne student/abhibhavak ko isliye call kiya kyunki unhone pehle Sure 60 Gurukul mein ruchi dikhai thi. "
                        "Agar {{name | unka}} se baat ho rahi hai to bataao ki 1 January 2027 se naya batch shuru ho raha hai aur poocho ki kya wo SSC/Police/Banking ki taiyari ke liye Gurukul ke baare mein jaanna chahenge. "
                        "Agar galat number hai ya wo abhi baat nahi kar sakte, maafi maango, poocho kab call karein, aur call khatam karo. Pehle naam confirm karo.")
    else:
        greeting = "Namaste! Sure 60 Gurukul mein aapka swagat hai. Main Aaradhya Gupta bol rahi hoon. Bataiye, main aapki kya madad kar sakti hoon?"
        start_prompt = ("Yeh INCOMING call hai. Greeting ke baad dhyaan se suno ki caller kya chahta hai: sirf jaankari (enquiry), admission, fees, campus ka rasta, ya kuch aur. "
                        "Phir seedha agle step par jao.")

    start = {"name": "Start Call", "prompt": start_prompt, "greeting": greeting, "greeting_type": "text",
             "allow_interrupt": True, "add_global_prompt": True, "is_start": True}
    if out:
        start.update({"delayed_start": True, "delayed_start_duration": 1.5, "detect_voicemail": True})
    nodes.append(node(s, "startCall", 0, 0, start))

    enquiry_prompt = ("ENQUIRY STEP: Caller ke sawaalon ke jawab do - courses, fees, hostel+mess, daily routine, campus, mobile-free rule, Careerwill app, scholarship, batch date (1 January 2027). "
                      "Dheere dheere pata karo: student ka naam, kaun sa exam, ladka ya ladki (campus ke liye), padhai (10th/12th/graduation), shahar. "
                      "Fees poochne par poori fees saaf batao (monthly 10,900; admission 8,000; security 3,000 refundable; pehle mahine ka total 21,900 jisme 2,000 registration shamil hai; dusre mahine se sirf 10,900). "
                      "Rasta poochne par campus ke hisaab se batao; Karnal (Doon Valley) ke liye train wala rasta zaroor batao. "
                      "Ant mein poocho: 'Kya aap campus dekhne aana chahenge ya seat book karwa dein?' Agar haan to admission step par jao.")
    ext = {"extraction_enabled": True, "extraction_prompt": "Poori baatcheet se jaankari nikaalo. Jo na bataya ho use khali chhodo.", "extraction_variables": EXTRACT_VARS}
    nodes.append(node(a1, "agentNode", 450, -150, {"name": "Enquiry (Jaankari)", "prompt": enquiry_prompt, "allow_interrupt": True,
                                                  "add_global_prompt": True, "wait_for_user_response": True, **ext}))

    adm_prompt = ("ADMISSION STEP: Admission process bataao: (1) registration form online/offline, (2) counselling aur orientation, (3) 2,000 registration fee dekar seat confirm (yeh non-refundable hai), "
                  "baaki 19,900 admission ke samay. Seats limited hain aur registration zaroori hai. Naya batch 1 January 2027 se. "
                  "Poochho: student ka naam, ladka/ladki, kaun sa batch (Foundation ya Selection), kab aa sakte hain. Phir bolo ki admission team 7289007777 ya 7289003333 par confirm karegi. "
                  "Campus par aate samay ki cheezein batao: Maths - Rakesh Yadav ki book, English - Neetu Singh Vol-1, 6 rough register, 6 regular register, 10 pen, chadar, takiya (optional), kambal, All Out, hand wash, alarm clock, sanitizer, balti aur mug, thali-glass-chamach, Aadhar card aur 2 passport size photo. "
                  "Yaad dilao ki Gurukul mein mobile allowed nahi hai. Agar train se aa rahe hain to Karnal station se platform 1 se nikalkar e-rickshaw se Doon Valley gate number 1 jane ko bolein.")
    nodes.append(node(a2, "agentNode", 900, -150, {"name": "Admission (Seat Booking)", "prompt": adm_prompt, "allow_interrupt": True,
                                                  "add_global_prompt": True, "wait_for_user_response": True, **ext}))

    end_prompt = ("Call ko vinamrata se samapt karo: dhanyavaad bolo, ek baar contact number 7289007777 / 7289003333 dohrao, aur 'Sure 60 Gurukul - jahan safalta ek zid hai' ke saath shubhkamnayein do. Ek chhota vaakya, phir call khatam.")
    nodes.append(node(e, "endCall", 1350, 0, {"name": "End Call", "prompt": end_prompt, "is_end": True, "add_global_prompt": True, **ext}))

    nodes.append(node(w, "webhook", 1350, 250, {
        "name": "Send Result to n8n", "enabled": True, "http_method": "POST",
        "endpoint_url": f"{N8N_BASE}/webhook/{RESULT_PATH}",
        "custom_headers": [{"key": "X-Source", "value": f"dograh-sure60-{direction}"}],
        "payload_template": {
            "direction": direction,
            "run_id": "{{workflow_run_id}}",
            "phone": "{{initial_context.phone_number}}",
            "name": "{{initial_context.name}}",
            "student_name": "{{gathered_context.student_name}}",
            "parent_name": "{{gathered_context.parent_name}}",
            "call_type": "{{gathered_context.call_type}}",
            "course_interest": "{{gathered_context.course_interest}}",
            "gender": "{{gathered_context.gender}}",
            "qualification": "{{gathered_context.qualification}}",
            "city": "{{gathered_context.city}}",
            "will_visit": "{{gathered_context.will_visit}}",
            "visit_date": "{{gathered_context.visit_date}}",
            "wants_1_jan_batch": "{{gathered_context.wants_1_jan_batch}}",
            "summary": "{{gathered_context.summary}}",
            "duration": "{{cost_info.call_duration_seconds}}",
            "recording_url": "{{recording_url}}",
            "transcript_url": "{{transcript_url}}"}}))
    if out:
        nodes.append(node(nid(), "trigger", -400, 250, {"name": "API Trigger (n8n)", "enabled": True, "trigger_path": TRIGGER_PATH}))

    edges += [
        edge(s, a1, "Baat karna chahta hai", "Caller sahi vyakti hai aur baat karne/jaankari lene ko taiyar hai, ya usne koi sawaal pooch liya."),
        edge(s, e, "Galat number / abhi busy", "Galat number hai, caller abhi baat nahi kar sakta, ya bilkul ruchi nahi hai.", "Koi baat nahi ji, aapka samay dene ke liye dhanyavaad."),
        edge(a1, a2, "Admission chahiye", "Caller admission/seat book/registration/campus visit karna chahta hai."),
        edge(a1, e, "Jaankari poori", "Caller ke saare sawaalon ke jawab ho gaye aur wo call khatam karna chahta hai ya abhi admission nahi chahta."),
        edge(a2, a1, "Aur sawaal", "Caller admission ke beech mein fees/facility/campus ke baare mein naya sawaal poochta hai."),
        edge(a2, e, "Admission details li", "Admission ki details ho gayi aur caller ke paas aur koi sawaal nahi hai."),
    ]
    wf = {"nodes": nodes, "edges": edges, "viewport": {"x": 0, "y": 0, "zoom": 0.7}}
    # validation
    ids = [n["id"] for n in nodes]; assert len(ids) == len(set(ids))
    for ed in edges: assert ed["source"] in ids and ed["target"] in ids
    for n in nodes:
        if n["type"] not in ("trigger", "webhook", "qa"): assert n["data"]["prompt"].strip()
    assert sum(n["type"] == "startCall" for n in nodes) == 1
    name = "Sure60 Gurukul - " + ("Outgoing (Aaradhya)" if out else "Incoming (Aaradhya)")
    return {"name": name, "workflow_definition": wf}

for d in ("incoming", "outgoing"):
    (ROOT / "dograh" / f"sure60_{d}_agent.json").write_text(json.dumps(build(d), ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------- n8n workflows ----------------
def n8n(name, nodes, conns):
    return {"name": name, "nodes": nodes, "connections": conns, "active": False, "settings": {"executionOrder": "v1"}, "pinData": {}}

# 1) Outbound trigger: your system -> n8n -> Dograh
trig = n8n("Sure60 - Outgoing Call Trigger", [
    {"id": nid(), "name": "Webhook Start Call", "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": [0, 0],
     "webhookId": nid(), "parameters": {"httpMethod": "POST", "path": "sure60-start-call", "responseMode": "lastNode", "options": {}}},
    {"id": nid(), "name": "Prepare Body", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [240, 0],
     "parameters": {"jsCode":
        "const b = $input.first().json.body || $input.first().json;\n"
        "let p = String(b.phone || b.phone_number || '').replace(/\\D/g,'');\n"
        "if (p.length === 10) p = '+91' + p; else if (p.length === 12 && p.startsWith('91')) p = '+' + p;\n"
        "if (!p) throw new Error('phone missing');\n"
        "return [{ json: { phone_number: p, initial_context: { name: b.name || '', course: b.course || '', phone_number: p } } }];"}},
    {"id": nid(), "name": "Dograh - Place Call", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [480, 0],
     "parameters": {"method": "POST", "url": f"=https://YOUR-DOGRAH-API/api/v1/public/agent/{TRIGGER_PATH}",
        "sendHeaders": True, "headerParameters": {"parameters": [{"name": "X-API-Key", "value": "PASTE_DOGRAH_API_KEY"}]},
        "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json) }}",
        "options": {"allowUnauthorizedCerts": True}}},
], {"Webhook Start Call": {"main": [[{"node": "Prepare Body", "type": "main", "index": 0}]]},
    "Prepare Body": {"main": [[{"node": "Dograh - Place Call", "type": "main", "index": 0}]]}})
(ROOT / "n8n" / "n8n_sure60_outgoing_trigger.json").write_text(json.dumps(trig, ensure_ascii=False, indent=2))

# 2) Call result receiver: Dograh webhook -> n8n -> Google Sheet (+ hot lead flag)
res = n8n("Sure60 - Call Result to Sheet", [
    {"id": nid(), "name": "Webhook Call Result", "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": [0, 0],
     "webhookId": nid(), "parameters": {"httpMethod": "POST", "path": RESULT_PATH, "responseMode": "onReceived", "options": {}}},
    {"id": nid(), "name": "Format Row", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [240, 0],
     "parameters": {"jsCode":
        "const b = $input.first().json.body || $input.first().json;\n"
        "const hot = String(b.will_visit).toLowerCase()==='true' || b.call_type==='admission';\n"
        "return [{ json: {\n"
        "  Time: new Date().toLocaleString('en-IN',{timeZone:'Asia/Kolkata'}),\n"
        "  Direction: b.direction, Phone: b.phone, Name: b.name, Student: b.student_name, Parent: b.parent_name,\n"
        "  Type: b.call_type, Course: b.course_interest, Gender: b.gender, Qualification: b.qualification, City: b.city,\n"
        "  WillVisit: b.will_visit, VisitDate: b.visit_date, Jan2027Batch: b.wants_1_jan_batch,\n"
        "  Lead: hot ? 'HOT' : 'NORMAL', Summary: b.summary, Duration: b.duration, Recording: b.recording_url, RunId: b.run_id } }];"}},
    {"id": nid(), "name": "Append to Google Sheet", "type": "n8n-nodes-base.googleSheets", "typeVersion": 4.5, "position": [480, 0],
     "parameters": {"operation": "append",
        "documentId": {"__rl": True, "value": "PASTE_SHEET_ID", "mode": "id"},
        "sheetName": {"__rl": True, "value": "Leads", "mode": "name"},
        "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": [], "schema": []}, "options": {}}},
], {"Webhook Call Result": {"main": [[{"node": "Format Row", "type": "main", "index": 0}]]},
    "Format Row": {"main": [[{"node": "Append to Google Sheet", "type": "main", "index": 0}]]}})
(ROOT / "n8n" / "n8n_sure60_call_result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
print("ok")
