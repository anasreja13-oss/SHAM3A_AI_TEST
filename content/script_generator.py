"""Turns challenges into scenes and YouTube metadata."""
import random

STYLE = {
    "numbers": {"name": "تحدي الأرقام", "hook": ["هل عقلك أسرع من الآلة؟", "لغز أرقام لا يحله المتسرعون!"],
                "reveal": "العدد الصحيح هو", "cta": "اكتب في التعليقات: كم ثانية احتجت؟"},
    "riddle": {"name": "لغز الشمعة", "hook": ["أشعل شمعة تفكيرك!", "لغز قديم، فهل تعرف حله؟"],
               "reveal": "الحل هو", "cta": "اكتب لغزاً تتحدى به الآخرين في التعليقات"},
    "quiz": {"name": "سؤال الأذكياء", "hook": ["اختبر معلوماتك الآن!", "سؤال يكشف قوة ثقافتك!"],
             "reveal": "الإجابة الصحيحة هي", "cta": "كم إجابة صحيحة حققت؟ شاركنا نتيجتك"},
    "odd_one": {"name": "من المختلف؟", "hook": ["واحد فقط لا ينتمي إلى المجموعة!", "دقق جيداً، هناك دخيل!"],
                "reveal": "المختلف هو", "cta": "هل اكتشفته قبل انتهاء الوقت؟ أخبرنا"},
    "cipher": {"name": "شفرة الآلة", "hook": ["تحدي الذكاء الاصطناعي: فك الشفرة!", "الآلة أخفت كلمة، فهل تكشفها؟"],
               "reveal": "الكلمة السرية هي", "cta": "اكتب كلمة مشفرة بالطريقة نفسها في التعليقات"},
}
LETTERS = ["أ", "ب", "ج", "د"]


def build_scenes(kind, challenges, fmt, think_seconds):
    style = STYLE[kind]
    rng = random.Random(challenges[0]["fingerprint"])
    total = len(challenges)
    opening = rng.choice(style["hook"])
    if total > 1:
        opening += f" معك {total} أسئلة، احسب نقاطك."
    scenes = [{"kind": "intro", "title": style["name"], "text": opening, "narration": opening}]
    for number, ch in enumerate(challenges, 1):
        spoken = ch["question"]
        if ch["type"] == "numbers":
            spoken += " " + "، ".join(ch["items"][:-1])
        if ch["type"] != "numbers" or fmt == "long":
            spoken += " الخيارات: " + "، ".join(ch["options"]) + "."
        common = {"challenge": ch, "number": number, "total": total}
        scenes.append({"kind": "question", "narration": spoken, **common})
        scenes.append({"kind": "countdown", "narration": "", "seconds": think_seconds, **common})
        reveal = f"{style['reveal']}: {ch['answer']}."
        if ch["explanation"]:
            reveal += f" {ch['explanation']}."
        scenes.append({"kind": "reveal", "narration": reveal, **common})
    closing = style["cta"] + ". ولا تنس الاشتراك في قناة شمعة."
    scenes.append({"kind": "outro", "title": "شمعة", "text": style["cta"], "narration": closing})
    return scenes


def build_metadata(kind, challenges, fmt, day):
    style = STYLE[kind]
    first = challenges[0]
    if len(challenges) > 1:
        title = f"{style['name']}: {len(challenges)} أسئلة، كم ستحقق؟ | {day}"
    elif kind == "numbers":
        title = f"{style['name']}: {'، '.join(first['items'])} | هل تعرف؟"
    elif kind == "cipher":
        title = f"{style['name']}: فك الشفرة {' '.join(first['items'])}"
    elif kind == "odd_one":
        title = f"{style['name']} {'، '.join(first['options'])}"
    else:
        title = f"{style['name']}: {first['question']}"
    if fmt == "short":
        title = title[:88] + " #Shorts"
    description = (f"{style['name']} من قناة شمعة.\n{style['cta']}.\n\n"
                   "التعليق الصوتي مولّد آلياً.\n\n"
                   f"#ألغاز #تحدي #ذكاء #شمعة\nرمز الحلقة: SH-{day.replace('-', '')}")
    tags = ["شمعة", "ألغاز", "تحدي", "أسئلة ذكاء", "معلومات", style["name"], "ذكاء اصطناعي"]
    return {"title": title[:100].replace("<", "").replace(">", ""), "description": description, "tags": tags}
