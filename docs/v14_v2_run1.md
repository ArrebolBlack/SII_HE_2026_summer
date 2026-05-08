# run_all.py report

- runs: 1
- workers: 20
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| banking77_mixed | 231 | 200 | 81.0% | 81.0% | 81.0% | 3929 | 135.8 | 81 |
| ledgar | 300 | 200 | 63.0% | 63.0% | 63.0% | 11781 | 192.7 | 133 |
| medical_abstracts | 50 | 300 | 56.3% | 56.3% | 56.3% | 2012 | 34.0 | 39 |
| newsgroups20 | 100 | 250 | 58.0% | 58.0% | 58.0% | 2062 | 35.9 | 34 |

## Top confusions per task (worst pairs)


### banking77_mixed

- `balance_not_updated_after_bank_transfer` → `transfer_timing` × 2
- `card_arrival` → `order_physical_card` × 2
- `getting_spare_card` → `age_limit` × 1
- `top_up_reverted` → `request_refund` × 1
- `exchange_rate` → `verify_source_of_funds` × 1

Sample mistakes:
- text: `I need to know the time frame that is typical for a transfer from a UK account. I just made a transfer and it doesn't ap...`
  true=`balance_not_updated_after_bank_transfer` pred=`transfer_timing`
- text: `My daughter would like a card as well, how can we make this happen?`
  true=`getting_spare_card` pred=`age_limit`
- text: `Hi, i don't know what's going on i've just paid for my top up twice by accident can you help me get a refund please.`
  true=`top_up_reverted` pred=`request_refund`

### ledgar

- `Binding Effects` → `Assigns` × 3
- `General` → `Benefits` × 3
- `Warranties` → `Disclosures` × 2
- `Expenses` → `Costs` × 2
- `Waivers` → `No Waivers` × 2

Sample mistakes:
- text: `Except as otherwise provided in this Award Agreement or in the Plan, every covenant, term, and provision of this Award A...`
  true=`Binding Effects` pred=`Assigns`
- text: `The Corporation shall pay to Executive the sum of $350,000, representing 12 months of base salary, less applicable tax, ...`
  true=`Base Salary` pred=`Severability`
- text: `This Agreement shall be binding upon and inure to the benefit of the Company and the Optionee and his or her respective ...`
  true=`Binding Effects` pred=`Assigns`

### medical_abstracts

- `general_pathological_conditions` → `nervous_system_diseases` × 22
- `general_pathological_conditions` → `cardiovascular_diseases` × 21
- `neoplasms` → `general_pathological_conditions` × 18
- `nervous_system_diseases` → `general_pathological_conditions` × 17
- `general_pathological_conditions` → `neoplasms` × 11

Sample mistakes:
- text: `Prevalence and characteristics of multiple analgesic drug use in an elderly study group. With few exceptions, use of mul...`
  true=`nervous_system_diseases` pred=`general_pathological_conditions`
- text: `Radiotherapy for palliation of locally advanced prostatic carcinoma. Some patients present with distressing symptoms due...`
  true=`general_pathological_conditions` pred=`neoplasms`
- text: `Impact of day care on dementia patients--costs, well-being and relatives' views. Forty-seven patients in psychogeriatric...`
  true=`nervous_system_diseases` pred=`general_pathological_conditions`

### newsgroups20

- `soc.religion.christian` → `talk.religion.misc` × 7
- `sci.electronics` → `comp.sys.ibm.pc.hardware` × 5
- `comp.sys.mac.hardware` → `comp.sys.ibm.pc.hardware` × 4
- `talk.religion.misc` → `soc.religion.christian` × 4
- `sci.electronics` → `comp.sys.mac.hardware` × 3

Sample mistakes:
- text: `A very good R&B group came out in 1988 called the Pasadenas.  I bought their
cassette single and fell in love with it.  ...`
  true=`misc.forsale` pred=`comp.graphics`
- text: `I am writing a paper on religion and how it reflects 
and or affects modern music.  This brief questionaire is summary o...`
  true=`soc.religion.christian` pred=`talk.religion.misc`
- text: `I would like to hear from people who are thinking of going to the Urbana 93
conference in December this year.  I have re...`
  true=`soc.religion.christian` pred=`talk.religion.misc`