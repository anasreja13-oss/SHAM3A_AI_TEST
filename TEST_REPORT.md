# تقرير الاختبارات (TEST)

التاريخ: 2026-12-23. اختبارات pytest الآلية: 25 ناجح، 0 فاشل.

| الاختبار | النتيجة | ملاحظة |
|---|---|---|
| 1 بنية المجلدات | نجح | test_structure_and_assets |
| 2 ملفات Python | نجح | ترجمة كل الملفات |
| 3 استيراد المكتبات | نجح | test_all_python_compiles_and_imports |
| 4 الإعدادات | نجح | test_settings_validation |
| 5 قاعدة البيانات | نجح | ضمن اختبار الإنتاج الكامل |
| 6 توليد الأفكار | نجح | 400 تحدٍّ لكل نوع |
| 7 منع التكرار | نجح | test_duplicates_are_never_reused |
| 8 السيناريو | نجح | قصير وطويل |
| 9 التحقق من الإجابات | نجح | يشمل رفض إجابات خاطئة. بنك الأسئلة نفسه لم يراجعه طرف ثانٍ |
| 10 Edge-TTS | **لم يُختبر** | خادم الخدمة محجوب في بيئة البناء. اختُبر فقط الانتقال إلى eSpeak NG |
| 11 الموارد الصوتية | نجح | توليد الملفات الـ18 وفك ترميزها. الخطوط نُزّلت من google/fonts |
| 12 دمج الموسيقى والمؤثرات | نجح | فحص مستوى الصوت آلياً. لم يُقيَّم بالأذن |
| 13 المشاهد | نجح | إنتاج فعلي وفحص إطارات بصرياً |
| 14 FFmpeg | نجح | الإصدار 6.1 |
| 15 فيديو فعلي | نجح | 5 قصيرة 1080×1920، وطويل واحد 1920×1080 بخمسة أسئلة (133 ثانية)، بصوت eSpeak |
| 16 سلامة الفيديو | نجح | ffprobe وفك ترميز كامل |
| 17 الصورة المصغرة | نجح | الحجم، وفحص بصري للأفقية |
| 18 GitHub Actions | **جزئي** | صحة YAML والصلاحيات فقط. لم يُشغَّل على خوادم GitHub |
| 19 التوقيت المغربي | نجح | يشمل رمضان 2027 (GMT) |
| 20 التشغيل المكرر | نجح | مستودع git محلي: تشغيلان، ورد ضائع، وكاتبان متزامنان |
| 21 فصل النسختين | نجح | test_separation |
| 22 منع النشر في TEST | نجح | لا وحدة نشر ولا استيراد شبكي |
| 23 النشر العام في PRODUCTION | نجح (وهمياً) | بيانات وهمية وجلسة HTTP مزيفة. لم يُرفع أي فيديو حقيقي |

البنود التي تخص النشر وحفظ الحالة (20 و23) شُغّلت في نسخة PRODUCTION، والبندان 21 و22 في TEST.

## مخرجات pytest
```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
rootdir: /home/claude/dist/SHAM3A_AI_TEST
plugins: platformdirs-4.13.0
collecting ... collected 25 items

tests/test_content.py::test_hundreds_of_challenges_validate[numbers] PASSED [  4%]
tests/test_content.py::test_hundreds_of_challenges_validate[riddle] PASSED [  8%]
tests/test_content.py::test_hundreds_of_challenges_validate[quiz] PASSED [ 12%]
tests/test_content.py::test_hundreds_of_challenges_validate[odd_one] PASSED [ 16%]
tests/test_content.py::test_hundreds_of_challenges_validate[cipher] PASSED [ 20%]
tests/test_content.py::test_wrong_answer_is_rejected[numbers] PASSED     [ 24%]
tests/test_content.py::test_wrong_answer_is_rejected[cipher] PASSED      [ 28%]
tests/test_content.py::test_wrong_answer_is_rejected[quiz] PASSED        [ 32%]
tests/test_content.py::test_bank_answers_are_unambiguous PASSED          [ 36%]
tests/test_content.py::test_duplicates_are_never_reused PASSED           [ 40%]
tests/test_content.py::test_exhausted_bank_falls_back PASSED             [ 44%]
tests/test_content.py::test_script_and_metadata[short] PASSED            [ 48%]
tests/test_content.py::test_script_and_metadata[long] PASSED             [ 52%]
tests/test_media.py::test_all_sounds_decode PASSED                       [ 56%]
tests/test_media.py::test_synth_rebuilds_missing PASSED                  [ 60%]
tests/test_media.py::test_tts_falls_back_to_offline_voice PASSED         [ 64%]
tests/test_media.py::test_real_video_is_produced_and_checked PASSED      [ 68%]
tests/test_project.py::test_structure_and_assets PASSED                  [ 72%]
tests/test_project.py::test_all_python_compiles_and_imports PASSED       [ 76%]
tests/test_project.py::test_settings_validation PASSED                   [ 80%]
tests/test_project.py::test_workflows_are_valid_yaml PASSED              [ 84%]
tests/test_project.py::test_morocco_time PASSED                          [ 88%]
tests/test_separation.py::test_no_publishing_modules_exist PASSED        [ 92%]
tests/test_separation.py::test_no_publishing_code_or_imports PASSED      [ 96%]
tests/test_separation.py::test_workflow_has_no_secrets_or_write_access PASSED [100%]

============================== 25 passed in 4.67s ==============================
```
