# run_all.py report

- runs: 1
- workers: 15
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| emotion | 18 | 200 | 61.0% | 61.0% | 61.0% | 802 | 24.5 | 21 |
| go_emotions | 84 | 200 | 24.0% | 24.0% | 24.0% | 858 | 40.5 | 42 |
| medical_abstracts | 15 | 200 | 55.0% | 55.0% | 55.0% | 1994 | 34.3 | 20 |
| newsgroups20 | 60 | 200 | 31.0% | 31.0% | 31.0% | 990 | 50.6 | 59 |

## Top confusions per task (worst pairs)


### emotion

- `sadness` → `anger` × 11
- `sadness` → `joy` × 9
- `joy` → `love` × 9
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

- `admiration` → `approval` × 14
- `neutral` → `disapproval` × 13
- `neutral` → `realization` × 11
- `neutral` → `admiration` × 6
- `neutral` → `confusion` × 6

Sample mistakes:
- text: `In da club- 50 cent, when you need that extra motivation to finish the cake in a time crunch`
  true=`neutral` pred=`admiration`
- text: `If you bought it from Levi’s I think they do it for free at their flagship store`
  true=`neutral` pred=`approval`
- text: `No one drinks Old Style`
  true=`neutral` pred=`disapproval`

### medical_abstracts

- `general_pathological_conditions` → `nervous_system_diseases` × 13
- `general_pathological_conditions` → `cardiovascular_diseases` × 12
- `general_pathological_conditions` → `neoplasms` × 9
- `neoplasms` → `general_pathological_conditions` × 7
- `digestive_system_diseases` → `general_pathological_conditions` × 7

Sample mistakes:
- text: `The "numb cheek-limp lower lid" syndrome. A patient developed isolated numbness, 1st confined to the lateral nose and up...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Use of somatostatin for complications occurring after liver transplantation. Somatostatin can be helpful after liver tra...`
  true=`general_pathological_conditions` pred=`digestive_system_diseases`
- text: `Effect of hyperthermia in vitro and in vivo on adenine and pyridine nucleotide pools in human peripheral lymphocytes. Hy...`
  true=`neoplasms` pred=`general_pathological_conditions`

### newsgroups20

- `rec.autos` → `misc.forsale` × 11
- `talk.politics.guns` → `soc.religion.christian` × 10
- `sci.crypt` → `soc.religion.christian` × 9
- `talk.politics.misc` → `soc.religion.christian` × 8
- `rec.sport.baseball` → `soc.religion.christian` × 6

Sample mistakes:
- text: `<It seems silly, but while I've located things like tgif that can  edit
<gif  files, and various tools to convert to/fro...`
  true=`comp.windows.x` pred=`comp.graphics`
- text: `        Check out the shocks where they mount, at both ends. if you have
    the type that have a loop?,from lack of a b...`
  true=`rec.autos` pred=`misc.forsale`
- text: `I have been scanning and trying to read the articles in the sci.crypt area,
but what do I get?   SURPRISINGLY, the blurb...`
  true=`sci.crypt` pred=`soc.religion.christian`