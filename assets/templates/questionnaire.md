# Setup questionnaire: configure the factory once

Each answer is saved in `_shared/` as a reference file. Every later run reads those files, so no run asks these questions again.

1. Who is this workspace for, and what does a finished deliverable look like? (saved as `_shared/definition-of-done.md`)
2. Voice and tone: paste two past pieces that sound right and one that sounds wrong. (saved as `_shared/voice.md`)
3. Constraints that never change: length, format, brand rules, compliance. (saved as `_shared/rules.md`)
4. What does someone always check before anything goes out, and could a script or a small model take on part of it? (becomes each stage's Check)
5. What already exists that runs should reuse: templates, examples, data sources? (linked from `_shared/`, so each has a single home)
