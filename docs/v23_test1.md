# run_all.py report

- runs: 1
- workers: 15
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| emotion | 18 | 200 | 59.5% | 59.5% | 59.5% | 802 | 24.5 | 20 |
| go_emotions | 84 | 200 | 33.5% | 33.5% | 33.5% | 2677 | 42.4 | 58 |
| medical_abstracts | 15 | 200 | 56.0% | 56.0% | 56.0% | 1994 | 34.3 | 20 |
| newsgroups20 | 60 | 200 | 53.5% | 53.5% | 53.5% | 3593 | 75.0 | 71 |

## Top confusions per task (worst pairs)


### emotion

- `sadness` → `anger` × 11
- `joy` → `love` × 11
- `sadness` → `joy` × 9
- `sadness` → `fear` × 7
- `love` → `joy` × 6

Sample mistakes:
- text: `im feeling relieved yet painful but something inside me is creepily numb i feel like a ghost in the hallways the way i u...`
  true=`joy` pred=`sadness`
- text: `i cant write a review for a book i adore unless i am feeling in the adoring mood at that moment`
  true=`love` pred=`joy`
- text: `i guess feelings aren t meant to be inhibited or prohibited`
  true=`fear` pred=`joy`

### go_emotions

- `neutral` → `disapproval` × 17
- `admiration` → `approval` × 10
- `neutral` → `admiration` × 7
- `neutral` → `surprise` × 6
- `neutral` → `amusement` × 5

Sample mistakes:
- text: `In da club- 50 cent, when you need that extra motivation to finish the cake in a time crunch`
  true=`neutral` pred=`admiration`
- text: `Personal insults aren't allowed around here. 1 week ban for first offense.`
  true=`disapproval` pred=`neutral`
- text: `No one drinks Old Style`
  true=`neutral` pred=`disapproval`

### medical_abstracts

- `general_pathological_conditions` → `nervous_system_diseases` × 13
- `general_pathological_conditions` → `cardiovascular_diseases` × 12
- `general_pathological_conditions` → `neoplasms` × 9
- `digestive_system_diseases` → `general_pathological_conditions` × 7
- `general_pathological_conditions` → `digestive_system_diseases` × 6

Sample mistakes:
- text: `The "numb cheek-limp lower lid" syndrome. A patient developed isolated numbness, 1st confined to the lateral nose and up...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Use of somatostatin for complications occurring after liver transplantation. Somatostatin can be helpful after liver tra...`
  true=`general_pathological_conditions` pred=`digestive_system_diseases`
- text: `Acute deterioration of renal function associated with enteric hyperoxaluria. Enteric hyperoxaluria due to malabsorption ...`
  true=`digestive_system_diseases` pred=`general_pathological_conditions`

### newsgroups20

- `soc.religion.christian` → `talk.religion.misc` × 7
- `comp.windows.x` → `comp.graphics` × 5
- `talk.politics.guns` → `talk.politics.mideast` × 5
- `sci.electronics` → `comp.sys.ibm.pc.hardware` × 4
- `sci.space` → `comp.sys.ibm.pc.hardware` × 4

Sample mistakes:
- text: `<It seems silly, but while I've located things like tgif that can  edit
<gif  files, and various tools to convert to/fro...`
  true=`comp.windows.x` pred=`comp.graphics`
- text: `        Check out the shocks where they mount, at both ends. if you have
    the type that have a loop?,from lack of a b...`
  true=`rec.autos` pred=`comp.sys.mac.hardware`
- text: `
   Wow, look at alllthe pretty puddles!!!!

  Jimmy crack koan, and I don't care, Jimmy crack koan and i don't care, Ji...`
  true=`talk.religion.misc` pred=`rec.sport.baseball`