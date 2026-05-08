# run_all.py report

- runs: 1
- workers: 15
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| emotion | 18 | 200 | 59.5% | 59.5% | 59.5% | 802 | 24.3 | 20 |
| go_emotions | 84 | 200 | 33.0% | 33.0% | 33.0% | 1766 | 41.0 | 56 |
| medical_abstracts | 15 | 200 | 55.5% | 55.5% | 55.5% | 1994 | 34.4 | 21 |
| newsgroups20 | 60 | 200 | 52.5% | 52.5% | 52.5% | 2428 | 70.2 | 67 |

## Top confusions per task (worst pairs)


### emotion

- `sadness` → `anger` × 11
- `joy` → `love` × 10
- `sadness` → `joy` × 9
- `sadness` → `fear` × 8
- `love` → `joy` × 6

Sample mistakes:
- text: `im feeling relieved yet painful but something inside me is creepily numb i feel like a ghost in the hallways the way i u...`
  true=`joy` pred=`sadness`
- text: `i cant write a review for a book i adore unless i am feeling in the adoring mood at that moment`
  true=`love` pred=`joy`
- text: `i guess feelings aren t meant to be inhibited or prohibited`
  true=`fear` pred=`joy`

### go_emotions

- `neutral` → `disapproval` × 13
- `neutral` → `admiration` × 9
- `neutral` → `curiosity` × 8
- `neutral` → `annoyance` × 7
- `admiration` → `approval` × 6

Sample mistakes:
- text: `In da club- 50 cent, when you need that extra motivation to finish the cake in a time crunch`
  true=`neutral` pred=`admiration`
- text: `If you bought it from Levi’s I think they do it for free at their flagship store`
  true=`neutral` pred=`approval`
- text: `No one drinks Old Style`
  true=`neutral` pred=`disapproval`

### medical_abstracts

- `general_pathological_conditions` → `nervous_system_diseases` × 14
- `general_pathological_conditions` → `cardiovascular_diseases` × 11
- `general_pathological_conditions` → `neoplasms` × 9
- `digestive_system_diseases` → `general_pathological_conditions` × 7
- `neoplasms` → `general_pathological_conditions` × 7

Sample mistakes:
- text: `The "numb cheek-limp lower lid" syndrome. A patient developed isolated numbness, 1st confined to the lateral nose and up...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Use of somatostatin for complications occurring after liver transplantation. Somatostatin can be helpful after liver tra...`
  true=`general_pathological_conditions` pred=`digestive_system_diseases`
- text: `Glucosephosphate isomerase as a CSF marker for leptomeningeal metastasis. Glucosephosphate isomerase (GPI), also known a...`
  true=`nervous_system_diseases` pred=`neoplasms`

### newsgroups20

- `rec.autos` → `talk.politics.misc` × 6
- `talk.politics.guns` → `talk.politics.misc` × 5
- `soc.religion.christian` → `talk.religion.misc` × 4
- `comp.os.ms-windows.misc` → `comp.sys.ibm.pc.hardware` × 4
- `talk.politics.guns` → `talk.politics.mideast` × 4

Sample mistakes:
- text: `<It seems silly, but while I've located things like tgif that can  edit
<gif  files, and various tools to convert to/fro...`
  true=`comp.windows.x` pred=`comp.graphics`
- text: `        Check out the shocks where they mount, at both ends. if you have
    the type that have a loop?,from lack of a b...`
  true=`rec.autos` pred=`comp.sys.ibm.pc.hardware`
- text: `I have been scanning and trying to read the articles in the sci.crypt area,
but what do I get?   SURPRISINGLY, the blurb...`
  true=`sci.crypt` pred=`talk.politics.misc`