# run_all.py report

- runs: 1
- workers: 15
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| emotion | 18 | 200 | 59.5% | 59.5% | 59.5% | 802 | 24.5 | 40 |
| go_emotions | 84 | 200 | 31.5% | 31.5% | 31.5% | 1184 | 38.5 | 58 |
| medical_abstracts | 15 | 200 | 55.0% | 55.0% | 55.0% | 1994 | 34.2 | 30 |
| newsgroups20 | 60 | 200 | 57.0% | 57.0% | 57.0% | 2589 | 73.8 | 81 |

## Top confusions per task (worst pairs)


### emotion

- `sadness` → `anger` × 12
- `joy` → `love` × 11
- `sadness` → `joy` × 9
- `love` → `joy` × 6
- `sadness` → `fear` × 6

Sample mistakes:
- text: `im feeling relieved yet painful but something inside me is creepily numb i feel like a ghost in the hallways the way i u...`
  true=`joy` pred=`sadness`
- text: `i cant write a review for a book i adore unless i am feeling in the adoring mood at that moment`
  true=`love` pred=`joy`
- text: `i guess feelings aren t meant to be inhibited or prohibited`
  true=`fear` pred=`joy`

### go_emotions

- `neutral` → `disapproval` × 12
- `neutral` → `surprise` × 9
- `neutral` → `admiration` × 7
- `neutral` → `curiosity` × 6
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
- `digestive_system_diseases` → `general_pathological_conditions` × 8
- `neoplasms` → `general_pathological_conditions` × 7

Sample mistakes:
- text: `The "numb cheek-limp lower lid" syndrome. A patient developed isolated numbness, 1st confined to the lateral nose and up...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Use of somatostatin for complications occurring after liver transplantation. Somatostatin can be helpful after liver tra...`
  true=`general_pathological_conditions` pred=`digestive_system_diseases`
- text: `Effect of hyperthermia in vitro and in vivo on adenine and pyridine nucleotide pools in human peripheral lymphocytes. Hy...`
  true=`neoplasms` pred=`general_pathological_conditions`

### newsgroups20

- `talk.politics.guns` → `talk.politics.misc` × 6
- `comp.windows.x` → `comp.graphics` × 4
- `rec.autos` → `talk.politics.misc` × 4
- `sci.crypt` → `talk.politics.misc` × 3
- `soc.religion.christian` → `talk.religion.misc` × 3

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