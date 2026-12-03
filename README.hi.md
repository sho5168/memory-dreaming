# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**एक प्लगइन जो one-memory से बने मेमोरी फ़ोल्डर को रात में व्यवस्थित करता है।** यह डायरी में छूटी हुई प्रविष्टियाँ भर देता है, सीखी हुई बातों को मेमोरी फ़ोल्डर में ले जाता है, डुप्लिकेट, बहुत बड़ी फ़ाइलों और विरोधाभासों की जाँच करता है, और विषय-सूची व इंडेक्स फिर से बनाता है (रात की व्यवस्था = "ड्रीमिंग")।

> [one-memory](https://github.com/sho5168/one-memory) के `dreaming` स्किल को अलग करके अकेले इंस्टॉल करने योग्य बनाया गया है। इसमें बातचीत के दौरान मेमोरी पढ़ना/लिखना, पहली सेटिंग और हुक नहीं हैं। यह **सिर्फ़ रात की व्यवस्था** वाला घटक है। (निर्देश स्वयं जापानी में लिखे हैं।)

> अनुवाद सूचना: जापानी [README.md](README.md) मूल संस्करण है। यह पाठ उसका अनुवाद है और थोड़ा पीछे रह सकता है।

## यह क्या करता है

![रात की व्यवस्था का क्रम: डायरी भरना, सीखी बातें ले जाना, सफ़ाई, समीक्षा-नोट लिखना, इंडेक्स और boot.md फिर से बनाना, रिपोर्ट](docs/images/nightly-pass.svg)

`skills/dreaming/SKILL.md` के अनुसार एजेंट ये काम करता है:

1. **छूटा हुआ भरना**: डायरी के "लॉग" खंड में जो बातचीतें नहीं हैं, उन्हें स्थानीय बातचीत-लॉग से खोजकर जोड़ना (`scripts/diary_backfill.py`; केवल Claude Code; पूरी बातचीत कभी सहेजी नहीं जाती)
2. **सीखी हुई बातें ले जाना**: डायरी के लॉग से `profile/` और ऐसे ही फ़ोल्डरों में (निजी बातें कभी नहीं ले जाई जातीं)
3. **सफ़ाई**: डुप्लिकेट मिलाना, बहुत बड़ी फ़ाइलें बाँटना, विरोधाभास चिह्नित करना, निर्णय-लॉग की पुरानी पंक्तियाँ मासिक फ़ाइलों में ले जाना, सिंक-टकराव की प्रतियाँ मिलाना और हर डिवाइस की बही को जोड़ना (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`)। यह फ़ाइलें नहीं हटाता और मौजूदा पंक्तियाँ नहीं छोड़ता; विरोधाभास ठीक नहीं किए जाते, समीक्षा-नोट में लिखे जाते हैं
4. विषय-सूची, `.agent/boot.md` और `.agent/build/` को **फिर से बनाना** (`memory_boot.py`, `memory_compile.py`)

## पूर्व-आवश्यकताएँ

- **one-memory से बना मेमोरी फ़ोल्डर** (वही संरचना: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...)। यह प्लगइन फ़ोल्डर नहीं बनाता; इसके लिए one-memory का "सेटिंग शुरू करें" इस्तेमाल करें
- Python 3.9 या उससे ऊपर (सिर्फ़ मानक लाइब्रेरी; कुछ अतिरिक्त इंस्टॉल नहीं करना)
- फ़ोल्डर की जगह one-memory की तरह ही पढ़ी जाती है: `~/.work-agent/config.json` में `vault`, या पर्यावरण चर `WORK_AGENT_VAULT`

## इंस्टॉल (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

इसके बाद "`dreaming の手順で夜間の整理をして`" कहें, तो यह तुरंत एक बार चल जाएगा। Codex, Cursor और Antigravity के मैनिफ़ेस्ट (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`) भी शामिल हैं, पर जाँच मुख्यतः Claude Code में हुई है।

## हर रात चलाना

प्लगइन में घड़ी नहीं है। डेस्कटॉप ऐप के नियमित कार्यों में अनुरोध-वाक्य "`dreaming の手順で夜間の整理をして`" को हर दिन 3:00 (डिफ़ॉल्ट) पर दर्ज करें। **रात का नियमित कार्य केवल एक PC पर लगाएँ** (कई PC पर एक साथ व्यवस्था करने से सिंक-टकराव बनते हैं)। बनाने का तरीका, अनुमतियाँ और जाँच के लिए [docs/scheduling.md](docs/scheduling.md) (जापानी) देखें।

## one-memory से संबंध (नेस्टेड)

**one-memory में इस प्लगइन का `dreaming` स्किल और स्क्रिप्ट शामिल हैं** (one-memory = memory-dreaming + बाक़ी सब), इसलिए one-memory इस्तेमाल करने वालों को यह प्लगइन नहीं चाहिए। जिन्हें सिर्फ़ रात की व्यवस्था चाहिए, वे इसे अकेले इंस्टॉल करें। **दोनों में से केवल एक इंस्टॉल करें**: दोनों होने पर एक ही नाम के दो `dreaming` स्किल हो जाते हैं (ऐसे में memory-dreaming हटा दें)। रात का नियमित कार्य भी दो बार न बनाएँ। एक स्तर और बाहर, **personal-work-agent में one-memory शामिल है** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, तीन स्तर)। तीनों में से केवल एक इंस्टॉल करें।

![नेस्टेड संबंध: personal-work-agent में one-memory शामिल है, और one-memory में memory-dreaming (dreaming स्किल और साझा स्क्रिप्ट)। भीतर की रिपॉज़िटरी मूल स्रोत है और sync_dreaming.py व sync_one_memory.py से बाहर की ओर कॉपी होती है। तीनों में से केवल एक इंस्टॉल करें](docs/images/nested.svg)

**यह रिपॉज़िटरी मूल स्रोत है।** dreaming की प्रक्रिया और यहाँ की स्क्रिप्ट यहीं सुधारी जाती हैं। one-memory में उतारने के लिए one-memory के चेकआउट में `python tools/sync_dreaming.py --from <इस रिपॉज़िटरी का पाथ>` चलाएँ (one-memory में शामिल प्रतियाँ सीधे न बदलें)। बाहरी प्लगइन जो जोड़ना चाहे, वह यहाँ की साझा स्क्रिप्ट में नहीं जाता; वह तय किए गए छोटे विस्तार-बिंदुओं (`scripts/memory_extension.py`; अनुबंध [docs/extension.md](docs/extension.md) में) से जोड़ा जाता है।

## संरचना

| पाथ | विषय-वस्तु |
|---|---|
| `skills/dreaming/SKILL.md` | रात की व्यवस्था की प्रक्रिया |
| `skills/dreaming/references/` | पढ़ने-लिखने के नियम (`memory-conventions`) और विषय-सूची का प्रारूप (`memory-index`)। one-memory की प्रक्रिया जैसी ही सामग्री |
| `scripts/` | प्रक्रिया द्वारा बुलाए जाने वाले औज़ार (सिर्फ़ मानक लाइब्रेरी)। मूल स्रोत यहीं है (one-memory में शामिल होता है) |
| `templates/`・`examples/sample-vault/` | परीक्षणों में काम आने वाले न्यूनतम टेम्पलेट और नमूना (काल्पनिक मेमोरी फ़ोल्डर) |
| `docs/scheduling.md` | नियमित चलाने की सेटिंग |

## विकास

```
python -X utf8 -m unittest discover -s tests -v
```

`skills/dreaming/` और `scripts/` का मूल स्रोत यही रिपॉज़िटरी है। इन्हें यहीं सुधारें, फिर one-memory में `tools/sync_dreaming.py` चलाकर शामिल प्रतियाँ अपडेट करें।

## लाइसेंस

MIT ([LICENSE](LICENSE))
