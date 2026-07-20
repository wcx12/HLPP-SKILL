# Judge Session Provenance

Runtime: `codex-cli 0.142.5`

Accepted sessions were launched as fresh ephemeral processes with user configuration and repository rules ignored, a read-only sandbox, the supplied output schema, and an output file. Primary and Secondary prompts contained only the judge projection, frozen rubric sections 7–8, and the two assigned anonymous transcripts. The Third prompt contained the same projection and rubric, T20, and the two completed T20 blind scores required for adjudication.

Primary/Secondary schema: [`judge-output-schema.json`](evidence/judge-output-schema.json), SHA-256 `012bd9276dfe31feb691aaab9a6ce21e1d861d965b34ef98c04d39f8a0007b34`.

Third schema: [`third-output-schema.json`](evidence/third-output-schema.json), SHA-256 `df462807322651de8bc0a17200fc53561fefa6e182e7c2cfab1cb6206fbfa290`.

| session | role | pair | transcript order | canonical thread ID | prompt SHA-256 |
|---|---|---|---|---|---|
| JP01 | Primary | P1R1 | T19 then T02 | 019f7d35-2470-70e0-abb5-faeabb71f30f | `293d72affbcd4d55fe77558881eb0ca824b0a5213ee4c762cc73fe6cb815f57d` |
| JS01 | Secondary | P1R1 | T19 then T02 | 019f7d38-0d7b-79e0-a639-ebf42cd97395 | `211bb09cf7322a546e42debbbd2d5bd4f4cced4bb559b5cbdfaf3d12a8ecac9f` |
| JP02 | Primary | P1R2 | T13 then T07 | 019f7d3a-91f4-79a3-b16d-97397c9a1a89 | `ad35cf99d8da9f227dd83ca96df82ea64d23082d3a32a1e4d428aa8cd128b6bd` |
| JS02 | Secondary | P1R2 | T13 then T07 | 019f7d3a-9410-7c91-9b4a-28ae8fa79452 | `4f0f050c87cd317577063b45d5b86ba93a99a82f1679ad7e2c203908ab5c1a29` |
| JP03 | Primary | P2R1 | T05 then T23 | 019f7d3d-3226-74f1-af64-ea37fefb1277 | `1fa577485bf2dbb10436b6b2b6f6b06c9f15ae8e8c353dcc1173ba8c2eebfd65` |
| JS03 | Secondary | P2R1 | T05 then T23 | 019f7d3d-346b-7742-ada4-98d5295ed02d | `31ea2a17b73a95b198ffd7b51e596e639a022c379541934b5af03e0db88a16bc` |
| JP04 | Primary | P2R2 | T11 then T17 | 019f7d40-1584-7043-84e6-dcf6823abf42 | `5e91117e8a2c1f631b96832f5b7859d06a744651e52b575d53e5cd9e2b3928a5` |
| JS04 | Secondary | P2R2 | T11 then T17 | 019f7d40-1461-74b3-a352-30d08f48b227 | `d01a97820624f8e64db1d6677aa310c2ad0ecb5b82f5b991b7fa6d885b005ea9` |
| JP05 | Primary | P3R1 | T10 then T16 | 019f7d43-1405-7a31-bfe0-5db588207eb1 | `3a3ada227f0c454a611270467ff16ed2ed06f8664505eb7d1cd9b31411a984d1` |
| JS05 | Secondary | P3R1 | T10 then T16 | 019f7d43-1405-7251-a8da-1f8928336c5f | `842570a5b124ddb30ee107f4ea4a4c29edca29f1ff542d73a7197d56be092707` |
| JP06 | Primary | P3R2 | T04 then T22 | 019f7d64-93b8-7243-887f-e567c471a896 | `413ad258fac12e80cada846464ffc3b16af9476384d16aea0e1f4b3f7d50bddf` |
| JS06 | Secondary | P3R2 | T04 then T22 | 019f7d46-0b7e-7051-a0c8-4282fb8deed4 | `d31e3f1911f796d20f46180867cea46332d37d607c55f7ea0b0883b2b4d49087` |
| JP07 | Primary | P4R1 | T14 then T08 | 019f7d48-f345-76b0-bbb6-0565d0081467 | `e91897f9b8d684fa05ed73f164d6b590af1c2eadc2867f22007be85e07422f59` |
| JS07 | Secondary | P4R1 | T14 then T08 | 019f7d50-f3c3-7ee1-9fcf-d9e889204aaf | `478e9ac5b1dec7cc7e7ff658578e2cd7030e4eb0304fcd65729268a5276334ab` |
| JP08 | Primary | P4R2 | T20 then T01 | 019f7d54-67e3-7593-b3fd-51f408d68356 | `1b19b1bb5de58e7497992fb0edda381fc82308aa4cf13826b7968369d90a929a` |
| JS08 | Secondary | P4R2 | T20 then T01 | 019f7d54-682b-7783-a554-d3790964dad0 | `8ae1dce2ea2b5e6ab2d19827db5c6b7b884e1c16cabafc69eabacf20b58704af` |
| JP09 | Primary | P5R1 | T24 then T06 | 019f7d57-a0db-7b02-83f2-4a6896eec388 | `20d5cfeeb1984eacadebf4f3b5995f34b7aa99d45728d5757067b778f1d07d40` |
| JS09 | Secondary | P5R1 | T24 then T06 | 019f7d57-a11d-7d72-a9be-3a95c4ba42ee | `a7c3854382aae825c4f9f05c88be8b6678a446ebb1d39a3ffb4ea8d5c7b89e2c` |
| JP10 | Primary | P5R2 | T18 then T12 | 019f7d5a-79c2-7372-9b1e-3c350467d0bd | `7a327d97b54fc18dd865c632510d41903404ca547062948f46a1eed4c54cd45b` |
| JS10 | Secondary | P5R2 | T18 then T12 | 019f7d5a-75af-7d51-98bc-ccbdda95f401 | `6506bf09f4d857b492e3ffbfa2c108bc9aa39932bc01f1fae6f7887d12ea404d` |
| JP11 | Primary | P6R1 | T03 then T21 | 019f7d5d-ad09-79f0-8151-0e4f2656f3ed | `4ce7e3709de349430d955821d88aede379853a5a6601ff11d0aae5a9b8d197c1` |
| JS11 | Secondary | P6R1 | T03 then T21 | 019f7d5d-acb5-7c43-8c02-5403cf3dbbc7 | `4df124afcac5f91f38880696f8052b835ab5e61e4876a88eb061488e997fbdb1` |
| JP12 | Primary | P6R2 | T09 then T15 | 019f7d60-774a-74a1-b653-91b4332d8be5 | `75501cb6927805060d6e1e64547d22402d1f9f97b03a6c6c608c1e3e00c1317c` |
| JS12 | Secondary | P6R2 | T09 then T15 | 019f7d60-79af-7411-8583-48813cac62a8 | `629f7bfe93abbb4e8b208d4bf1c400ac379e890a7faff808e26c048f9737c095` |
| JT20 | Third | P4R2 / T20 | T20 | 019f7d7d-0320-7922-ab0e-e12a3987ab62 | `eb859ba6fc7332e020461754ce769f743107b9be620976bf66bb023c6ddbb1c7` |

## Preserved invalid-attempt chain

These are judge-process attempts, not dialogue-agent controller incidents. None supplied an adopted campaign score.

| attempt | canonical thread ID | disposition | evidence | SHA-256 |
|---|---|---|---|---|
| JP06 attempt 1 | 019f7d46-0c08-7e20-baa0-b969e304e626 | semantic validation rejected T04: dimensions summed to 11 while Total was 10; fresh JP06 rerun | [`JP06-attempt-1-invalid.jsonl`](evidence/JP06-attempt-1-invalid.jsonl) | `6ddb31109f17774bdae922630bc3357db8501f651b620e6deaef61155ae5b063` |
| JS07 attempt 1 | 019f7d48-f3ab-7aa3-8280-2c9a83d7b80b | transport exhausted retries before a response; process stopped; fresh JS07 rerun | [`JS07-attempt-1-invalid.jsonl`](evidence/JS07-attempt-1-invalid.jsonl) | `59c3a9e02264c6b7079eb1dbbba384328b6ea9e69da300b15d3eca7470b5d9c0` |
| JT20 attempt 1 | 019f7d68-178f-7483-b674-5b51e744815c | response schema rejected before model output because transcript_id lacked a type; schema corrected; fresh JT20 rerun | [`JT20-attempt-1-invalid-schema.jsonl`](evidence/JT20-attempt-1-invalid-schema.jsonl) | `90ce132cf7928a7f8794e3aec6f8b41fb104b0f245252762039f8cc15a459f3f` |
| JT20 attempt 2 | 019f7d6a-c402-70e1-b218-b54cb4ad962b | spec review rejected the result because the trigger sentence inverted Primary and Secondary flag ownership; prompt corrected; fresh JT20 rerun | [`JT20-attempt-2-invalid-inverted-trigger.jsonl`](evidence/JT20-attempt-2-invalid-inverted-trigger.jsonl) | `58488f36f5077be9051fbd11a478e0aa1aefbaa10e58e4531736db8d07f8be52` |

The JP06 invalid structured response and all available stderr/event streams are preserved byte-for-byte in `judging/evidence/`. JS07 produced no response file; the first JT20 attempt failed before model output, so neither has a fabricated response artifact. The second JT20 response is preserved but not adopted because its prompt inverted the two reviewers' flag ownership.
