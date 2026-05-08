# run_all.py report

- runs: 1
- workers: 15
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| ag_news | 12 | 200 | 78.0% | 78.0% | 78.0% | 1204 | 27.1 | 21 |
| emotion | 18 | 200 | 48.0% | 48.0% | 48.0% | 854 | 24.7 | 28 |
| go_emotions | 84 | 200 | 31.5% | 31.5% | 31.5% | 1535 | 41.2 | 34 |
| medical_abstracts | 15 | 200 | 55.0% | 55.0% | 55.0% | 1999 | 35.4 | 22 |
| newsgroups20 | 60 | 200 | 58.5% | 58.5% | 58.5% | 2540 | 70.2 | 54 |
| trec | 18 | 200 | 77.0% | 77.0% | 77.0% | 741 | 24.4 | 26 |

## Top confusions per task (worst pairs)


### ag_news

- `Sci/Tech` → `Business` × 19
- `World` → `Business` × 8
- `Business` → `Sci/Tech` × 4
- `Sci/Tech` → `World` × 4
- `Sci/Tech` → `Sports` × 3

Sample mistakes:
- text: `Stern Blasts FCC at Satellite Promotion  #39;Down With the FCC! #39; Howard Stern Says at New York Rally to Promote Swit...`
  true=`Business` pred=`Sci/Tech`
- text: `Nevada Implements 1st Touch-Screen Voting Machines With Paper-Trail By RACHEL KONRAD     CARSON CITY, Nev. (AP) -- In wh...`
  true=`Sci/Tech` pred=`Business`
- text: `PM Hails Successful Launch Of Agni II NEW DELHI, AUG 29: Prime Minister Manmohan Singh on Sunday congratulated the scien...`
  true=`World` pred=`Sci/Tech`

### emotion

- `sadness` → `anger` × 22
- `joy` → `love` × 16
- `sadness` → `love` × 8
- `sadness` → `fear` × 7
- `love` → `joy` × 6

Sample mistakes:
- text: `i continue to write this i feel more and more distraught`
  true=`fear` pred=`sadness`
- text: `i feel a little low about being in japan and i always feel pangs of guilt when i fail to appreciate my living situation ...`
  true=`sadness` pred=`anger`
- text: `im feeling relieved yet painful but something inside me is creepily numb i feel like a ghost in the hallways the way i u...`
  true=`joy` pred=`sadness`

### go_emotions

- `neutral` → `annoyance` × 8
- `neutral` → `curiosity` × 6
- `neutral` → `anger` × 6
- `neutral` → `disgust` × 5
- `neutral` → `admiration` × 5

Sample mistakes:
- text: `In da club- 50 cent, when you need that extra motivation to finish the cake in a time crunch`
  true=`neutral` pred=`desire`
- text: `No one drinks Old Style`
  true=`neutral` pred=`disgust`
- text: `As a Jeep driver, I constantly have to remind other Jeep drivers that 4WD/AWD only makes a difference when driving. Ever...`
  true=`neutral` pred=`annoyance`

### medical_abstracts

- `general_pathological_conditions` → `cardiovascular_diseases` × 23
- `general_pathological_conditions` → `neoplasms` × 9
- `general_pathological_conditions` → `nervous_system_diseases` × 9
- `digestive_system_diseases` → `general_pathological_conditions` × 6
- `neoplasms` → `general_pathological_conditions` × 6

Sample mistakes:
- text: `Plasma therapy for severe hemolytic-uremic syndrome in children in Atlantic Canada. Clinical reports have suggested that...`
  true=`general_pathological_conditions` pred=`cardiovascular_diseases`
- text: `The "numb cheek-limp lower lid" syndrome. A patient developed isolated numbness, 1st confined to the lateral nose and up...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Use of somatostatin for complications occurring after liver transplantation. Somatostatin can be helpful after liver tra...`
  true=`general_pathological_conditions` pred=`digestive_system_diseases`

### newsgroups20

- `comp.sys.mac.hardware` → `comp.sys.ibm.pc.hardware` × 8
- `talk.politics.guns` → `talk.politics.misc` × 6
- `comp.windows.x` → `comp.graphics` × 4
- `rec.autos` → `comp.sys.ibm.pc.hardware` × 4
- `talk.religion.misc` → `soc.religion.christian` × 3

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
  true=`talk.religion.misc` pred=`soc.religion.christian`

### trec

- `description and abstract concepts` → `abbreviation` × 17
- `locations` → `entities` × 6
- `entities` → `description and abstract concepts` × 5
- `description and abstract concepts` → `entities` × 5
- `entities` → `locations` × 5

Sample mistakes:
- text: `What primary colors do you mix to make orange ?`
  true=`entities` pred=`description and abstract concepts`
- text: `What are antacids ?`
  true=`description and abstract concepts` pred=`entities`
- text: `What city 's newspaper is called `` The Star '' ?`
  true=`locations` pred=`entities`