# run_all.py report

- runs: 1
- workers: 15
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| emotion | 18 | 200 | 59.5% | 59.5% | 59.5% | 798 | 24.4 | 66 |
| go_emotions | 84 | 200 | 30.5% | 30.5% | 30.5% | 1181 | 38.4 | 67 |
| medical_abstracts | 15 | 200 | 55.0% | 55.0% | 55.0% | 1984 | 34.1 | 43 |
| newsgroups20 | 60 | 200 | 57.5% | 57.5% | 57.5% | 2559 | 73.4 | 102 |

## Top confusions per task (worst pairs)


### emotion

- `sadness` → `anger` × 11
- `joy` → `love` × 10
- `sadness` → `joy` × 9
- `love` → `joy` × 7
- `sadness` → `fear` × 7

Sample mistakes:
- text: `im feeling relieved yet painful but something inside me is creepily numb i feel like a ghost in the hallways the way i u...`
  true=`joy` pred=`sadness`
- text: `i cant write a review for a book i adore unless i am feeling in the adoring mood at that moment`
  true=`love` pred=`joy`
- text: `i guess feelings aren t meant to be inhibited or prohibited`
  true=`fear` pred=`joy`

### go_emotions

- `neutral` → `disapproval` × 13
- `neutral` → `admiration` × 8
- `neutral` → `surprise` × 7
- `admiration` → `approval` × 7
- `neutral` → `curiosity` × 5

Sample mistakes:
- text: `In da club- 50 cent, when you need that extra motivation to finish the cake in a time crunch`
  true=`neutral` pred=`admiration`
- text: `If you bought it from Levi’s I think they do it for free at their flagship store`
  true=`neutral` pred=`approval`
- text: `No one drinks Old Style`
  true=`neutral` pred=`disapproval`

### medical_abstracts

- `general_pathological_conditions` → `nervous_system_diseases` × 14
- `general_pathological_conditions` → `cardiovascular_diseases` × 13
- `general_pathological_conditions` → `neoplasms` × 8
- `digestive_system_diseases` → `general_pathological_conditions` × 7
- `general_pathological_conditions` → `digestive_system_diseases` × 6

Sample mistakes:
- text: `The "numb cheek-limp lower lid" syndrome. A patient developed isolated numbness, 1st confined to the lateral nose and up...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Use of somatostatin for complications occurring after liver transplantation. Somatostatin can be helpful after liver tra...`
  true=`general_pathological_conditions` pred=`digestive_system_diseases`
- text: `Glucosephosphate isomerase as a CSF marker for leptomeningeal metastasis. Glucosephosphate isomerase (GPI), also known a...`
  true=`nervous_system_diseases` pred=`neoplasms`

### newsgroups20

- `talk.politics.guns` → `talk.politics.misc` × 6
- `comp.windows.x` → `comp.graphics` × 4
- `soc.religion.christian` → `talk.religion.misc` × 4
- `sci.crypt` → `talk.politics.misc` × 3
- `comp.os.ms-windows.misc` → `comp.sys.ibm.pc.hardware` × 3

Sample mistakes:
- text: `<It seems silly, but while I've located things like tgif that can  edit
<gif  files, and various tools to convert to/fro...`
  true=`comp.windows.x` pred=`comp.graphics`
- text: `        Check out the shocks where they mount, at both ends. if you have
    the type that have a loop?,from lack of a b...`
  true=`rec.autos` pred=`comp.sys.ibm.pc.hardware`
- text: `
   Wow, look at alllthe pretty puddles!!!!

  Jimmy crack koan, and I don't care, Jimmy crack koan and i don't care, Ji...`
  true=`talk.religion.misc` pred=`alt.atheism`