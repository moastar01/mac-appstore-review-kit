---
layout: page
title: "Guideline 4.3 Spam rejection: duplicate apps and saturated categories"
description: "What App Store Guideline 4.3(a) and 4.3(b) Spam rejections mean, how to merge near-identical apps or bundle IDs, and how to show that your app is genuinely different."
permalink: /guideline-4-3/
---

# Guideline 4.3 Spam: duplicate apps and saturated categories

Guideline 4.3 has two different problems behind one number. Read your rejection message to see which one applies. Apple's wording is on the [guidelines page](https://developer.apple.com/app-store/review/guidelines/#4.3); this is a plain-language summary from the [App Store Review Kit](https://github.com/moastar01/mac-appstore-review-kit).

## 4.3(a): several apps that are essentially the same

You submitted multiple bundle IDs, or several apps that differ only by city, theme or data set.

- **Fix:** merge them into one app. Use in-app purchases, settings or content packs to separate variants.
- **If they are truly distinct:** explain the differences, with screenshots, in your reply and in Review Notes.
- **Check:** compare the features and binaries of your own apps side by side.

## 4.3(b): a saturated category without unique value

Your app is hard to tell apart from many apps already available, for example another flashlight, fortune-telling or dating app.

- **Fix:** add something distinctive, and describe it clearly.
- **Check:** list what you offer that the top five apps in your category do not.
- **Reply:** be specific. A feature list with screenshots beats "our app is better".

## Reply and appeal

If you comply and the reviewer misread the situation, send a clarification (template R2 in the kit). If clarification fails, you may appeal to the App Review Board once per app (template A1). Both templates, in English and Chinese, are in [how to reply to App Review](how-to-reply-to-app-review.md).

## Related: 4.1 copycats

Guideline 4.1(a) covers apps that copy another app's name or UI, 4.1(c) covers using another developer's brand in your icon or name. Compare your name, icon and screens with the leaders in your category before you submit.

## Look up the rule in the kit

```bash
python3 skills/appstore-review/scripts/explain.py --rule 4.3
```

{% include cta.md %}
