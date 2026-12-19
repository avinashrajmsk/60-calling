# Sure 60 Gurukul - AI Calling (Dograh + n8n)

Agent ka naam: **Aaradhya Gupta** (Hindi). Incoming + Outgoing dono. Naya batch: **6 January 2027** (Budhwar).

## Files
| File | Kahan paste/upload karna hai |
|---|---|
| `dograh/sure60_incoming_agent.json` | Dograh > Voice Agents > **Upload Agent Definition** |
| `dograh/sure60_outgoing_agent.json` | Dograh > Voice Agents > **Upload Agent Definition** |
| `n8n/n8n_sure60_outgoing_trigger.json` | n8n > Create workflow > ... menu > **Import from File** |
| `n8n/n8n_sure60_call_result.json` | n8n > Import from File |
| `knowledge/sure60_knowledge.md` | Fees, campus, routine, saamaan list (prompt mein pehle se shamil hai; badalna ho to yahan edit karke `python3 scripts/build.py` chalayein) |

## Step 1 - Dograh mein agents banayein

### Upload kyun fail ho raha tha (jo pata chala aur jo badla)
Dograh ka upload dialog server ke `create/definition` API ko call karta hai. Maine Dograh ke asli code (v1.51, v1.55, latest main) ke validators se purani files check kiye: **JSON structure aur graph valid tha**, yaani file ka format galat nahi tha. Isliye pakka karan sirf aapke server ka error dekh kar hi bataya ja sakta hai. Sabse sambhavit karan:
- Outgoing file mein **API Trigger node** (`sure60-outgoing`) tha. Trigger path poore server par unique hota hai, to pehle se maujood ya adhoori upload se bacha hua path hone par server reject karta hai (409).
- Login session expire (401) - dialog band nahi hota ya page wapas aa jata hai.

Is liye maine: trigger node **hata diya** (ab conflict nahi), edges mein `type: custom` joda, aur ek script `scripts/upload_to_dograh.py` di jo API se upload karke **asli error text** dikhati hai. Kyunki incoming file mein trigger node pehle bhi nahi tha, agar woh bhi fail ho to neeche ka Network-tab / script wala error mujhe bhej dein, main turant theek kar dunga.

### Upload karne ka tareeka
1. Dograh > **Voice Agents** > **Upload Agent Definition** > `dograh/sure60_incoming_agent.json` chunein ("Select File" button se; drag-drop sirf `.json` ko hi lega). Phir `sure60_outgoing_agent.json`.
2. Agar abhi bhi nahi ho raha: browser mein **F12 > Network** kholein, upload karein, `create/definition` request par click karke **Response** dekhein - wahan exact wajah likhi hoti hai. Ya terminal se:
```
export DOGRAH_URL=https://<aapka-dograh-backend>     # jaise http://localhost:8000
export DOGRAH_API_KEY=<Developers > API Keys se>
python3 scripts/upload_to_dograh.py
```
Yeh script asli error text print karti hai (401 = API key galat, 422 = definition mein galti, 409 = naam/path conflict).
3. Common wajah: **login session expire** ho gaya ho (401). Dograh page refresh karke dobara login karein, phir upload karein. Agar Dograh `http://IP:3010` par chal raha hai to usi URL se kholein jisse login kiya tha.

### Upload ke baad setup
1. **Telephony** mein provider (Twilio/Vonage/Telnyx/Plivo/Exotel...) aur number jodein. Incoming agent ko us number se jodein (number ke settings mein inbound workflow = Incoming agent).
2. **Models** mein LLM/STT/TTS chunein. Hindi ke liye aisa STT/TTS lein jo Hindi support kare, TTS voice **female** rakhein.
3. Outgoing agent kholein > upar **Agent UUID copy** karein (copy icon). Yeh n8n mein lagega (neeche Step 2).
4. **Developers > API Keys** se ek API key banayein.
5. Dono agents mein **Webhook node** ka URL check karein: `https://n8n.satyamgold.com/webhook/sure60-call-result`
6. **Publish** karein (production API sirf published version chalata hai). Pehle **Test Audio / Web Call** se baat karke check karein.

## Step 2 - n8n mein workflows import karein
1. `n8n_sure60_call_result.json` import karein. Google Sheet node mein apna credential chunein aur `PASTE_SHEET_ID` badlein. Sheet ka tab naam `Leads` rakhein, pehli row mein headers: Time, Direction, Phone, Name, Student, Parent, Type, Course, Gender, Qualification, City, WillVisit, VisitDate, NewBatch, Lead, Summary, Duration, Recording, RunId. Workflow **Activate** karein.
2. `n8n_sure60_outgoing_trigger.json` import karein. "Dograh - Place Call" node mein:
   - URL: `https://<aapka-dograh-api>/api/v1/public/agent/workflow/<OUTGOING_AGENT_UUID>` (UUID Step 1 ke point 3 se; `PASTE_OUTGOING_AGENT_UUID` ki jagah)
   - `X-API-Key`: Dograh ki API key
   Activate karein.
3. Call lagane ke liye:
```
curl -X POST https://n8n.satyamgold.com/webhook/sure60-start-call \
  -H "Content-Type: application/json" \
  -d '{"phone":"9876543210","name":"Rahul","course":"SSC CGL"}'
```
(Aap Google Sheet/CSV se bhi loop chala sakte hain, ya Dograh **Campaigns** mein CSV upload karke bulk calls; CSV mein `phone_number` column zaroori hai, `name`/`course` extra columns agent ko mil jayenge.)

## Satyam Gold band karna
Dograh mein purane agents (`SG - ... v2`) ko **Archive** karein, aur n8n mein "SATYAM GOLD - Call Wala" workflow ko **Deactivate** karein. (Maine inhe chhua nahi hai.)

## Aaradhya kya karti hai
- **Enquiry**: courses, fees, hostel/mess, routine, campus, scholarship, 6 Jan 2027 batch.
- **Admission**: process, fees (2,000 registration + 19,900 = 21,900 pehle mahine, phir 10,900), kya saamaan lana hai.
- **Rasta**: Karnal station par **platform 1** se niklein > e-rickshaw > **Doon Valley gate no. 1**.
- Call khatam hone par sab details (naam, course, shahar, visit karenge ya nahi) n8n ke through Google Sheet mein, admission/visit wale **HOT** lead.

## Dhyan dein
- Brochure mein admission fee 7,000 hai, lekin fee poster mein 8,000 hai. Maine **8,000** (latest) liya hai. Alag ho to `knowledge/sure60_knowledge.md` badlein.
- Agar upload par phir bhi error aaye to Network tab / `upload_to_dograh.py` ka error text bhej dein.
- API key aur Sheet ID file mein placeholder hain; asli key GitHub par daalein hi nahi.

## Naya batch: 6 January 2027
Agent ke saare prompts, knowledge base, greeting aur extraction mein ab **6 January 2027** hai. Tareekh badalni ho to `knowledge/sure60_knowledge.md` aur `scripts/build.py` mein badal kar `python3 scripts/build.py` chalayein, phir Dograh mein dobara upload karein (purana agent Archive kar dein). Google Sheet mein column ka naam ab **NewBatch** hai (pehle Jan2027Batch tha) - sheet ki pehli row mein header badal dein.

## n8n - tezi se checklist
1. n8n > Workflows > **Add workflow** > upar `...` menu > **Import from file** > `n8n/n8n_sure60_call_result.json` > Google Sheets credential chunein, `PASTE_SHEET_ID` badlein > **Active** ON.
2. Dobara import `n8n/n8n_sure60_outgoing_trigger.json` > "Dograh - Place Call" node mein URL (agent UUID ke saath) aur `X-API-Key` bharein > **Active** ON.
3. Test: upar wala `curl` chalayein; Dograh mein Runs mein call dikhni chahiye, call khatam hone par Sheet mein row aani chahiye.
