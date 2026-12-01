# AutoEarn Desktop (Windows)

বাংলাদেশি ফ্রিল্যান্সিং কাজের জন্য একটি ছোট ডেস্কটপ organizer: dashboard, client lead tracker, BDT/USD income log এবং AI prompt workbench.

## Build
GitHub Actions-এ **Build AutoEarn Windows EXE** workflow স্বয়ংক্রিয়ভাবে main branch-এ push হলে চলবে। সফল হলে Actions run-এর Artifacts থেকে **AutoEarn-Windows-EXE** ZIP ডাউনলোড করে extract করুন। ভিতরে AutoEarn.exe থাকবে।

## সীমাবদ্ধতা
- AI prompt তৈরি করে; উত্তর পেতে ChatGPT-তে prompt paste করতে হবে।
- Facebook login, Page access বা auto-publishing নেই।
- আয় নিশ্চিত নয়; এটি কাজ ও হিসাব ব্যবস্থাপনার টুল।
- ডেটা কম্পিউটারের %APPDATA%\\AutoEarn\\autoearn.db ফাইলে থাকে।
