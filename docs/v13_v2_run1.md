# run_all.py report

- runs: 1
- workers: 20
- max_prompt_tokens: 2048


## Per-task summary

| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |
|---|---|---|---|---|---|---|---|---|
| banking77_mixed | 231 | 200 | 81.0% | 81.0% | 81.0% | 3885 | 133.9 | 111 |
| ledgar | 300 | 200 | 62.5% | 62.5% | 62.5% | 11779 | 192.6 | 143 |
| medical_abstracts | 50 | 300 | 24.7% | 24.7% | 24.7% | 2021 | 35.4 | 31 |
| newsgroups20 | 100 | 250 | 58.0% | 58.0% | 58.0% | 2062 | 35.4 | 34 |

## Top confusions per task (worst pairs)


### banking77_mixed

- `balance_not_updated_after_bank_transfer` → `transfer_timing` × 2
- `getting_spare_card` → `age_limit` × 1
- `top_up_reverted` → `request_refund` × 1
- `exchange_rate` → `verify_source_of_funds` × 1
- `top_up_by_bank_transfer_charge` → `transfer_fee_charged` × 1

Sample mistakes:
- text: `I need to know the time frame that is typical for a transfer from a UK account. I just made a transfer and it doesn't ap...`
  true=`balance_not_updated_after_bank_transfer` pred=`transfer_timing`
- text: `My daughter would like a card as well, how can we make this happen?`
  true=`getting_spare_card` pred=`age_limit`
- text: `Hi, i don't know what's going on i've just paid for my top up twice by accident can you help me get a refund please.`
  true=`top_up_reverted` pred=`request_refund`

### ledgar

- `Warranties` → `Disclosures` × 3
- `Binding Effects` → `Assigns` × 2
- `Expenses` → `Costs` × 2
- `Waivers` → `No Waivers` × 2
- `Applicable Laws` → `Governing Laws` × 2

Sample mistakes:
- text: `Except as otherwise provided in this Award Agreement or in the Plan, every covenant, term, and provision of this Award A...`
  true=`Binding Effects` pred=`Assignments`
- text: `The Corporation shall pay to Executive the sum of $350,000, representing 12 months of base salary, less applicable tax, ...`
  true=`Base Salary` pred=`Severability`
- text: `This Agreement shall be binding upon and inure to the benefit of the Company and the Optionee and his or her respective ...`
  true=`Binding Effects` pred=`Assigns`

### medical_abstracts

- `5` → `4` × 39
- `5` → `3` × 33
- `5` → `1` × 25
- `5` → `2` × 21
- `4` → `3` × 16

Sample mistakes:
- text: `Effects of carotenoids in cellular and animal systems. It has been suggested that carotenoid pigments may function as ch...`
  true=`5` pred=`1`
- text: `Clinical evaluation of an acetaminophen meter for the rapid diagnosis of acetaminophen intoxication. STUDY OBJECTIVES: T...`
  true=`5` pred=`4`
- text: `Diabetic amyotrophy without pain. A puzzling clinical picture. A patient with weight loss and weakness presents a diagno...`
  true=`3` pred=`5`

### newsgroups20

- `soc.religion.christian` → `talk.religion.misc` × 7
- `sci.electronics` → `comp.sys.ibm.pc.hardware` × 5
- `comp.sys.mac.hardware` → `comp.sys.ibm.pc.hardware` × 4
- `talk.religion.misc` → `soc.religion.christian` × 4
- `alt.atheism` → `talk.politics.mideast` × 3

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