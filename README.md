# Sure 60 Gurukul - AI Calling (Dograh + n8n)

Agent ka naam: **Aaradhya Gupta** (Hindi). Incoming + Outgoing dono. Naya batch: **1 January 2027**.

## Files
| File | Kahan paste/upload karna hai |
|---|---|
| `dograh/sure60_incoming_agent.json` | Dograh > Voice Agents > **Upload Agent Definition** |
| `dograh/sure60_outgoing_agent.json` | Dograh > Voice Agents > **Upload Agent Definition** |
| `n8n/n8n_sure60_outgoing_trigger.json` | n8n > Create workflow > ... menu > **Import from File** |
| `n8n/n8n_sure60_call_result.json` | n8n > Import from File |
| `knowledge/sure60_knowledge.md` | Fees, campus, routine, saamaan list (prompt mein pehle se shamil hai; badalna ho to yahan edit karke `python3 scripts/build.py` chalayein) |

## Step 1 - Dograh mein agents banayein
1. Dograh kholein > **Voice Agents** > **Upload Agent Definition** > `sure60_incoming_agent.json` chunein. Phir `sure60_outgoing_agent.json`.
2. **Telephony** mein apna provider (Twilio/Vonage/Telnyx/Plivo...) aur number jodein. Incoming agent ko us number se jodein (agent ke settings mein inbound number assign).
3. **Models** mein LLM/STT/TTS chunein. Hindi ke liye aisa STT/TTS lein jo Hindi support kare, aur TTS voice **female** rakhein.
4. Outgoing agent kholein > **API Trigger** node par click karke **UUID/path** dekhein (file mein `sure60-outgoing` set hai, aap chahein to wahi rakhein).
5. **Developers > API Keys** se ek API key banayein.
6. Dono agents mein **Webhook node** ka URL check karein: `https://n8n.satyamgold.com/webhook/sure60-call-result`
7. **Publish** karein (production trigger sirf published version chalata hai). Pehle **Test Audio** se baat karke check karein.

## Step 2 - n8n mein workflows import karein
1. `n8n_sure60_call_result.json` import karein. Google Sheet node mein apna credential chunein aur `PASTE_SHEET_ID` badlein. Sheet ka tab naam `Leads` rakhein, pehli row mein headers: Time, Direction, Phone, Name, Student, Parent, Type, Course, Gender, Qualification, City, WillVisit, VisitDate, Jan2027Batch, Lead, Summary, Duration, Recording, RunId. Workflow **Activate** karein.
2. `n8n_sure60_outgoing_trigger.json` import karein. "Dograh - Place Call" node mein:
   - URL: `https://<aapka-dograh-api>/api/v1/public/agent/sure60-outgoing`
   - `X-API-Key`: Dograh ki API key
   Activate karein.
3. Call lagane ke liye:
```
curl -X POST https://n8n.satyamgold.com/webhook/sure60-start-call \
  -H "Content-Type: application/json" \
  -d '{"phone":"9876543210","name":"Rahul","course":"SSC CGL"}'
```
(Aap Google Sheet/CSV se bhi loop chala sakte hain, ya Dograh **Campaigns** mein CSV upload karke bulk calls.)

## Satyam Gold band karna
Dograh mein purane agents (`SG - ... v2`) ko **Archive** karein, aur n8n mein "SATYAM GOLD - Call Wala" workflow ko **Deactivate** karein. (Maine inhe chhua nahi hai.)

## Aaradhya kya karti hai
- **Enquiry**: courses, fees, hostel/mess, routine, campus, scholarship, 1 Jan 2027 batch.
- **Admission**: process, fees (2,000 registration + 19,900 = 21,900 pehle mahine, phir 10,900), kya saamaan lana hai.
- **Rasta**: Karnal station par **platform 1** se niklein > e-rickshaw > **Doon Valley gate no. 1**.
- Call khatam hone par sab details (naam, course, shahar, visit karenge ya nahi) n8n ke through Google Sheet mein, admission/visit wale **HOT** lead.

## Dhyan dein
- Brochure mein admission fee 7,000 hai, lekin fee poster mein 8,000 hai. Maine **8,000** (latest) liya hai. Alag ho to `knowledge/sure60_knowledge.md` badlein.
- Kuch Dograh fields aapke version (v1.51) mein thode alag ho sakte hain. Agar upload par error aaye to error text bhej dein.
- API key aur Sheet ID file mein placeholder hain; asli key GitHub par daalein hi nahi.
