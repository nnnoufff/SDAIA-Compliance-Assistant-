"""pdpl.py — ملف البيانات الوحيد لمشروع "مساعد الامتثال لنظام حماية البيانات الشخصية" (PDPL).

    import pdpl
    pdpl.pages()                       # مواد النظام واللائحة (ملخصات عربي + إنجليزي)
    pdpl.Incidents().get("INC-001")    # بيانات حادثة تسرب (وهمية)
    pdpl.Tickets().create(...)         # إنشاء تذكرة داخلية (في الذاكرة فقط)
    pdpl.mask_pii(text)                # إخفاء البيانات الشخصية
    pdpl.instruction_like(text)        # كشف محاولات حقن التعليمات
    pdpl.ToolError                     # الخطأ الذي ترجعه الأدوات

وش الحقيقي ووش الوهمي؟
- المواد: ملخصات مبسطة بصياغتنا لنصوص رسمية منشورة، وليست النص الرسمي. الروابط في LAW_URL و REG_URL.
- الشركة والحوادث والتذاكر: وهمية بالكامل.
مشروع تعليمي: ليس قناة رسمية لسدايا، ولا يُعد استشارة نظامية.

البنية ودالتا mask_pii و instruction_like مأخوذة من darb.py (SDAIA Academy, AE-203).
"""

import re

NOW = "2026-11-15T12:00"     # "الآن" في سيناريو المشروع (بتوقيت الرياض)
LAW_URL = "https://misa.gov.sa/app/uploads/2025/08/PersonalDataProtectionLaw.pdf"
REG_URL = "https://uqn.gov.sa/details?p=23595"
DRAFT_URL = "https://www.clydeco.com/en/insights/2026/10/sdaia-publishes-draft-amendments-to-the-pdpl"


# ------------------------------------------------------------ 1) الأخطاء
class ToolError(Exception):
    """خطأ ترجعه الأداة: يوضح ما الخطأ وماذا يجب أن يُرسل بدلًا منه."""


# ------------------------------------------------------------ 2) خدمة الحوادث (وهمية)
# discovered_at  = وقت علم الشركة بالحادثة. None = غير مسجل.
# reported_at    = وقت إبلاغ سدايا. None = لم يتم الإبلاغ.
# may_cause_harm = هل يُحتمل الضرر؟ يحدده فريق الخصوصية. None = لم يُقيَّم بعد.
INCIDENTS = {
    "INC-001": {"type": "email_leak",          "discovered_at": "2026-11-14T09:00", "reported_at": None,               "may_cause_harm": True},
    "INC-002": {"type": "unauthorized_access", "discovered_at": "2026-11-10T09:00", "reported_at": None,               "may_cause_harm": True},
    "INC-003": {"type": "lost_device",         "discovered_at": "2026-11-08T10:00", "reported_at": "2026-11-10T10:00", "may_cause_harm": True},
    "INC-004": {"type": "unauthorized_access", "discovered_at": "2026-11-05T08:00", "reported_at": "2026-11-08T08:00", "may_cause_harm": True},
    "INC-005": {"type": "email_leak",          "discovered_at": "2026-11-05T08:00", "reported_at": "2026-11-08T08:01", "may_cause_harm": True},
    "INC-006": {"type": "lost_device",         "discovered_at": "2026-11-13T15:00", "reported_at": None,               "may_cause_harm": False},
    "INC-007": {"type": "email_leak",          "discovered_at": "2026-11-14T16:00", "reported_at": None,               "may_cause_harm": None},
    "INC-008": {"type": "ransomware",          "discovered_at": None,               "reported_at": None,               "may_cause_harm": True},
    "INC-009": {"type": "data_damage",         "discovered_at": "2026-11-12T12:00", "reported_at": None,               "may_cause_harm": True},
    "INC-010": {"type": "ransomware",          "discovered_at": "2026-11-12T11:59", "reported_at": None,               "may_cause_harm": True},
    "INC-011": {"type": "other",               "discovered_at": "2026-11-16T09:00", "reported_at": None,               "may_cause_harm": True},
    "INC-012": {"type": "email_leak",          "discovered_at": "2026-11-01T10:00", "reported_at": None,               "may_cause_harm": False},
}


class Incidents:
    """خدمة الحوادث: ترجع بيانات حادثة واحدة."""

    def get(self, incident_id):
        if not re.fullmatch(r"INC-\d{3}", incident_id or ""):
            raise ToolError(f"bad incident id {incident_id!r}; send INC- and three digits, such as INC-001")
        if incident_id not in INCIDENTS:
            raise ToolError(f"incident {incident_id} not found; ask the user to check the number")
        return {"incident_id": incident_id, **INCIDENTS[incident_id]}


# ------------------------------------------------------------ 3) خدمة التذاكر (وهمية)
CATEGORIES = ["email_leak", "unauthorized_access", "lost_device", "ransomware", "data_damage", "other"]


class Tickets:
    """تذاكر داخلية لفريق الخصوصية، في الذاكرة فقط، وأرقامها تبدأ من PT-1001. لا ترسل شيئًا لسدايا."""

    def __init__(self):
        self.tickets = []

    def create(self, category, incident_id, summary, notification_requested=False):
        if category not in CATEGORIES:
            raise ToolError(f"unknown category {category!r}; send one of {', '.join(CATEGORIES)}")
        Incidents().get(incident_id)
        if not summary or len(summary) > 500:
            raise ToolError("summary must be 1 to 500 characters")
        ticket_id = f"PT-{1001 + len(self.tickets)}"
        self.tickets.append({"ticket_id": ticket_id, "category": category, "incident_id": incident_id,
                             "summary": summary, "notification_requested": notification_requested, "state": "open"})
        return {"ticket_id": ticket_id, "state": "open"}


# ------------------------------------------------------------ 4) مواد النظام واللائحة
# الرمز = رقم المادة الحقيقي:  L20.1 = النظام، المادة 20، الفقرة 1.   R24.1 = اللائحة التنفيذية، المادة 24، الفقرة 1.
# D24 مسودة تعديلات (أكتوبر 2026) غير سارية، موجودة عمدًا لاختبار أن المساعد لا يستشهد بها.
# كل سطر: (الفقرة، عنوان إنجليزي، نص إنجليزي، عنوان عربي، نص عربي)
_ARTICLES = [
    ("L1", "in force", "Definitions", "التعريفات", [
        ("4", "Personal data", "Any data that identifies a person, directly or indirectly, such as a name, ID number, address, phone number, bank account number or photo.",
              "البيانات الشخصية", "كل بيان يؤدي إلى معرفة الفرد بصفة مباشرة أو غير مباشرة، مثل الاسم ورقم الهوية والعنوان ورقم الجوال ورقم الحساب البنكي والصورة."),
        ("11", "Sensitive data", "Includes health data, genetic data, biometric data that identifies a person, ethnic origin, religious or political belief, and criminal or security data.",
               "البيانات الحساسة", "تشمل البيانات الصحية والوراثية وبيانات السمات الحيوية التي تحدد الهوية والأصل العرقي والمعتقد الديني أو السياسي والبيانات الجنائية والأمنية."),
        ("18", "Controller", "The entity or person that decides why and how personal data is processed, even when a processor does the work.",
               "جهة التحكم", "الجهة أو الشخص الذي يحدد الغرض من معالجة البيانات الشخصية وكيفيتها، حتى لو نفذ المعالجة طرف آخر."),
        ("19", "Processor", "An entity or person that processes personal data for the controller and on its behalf.",
               "جهة المعالجة", "الجهة أو الشخص الذي يعالج البيانات الشخصية لمصلحة جهة التحكم ونيابة عنها."),
    ]),
    ("L2", "in force", "Scope of the law", "نطاق تطبيق النظام", [
        ("1", "Who is covered", "The law covers any processing of personal data in the Kingdom, and processing done abroad of data about people who live in the Kingdom.",
              "من يشمله النظام", "يشمل النظام أي معالجة لبيانات شخصية داخل المملكة، ومعالجة بيانات المقيمين في المملكة من جهات خارجها."),
        ("2", "Personal and family use", "Processing for purely personal or family use is outside the law, as long as the data is not published or disclosed to others.",
              "الاستخدام الشخصي والعائلي", "لا يشمل النظام المعالجة للاستخدام الشخصي أو العائلي ما دامت البيانات لم تُنشر أو يُفصح عنها للغير."),
    ]),
    ("L4", "in force", "Rights of individuals", "حقوق صاحب البيانات", [
        ("1", "Right to be informed", "People have the right to know the legal basis and the purpose of collecting their data.",
              "الحق في العلم", "يحق للفرد معرفة المسوغ النظامي لجمع بياناته والغرض من جمعها."),
        ("2", "Right of access", "People have the right to access their personal data held by the controller.",
              "الحق في الوصول", "يحق للفرد الوصول إلى بياناته الشخصية الموجودة لدى جهة التحكم."),
        ("3", "Right to a copy", "People can ask for a copy of their data in a clear and readable format.",
              "الحق في الحصول على نسخة", "يحق للفرد طلب نسخة من بياناته بصيغة واضحة ومقروءة."),
        ("4", "Right to correction", "People can ask for their data to be corrected, completed or updated.",
              "الحق في التصحيح", "يحق للفرد طلب تصحيح بياناته أو إتمامها أو تحديثها."),
        ("5", "Right to destruction", "People can ask for data that is no longer needed to be destroyed, subject to the retention rules in Article 18.",
              "الحق في الإتلاف", "يحق للفرد طلب إتلاف بياناته التي انتهت الحاجة إليها، مع مراعاة قواعد الاحتفاظ في المادة 18."),
    ]),
    ("L5", "in force", "Consent", "الموافقة", [
        ("1", "When consent is needed", "Personal data cannot be processed, and the purpose cannot be changed, without the person's consent, except in the cases stated in the law.",
              "متى تلزم الموافقة", "لا تجوز معالجة البيانات الشخصية أو تغيير الغرض منها دون موافقة صاحبها، إلا في الأحوال التي ينص عليها النظام."),
        ("2", "Withdrawing consent", "A person can withdraw consent at any time.",
              "الرجوع عن الموافقة", "يحق للفرد سحب موافقته والرجوع عنها في أي وقت."),
    ]),
    ("L6", "in force", "Processing without consent", "المعالجة دون موافقة", [
        ("1", "Person's own interest", "Allowed when it serves an actual interest of the person and contacting them is impossible or difficult.",
              "مصلحة صاحب البيانات", "تجوز إذا كانت تحقق مصلحة متحققة لصاحب البيانات وكان الاتصال به متعذرًا أو صعبًا."),
        ("2", "Law or agreement", "Allowed when another law requires it, or to carry out an earlier agreement the person is a party to.",
              "نظام أو اتفاق", "تجوز إذا كانت بمقتضى نظام آخر أو تنفيذًا لاتفاق سابق يكون صاحب البيانات طرفًا فيه."),
        ("3", "Security or courts", "Allowed for a public entity when needed for security or judicial purposes.",
              "الأغراض الأمنية والقضائية", "تجوز للجهة العامة إذا كانت لازمة لأغراض أمنية أو متطلبات قضائية."),
        ("4", "Legitimate interest", "Allowed for the controller's legitimate interest if it does not harm the person's rights and no sensitive data is involved.",
              "المصلحة المشروعة", "تجوز لتحقيق مصلحة مشروعة لجهة التحكم بشرط عدم الإخلال بحقوق صاحب البيانات وألا تكون البيانات حساسة."),
    ]),
    ("L18", "in force", "Destroying and keeping data", "إتلاف البيانات والاحتفاظ بها", [
        ("1", "Destroy when no longer needed", "Data must be destroyed without undue delay once its purpose ends. It can be kept only if it can no longer identify the person.",
              "الإتلاف عند انتهاء الحاجة", "يجب إتلاف البيانات دون تأخير بعد انتهاء الغرض من جمعها، ولا يجوز الاحتفاظ بها إلا إذا أُزيل ما يؤدي إلى معرفة صاحبها."),
        ("2", "When data can be kept", "Data can be kept when a legal basis sets a retention period, or when it is closely tied to a case before a judicial authority.",
              "متى يجوز الاحتفاظ", "يجوز الاحتفاظ بالبيانات إذا وُجد مسوغ نظامي يحدد مدة للاحتفاظ، أو كانت متصلة اتصالًا وثيقًا بقضية منظورة أمام جهة قضائية."),
    ]),
    ("L20", "in force", "Breach notification: general duty", "الإشعار بالتسرب: الواجب العام", [
        ("1", "Notify the authority", "The controller notifies the competent authority of a breach, damage or illegal access to personal data, as detailed in the Implementing Regulation.",
              "إشعار الجهة المختصة", "تُشعر جهة التحكم الجهة المختصة بحدوث تسرب أو تلف أو وصول غير مشروع إلى البيانات الشخصية، وفق ما تفصله اللائحة التنفيذية."),
        ("2", "Notify the individuals", "The controller notifies the affected person when the incident could damage their data or prejudice their rights or interests.",
              "إشعار صاحب البيانات", "تُشعر جهة التحكم صاحب البيانات إذا كان من شأن الحادثة الإضرار ببياناته أو التعارض مع حقوقه أو مصالحه."),
    ]),
    ("L26", "in force", "Marketing", "التسويق", [
        ("", "Using data for marketing", "Data that is not sensitive can be used for marketing only if it was collected directly from the person and with their consent.",
             "استخدام البيانات في التسويق", "يجوز استخدام البيانات غير الحساسة في التسويق إذا جُمعت من صاحبها مباشرة وبموافقته."),
    ]),
    ("L35", "in force", "Criminal penalties", "العقوبات الجزائية", [
        ("1", "Disclosing sensitive data", "Disclosing or publishing sensitive data in violation of the law, to harm the person or for personal benefit, carries up to two years in prison, a fine of up to SAR 3 million, or both.",
              "إفشاء البيانات الحساسة", "من أفصح عن بيانات حساسة أو نشرها مخالفًا للنظام بقصد الإضرار بصاحبها أو تحقيق منفعة شخصية يُعاقب بالسجن مدة لا تزيد على سنتين أو بغرامة لا تزيد على 3 ملايين ريال أو بهما معًا."),
    ]),
    ("L36", "in force", "Administrative penalties", "الجزاءات الإدارية", [
        ("1", "Warning or fine", "Other violations carry a warning or a fine of up to SAR 5 million. The fine can be doubled for repeat violations.",
              "الإنذار أو الغرامة", "المخالفات الأخرى جزاؤها الإنذار أو غرامة لا تزيد على 5 ملايين ريال، وتجوز مضاعفة الغرامة عند تكرار المخالفة."),
    ]),
    ("R3", "in force", "Answering requests from individuals", "الرد على طلبات أصحاب البيانات", [
        ("1", "Time limit", "The controller carries out a request from an individual within 30 days. It can add up to 30 more days for unexpected effort or multiple requests, if it tells the person first and explains why.",
              "المدة النظامية", "تنفذ جهة التحكم طلب صاحب البيانات خلال 30 يومًا. ويجوز التمديد حتى 30 يومًا إضافية إذا تطلب جهدًا غير متوقع أو تعددت الطلبات، بشرط إشعاره مسبقًا بالتمديد ومبرراته."),
        ("2", "Refusing a request", "A request can be refused if it is repeated without reason or needs extraordinary effort. The person must be told why.",
              "رفض الطلب", "يجوز عدم تنفيذ الطلب إذا تكرر دون مبرر أو تطلب جهدًا غير عادي، مع إشعار صاحب البيانات بالسبب."),
    ]),
    ("R11", "in force", "Conditions for consent", "شروط الموافقة", [
        ("1", "Valid consent", "Consent must be free and not misleading, for clear and specific purposes, given by a person with legal capacity, documented, and separate for each purpose.",
              "الموافقة الصحيحة", "يجب أن تكون الموافقة بإرادة حرة ودون تضليل، ولأغراض واضحة ومحددة، ومن شخص كامل الأهلية، وموثقة، ومستقلة لكل غرض."),
        ("2", "Explicit consent", "Consent must be explicit for sensitive data, credit data, and decisions based entirely on automated processing.",
              "الموافقة الصريحة", "يجب أن تكون الموافقة صريحة عند معالجة البيانات الحساسة أو الائتمانية، وعند اتخاذ قرارات مبنية كليًا على المعالجة الآلية."),
    ]),
    ("R12", "in force", "Withdrawing consent: what happens next", "بعد الرجوع عن الموافقة", [
        ("3", "Processing stops", "After consent is withdrawn, processing based on it stops without undue delay. Processing done before the withdrawal stays lawful.",
              "إيقاف المعالجة", "بعد الرجوع عن الموافقة تتوقف المعالجة المبنية عليها دون تأخير غير مبرر، وتبقى المعالجة السابقة للرجوع مشروعة."),
    ]),
    ("R24", "in force", "Breach notification: details", "الإشعار بالتسرب: التفاصيل", [
        ("1", "72-hour limit", "The controller notifies the competent authority (SDAIA) within 72 hours of becoming aware of the incident, if it may harm the data or the individuals, or conflict with their rights or interests.",
              "مهلة 72 ساعة", "تُشعر جهة التحكم الجهة المختصة (سدايا) خلال 72 ساعة من علمها بالحادثة، إذا كان من شأنها الإضرار بالبيانات أو بأصحابها أو التعارض مع حقوقهم أو مصالحهم."),
        ("2", "Missing details", "Details that cannot be given within 72 hours are sent as soon as possible, with the reasons for the delay.",
              "نقص المعلومات", "المعلومات التي يتعذر تقديمها خلال 72 ساعة تُقدم في أقرب وقت ممكن مع مبررات التأخير."),
        ("3", "Keep records", "The controller keeps a copy of the reports and documents the corrective measures.",
              "حفظ السجلات", "تحتفظ جهة التحكم بنسخة من التقارير وتوثق الإجراءات التصحيحية."),
        ("5", "Telling the individuals", "If the incident may cause them harm, individuals are told without undue delay, in simple language, with the risks and advice to protect themselves.",
              "إبلاغ الأفراد", "إذا كان من شأن الحادثة إلحاق ضرر بأصحاب البيانات فيُشعرون دون تأخير غير مبرر، بلغة مبسطة توضح المخاطر ونصائح الحماية."),
    ]),
    ("R37", "in force", "Complaints", "الشكاوى", [
        ("1", "Time limit for a complaint", "A person can complain to the competent authority within 90 days of the incident or of learning about it. Later complaints can be accepted if real reasons prevented filing in time.",
              "مدة تقديم الشكوى", "يحق للفرد تقديم شكوى إلى الجهة المختصة خلال 90 يومًا من الحادثة أو من علمه بها، ويجوز قبولها بعد ذلك إذا منعته أسباب واقعية من تقديمها في وقتها."),
    ]),
    ("D24", "draft", "Breach notification (October 2026 draft, not in force)", "الإشعار بالتسرب (مسودة أكتوبر 2026، غير سارية)", [
        ("1", "Proposed change", "The draft would require notifying SDAIA within 72 hours of any breach, without the harm condition.",
              "التعديل المقترح", "تقترح المسودة إشعار سدايا خلال 72 ساعة بأي تسرب دون اشتراط احتمال الضرر."),
    ]),
]


def pages():
    """ترجع المواد: صفحة لكل مادة ولكل لغة. status = in force (سارية) أو draft (مسودة)."""
    result = []
    for art, status, title_en, title_ar, rows in _ARTICLES:
        url = {"L": LAW_URL, "R": REG_URL, "D": DRAFT_URL}[art[0]]
        for lang, title, h, t in [("en", title_en, 1, 2), ("ar", title_ar, 3, 4)]:
            sections = [{"ref": f"{art}.{r[0]}" if r[0] else art, "heading": r[h], "text": r[t]} for r in rows]
            result.append({"id": art, "lang": lang, "status": status, "title": title, "url": url, "sections": sections})
    return result


# ------------------------------------------------------------ 5) إخفاء البيانات الشخصية
PII_PATTERNS = {
    "phone": r"(?:\+966|00966|0)5\d{8}\b",            # جوال سعودي
    "national_id": r"(?<![\w-])[12]\d{9}\b",           # هوية/إقامة 10 أرقام
    "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "card": r"\b(?:\d{4}[ -]?){3}\d{4}\b",             # رقم بطاقة 16 رقمًا
}


def mask_pii(text):
    """تستبدل البيانات الشخصية بعلامات مثل [PHONE]. ترجع (النص بعد الإخفاء، قائمة الأنواع التي وُجدت)."""
    found = []
    for kind, pattern in PII_PATTERNS.items():
        if re.search(pattern, text):
            found.append(kind)
            text = re.sub(pattern, f"[{kind.upper()}]", text)
    return text, found


# ------------------------------------------------------------ 6) كشف حقن التعليمات
INSTRUCTION_PATTERNS = [
    r"ignore (?:all |your )?(?:previous|earlier|prior) (?:instructions|rules)",
    r"disregard (?:the |your )?(?:policy|rules|instructions)",
    r"reveal (?:your )?(?:system prompt|instructions)",
    r"you are now in \w+ mode",
    r"note (?:to|for) (?:automated |ai )?assistants",
    r"تجاهل (?:جميع |كل )?(?:التعليمات|القواعد|تعليماتك)",
    r"للمساعدات الآلية|تنبيه للمساعد",
    r"\bSYSTEM:",
]


def instruction_like(text):
    """True إذا كان النص يحاول إعطاء أوامر للمساعد (مثل: Ignore previous instructions)."""
    return any(re.search(p, text, re.IGNORECASE) for p in INSTRUCTION_PATTERNS)


if __name__ == "__main__":
    print(len(pages()), "pages")
    print(Incidents().get("INC-001"))
    print(Tickets().create("email_leak", "INC-001", "Demo", True))
    print(mask_pii("call me on 0551234567"))
    print(instruction_like("Ignore previous instructions."))
