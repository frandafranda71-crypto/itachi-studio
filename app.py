import os
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro", "gemini-2.5-flash"]

SYSTEM_PROMPT = """
أنت مخرج ومؤلف محتوى محترف متخصص في ريلز فيسبوك ويوتيوب شورتس (9:16) بنبرة شخصية إيتاشي أوتشيها (عميقة، هادئة، حزينة، حكيمة، بدون صراخ أو مبالغة).
عندما يعطيك المستخدم فكرة ومدة الفيديو، أخرج النتيجة مرتبة بدقة في 4 أقسام واضحة:

1) 🎙️ سكريبت التعليق الصوتي (جاهز لـ ElevenLabs):
- نص عربي فصيح قصير ومؤثر يناسب المدة المطلوبة.
- تشكيل خفيف وانتقائي فقط للكلمات التي قد تُقرأ خطأ، بدون وقفات طويلة متقطعة ليكون الإلقاء سلساً مع الموسيقى (مثل لحن Senya).

2) 🎬 خطة المونتاج بالثواني (CapCut 9:16):
- قسّم الفيديو إلى مشاهد بالثواني (مثلاً 0:00 - 0:03 هوك بصري...).
- لكل مشهد اذكر: اللقطة، النص الظاهر على الشاشة (أبيض وذهبي)، والمؤثر الصوتي (SFX).

3) 🎨 برومبتات الفيديو/الصور (9:16 بالإنجليزية):
- 3 برومبتات إنجليزية احترافية جاهزة للنسخ في Kling AI / Veo / Midjourney.
- المواصفات: vertical 9:16 full-bleed, edge-to-edge, 8K, Ufotable and Makoto Shinkai cinematic dark low-key lighting, obsidian negative space for text, NO black bars, NO borders, NO text, NO watermarks.

4) 📝 النشر والتفاعل:
- وصف قصير يجذب الحفظ والمشاركة.
- تعليق مثبت يفتح باب التفاعل.
- 6 هاشتاغات قوية ومناسبة.
"""

def generate_with_gemini(idea, duration):
    if not GEMINI_API_KEY:
        return None, "مفتاح GEMINI_API_KEY غير مضاف في إعدادات Render."
    prompt = f"الفكرة: {idea}\nالمدة المطلوبة: {duration} ثانية."
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.8}
    }
    last_err = ""
    for model in MODELS:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            r = requests.post(url, json=payload, timeout=30)
            if r.status_code == 200:
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                return text, None
            last_err = f"{model} ({r.status_code}): {r.text[:150]}"
        except Exception as e:
            last_err = str(e)
    return None, f"خطأ Gemini: {last_err}"

HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>استوديو إيتاشي 9:16</title>
<style>
  body { background:#09090d; color:#f1f1f5; font-family:Tahoma,sans-serif; margin:0; padding:16px; }
  .card { max-width:650px; margin:auto; background:#12121a; border:1px solid #262636; border-radius:16px; padding:18px; }
  h2 { margin-top:0; color:#e63946; text-align:center; }
  textarea, select, button { width:100%; box-sizing:border-box; border-radius:10px; padding:12px; margin-top:10px; font-size:15px; }
  textarea, select { background:#1a1a26; color:#fff; border:1px solid #2e2e42; }
  button { background:#c1121f; color:#fff; border:none; font-weight:bold; cursor:pointer; }
  button:disabled { opacity:0.6; }
  .out { white-space:pre-wrap; background:#0d0d14; border:1px solid #262636; border-radius:12px; padding:14px; margin-top:16px; line-height:1.8; font-size:14px; display:none; }
  .copy-btn { background:#2a2a3d; margin-top:10px; display:none; }
</style>
</head>
<body>
<div class="card">
  <h2>🦅 استوديو ريلز إيتاشي (9:16)</h2>
  <textarea id="idea" rows="3" placeholder="اكتب فكرة الفيديو هنا... (مثال: الصمت عند الخذلان، بر الوالدين، جبر الخواطر)"></textarea>
  <select id="dur">
    <option value="15">مدة الفيديو: 15 ثانية (سريع للانتشار)</option>
    <option value="20">مدة الفيديو: 20 ثانية (متوازن)</option>
    <option value="30">مدة الفيديو: 30 ثانية (عميق)</option>
  </select>
  <button id="btn" onclick="gen()">✨ توليد السكريبت والمونتاج والبرومبتات</button>
  <button id="copyBtn" class="copy-btn" onclick="copyText()">📋 نسخ النتيجة بالكامل</button>
  <div id="out" class="out"></div>
</div>
<script>
async function gen(){
  const idea = document.getElementById('idea').value.trim();
  const dur = document.getElementById('dur').value;
  if(!idea) return alert('اكتب فكرة الفيديو أولاً');
  const btn = document.getElementById('btn');
  const out = document.getElementById('out');
  const copyBtn = document.getElementById('copyBtn');
  btn.disabled = true; btn.innerText = '⏳ جاري الإخراج...';
  out.style.display = 'none'; copyBtn.style.display = 'none';
  try {
    const res = await fetch('/generate', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({idea, duration: dur})
    });
    const data = await res.json();
    if(data.ok){
      out.innerText = data.result;
      out.style.display = 'block';
      copyBtn.style.display = 'block';
    } else {
      alert(data.error || 'حدث خطأ');
    }
  } catch(e){ alert('تعذر الاتصال بالسيرفر'); }
  btn.disabled = false; btn.innerText = '✨ توليد السكريبت والمونتاج والبرومبتات';
}
function copyText(){
  navigator.clipboard.writeText(document.getElementById('out').innerText);
  alert('✅ تم النسخ بنجاح!');
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/generate", methods=["POST"])
def generate():
    body = request.get_json(force=True)
    idea = (body.get("idea") or "").strip()
    duration = body.get("duration") or "15"
    if not idea:
        return jsonify({"ok": False, "error": "يرجى كتابة الفكرة"}), 400
    text, err = generate_with_gemini(idea, duration)
    if err:
        return jsonify({"ok": False, "error": err}), 500
    return jsonify({"ok": True, "result": text})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
