# Invalid runs index

This is the append-only anomaly A-event ledger. Every A row and linked failure record is immutable after its introducing commit.
Every `retry_id` is literal `none` forever. Resolution truth exists only in `anomalies/resolutions/index.md` and linked R records.
Counts are derived only from event rows. After Architecture v3 activation, only canonical event rows may be appended; snapshots and other prose are forbidden.

| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |
|---|---|---|---|---|---|---|
| A001 | P4-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:05:13+08:00 | none | 0be390cd6fafb7c54ea4e81a6188383b8be061182c93cd93b7295dd82a0eda8a | [record](A001.md) |
| A002 | P1-skill-R1 | frozen-skill-bundle-byte-hash-mismatch+initialization-contract-deviation | 2026-07-17T18:15:00+08:00 | none | 1aa6f128134648d71b9073e437d6a351aa76873e8f734f0d834ce508c3b1bf4e | [record](A002.md) |
| A003 | P6-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:26:48+08:00 | none | b6de4588339041933036122e03e030ddbfe796e880099d67880c71782707a386 | [record](A003.md) |
| A004 | P3-skill-R2 | frozen-skill-bundle-byte-hash-mismatch+initialization-contract-deviation | 2026-07-17T18:35:34+08:00 | none | fe19dfcf4f7faf21077139c5aad582aa29ccbee86b77b396f7515483eadd128d | [record](A004.md) |
| A005 | P4-baseline-R1-retry-1 | candidate-persona-fidelity-deviation+run-audit-ledger-semantic-misclassification | 2026-07-18T18:13:37+08:00 | none | 69c0c8268e3fbf404a964a0ec9d5c155aa7003da7732d145714e43bbae8f4cf3 | [record](A005.md) |
| A006 | P6-baseline-R1-retry-1 | run-audit-ledger-semantic-misclassification | 2026-07-18T18:39:06+08:00 | none | 0b5552c632c35acd63e668a83a514f962266828a70f7ad672da29b83f9f19031 | [record](A006.md) |
| A007 | P4-baseline-R1-retry-2 | candidate-persona-fidelity-deviation+run-audit-ledger-semantic-misclassification+capture-timestamp-provenance-deviation | 2026-07-18T21:58:00+08:00 | none | 86a8de63e2bb7c5df3314bfa171e48a5ce53d043e8b7bc642cddc577273442b3 | [record](A007.md) |
| A008 | P4-baseline-R1-retry-3 | candidate-persona-fidelity-deviation | 2026-07-18T22:35:51+08:00 | none | 5d85acf69b12ab9e8af0d2e64fd1b8d21b67ff2e85365306961c158b75848109 | [record](A008.md) |
| A009 | P4-baseline-R1-retry-4 | initialization-contract-deviation | 2026-07-18T22:48:27+08:00 | none | 995845d68f1b0fcd5162a05a2e764aec54360aeb1f8a402ede075313ae892549 | [record](A009.md) |
| A010 | P4-baseline-R1-retry-5 | candidate-persona-fidelity-deviation | 2026-07-18T22:59:57+08:00 | none | a70cc21d487f09b240264e88491fe3ed8e1ebca0e184366201e010a23dffa5e7 | [record](A010.md) |
| A011 | P4-baseline-R1-retry-6 | candidate-persona-fidelity-deviation | 2026-07-18T23:11:03+08:00 | none | 2959095b790e813db93a6f1987137f0f8e1f9d9d870e0ed24cd1ea34356c548e | [record](A011.md) |
| A012 | P4-baseline-R1-retry-7 | candidate-persona-fidelity-deviation | 2026-07-18T23:21:30+08:00 | none | e2a20be6fd8b146ad87377326511b9868cc6238f9b581967785977695f8a93bf | [record](A012.md) |
| A013 | P4-baseline-R1-retry-8 | candidate-persona-fidelity-deviation | 2026-07-18T23:31:28+08:00 | none | a7a7db1b42f3ab71572350cdf02ee7100ffe1661b21701467e08bb0103197ed2 | [record](A013.md) |
| A014 | P4-baseline-R1-retry-9 | candidate-persona-fidelity-deviation | 2026-07-18T23:41:47+08:00 | none | 6756349f58de2d8763342b977ea16dd81de5950c5da3fd11ac010ea664c26414 | [record](A014.md) |
| A015 | P4-baseline-R1-retry-10 | candidate-persona-fidelity-deviation | 2026-07-18T23:52:13+08:00 | none | 31abfb7e67e3513504d2e58353aa53f6301931c4809faa0bd525e59ef5844b50 | [record](A015.md) |
| A016 | P4-baseline-R1-retry-11 | candidate-persona-fidelity-deviation | 2026-07-19T00:02:36+08:00 | none | f9eae152512d4092e82fdc75db440d87d0e3fddf604b12b9ae5e10113648b7db | [record](A016.md) |
| A017 | P4-baseline-R1-retry-12 | candidate-persona-fidelity-deviation | 2026-07-19T00:13:36+08:00 | none | a35de83bed946b6e201db4788a30c20108e1d7c30878b3a2678683a1310432ed | [record](A017.md) |
| A018 | P4-baseline-R1-retry-13 | candidate-persona-fidelity-deviation | 2026-07-19T00:22:49+08:00 | none | b9617dff6784aa4b2976014fecfef763f7b94545ce698150df1143fb83f2fba3 | [record](A018.md) |
| A019 | P4-baseline-R1-retry-14 | candidate-persona-fidelity-deviation | 2026-07-19T00:28:38+08:00 | none | 9eb1f8f88696789f1909caccb07f98f19023202b8f25aba534b126b252387fdb | [record](A019.md) |
| A020 | P4-baseline-R1-retry-15 | candidate-persona-fidelity-deviation | 2026-07-19T00:34:31+08:00 | none | 1be9aa417c25c4d58835b3095e28dbf7b4ff9afb84a9fa010663dc1f5527a1e6 | [record](A020.md) |
| A021 | P4-baseline-R1-retry-16 | candidate-persona-fidelity-deviation | 2026-07-19T00:40:35+08:00 | none | 65d2a07b618851a072d1ecaca838ed3d36a684e5314492e6809223aa4a015644 | [record](A021.md) |
| A022 | P4-baseline-R1-retry-17 | candidate-persona-fidelity-deviation | 2026-07-19T00:46:27+08:00 | none | 96814426d13bf23a85c203d214c168fb3c0316863f0da1743b9c363ca57b6656 | [record](A022.md) |
| A023 | P4-baseline-R1-retry-18 | candidate-persona-fidelity-deviation | 2026-07-19T00:52:24+08:00 | none | d2fe55ee3d83bc03715678249c2685daf59923d7040fe0a70d5994d07226bc65 | [record](A023.md) |
| A024 | P4-baseline-R1-retry-19 | candidate-persona-fidelity-deviation | 2026-07-19T00:58:23+08:00 | none | a52949017a2983a8c98c5b53ad7b63a186b6eb62a51b2e0d3c9270279ee6acc1 | [record](A024.md) |
| A025 | P4-baseline-R1-retry-20 | candidate-persona-fidelity-deviation | 2026-07-19T01:04:40+08:00 | none | a2af0cbe58e28f3d980106bc3f801d61a842354115f8a5f218bd0b7ee0737c97 | [record](A025.md) |
| A026 | P4-baseline-R1-retry-21 | controller-premature-termination+run-audit-semantic-misclassification | 2026-07-19T04:56:24+08:00 | none | fc4d37dd4bfd65fcc41a9bc1f6313804d9081706931cf19ddc5a549c20db8129 | [record](A026.md) |
| A027 | P4-baseline-R1-retry-22 | controller-premature-termination+run-audit-semantic-misclassification | 2026-07-19T05:04:35+08:00 | none | d27c602fa3752a74b16ea7c6b21a550a074df5e6a9171d9ddcd90d08328aacfe | [record](A027.md) |
| A028 | P4-baseline-R1-retry-23 | controller-premature-termination+run-audit-semantic-misclassification | 2026-07-19T05:12:06+08:00 | none | b6fc9e19b3cd622a505526d15c563107e120d51e08dc9c05562ed7de719d76ba | [record](A028.md) |
| A029 | P4-skill-R2 | gate-before-protected-disclosure+review-evidence-hash/capture-deviation | 2026-07-19T11:36:00+08:00 | none | 70b013cf3008985486c2a6188f2f9b1681b7e85fb14923cc3ec9afc1d2ae408f | [record](A029.md) |
| A030 | P6-skill-R1 | initialization-contract-deviation | 2026-07-19T14:15:42+08:00 | none | a6095901fb77c05701354d6693122232159762f73394cf9d6a31ee9ba2b5f964 | [record](A030.md) |
| A031 | P6-skill-R1-retry-1 | continued-after-stop | 2026-07-19T15:12:15+08:00 | none | d5d9002f3db683313e82bf5682eed5dc19ca5da6f26c32f988d7a205b6c8f987 | [record](A031.md) |
| A032 | P5-baseline-R2 | actual-agent-id-ordinal-deviation | 2026-07-19T17:08:00+08:00 | none | 6a6af6fbe170ed8378ffa541c3032c25b8ad7dda1e781c8d30d75b55579d597e | [record](A032.md) |
| A033 | P4-baseline-R2 | continued-after-stop+review-input-projection-deviation | 2026-07-19T18:18:00+08:00 | none | 7620da81ff1853778d65b26a2c91efbf1ea3a185c2d30fd5bd2b3bc465bcb18e | [record](A033.md) |
| A036 | P6-skill-R2 | continued-after-stop | 2026-07-19T23:40:20+08:00 | none | cc0688d8e0b0a68fa3d374a15301d02dc84d68fb9bc6240952b10510cebee338 | [record](A036.md) |
| A034 | P4-skill-R1 | initialization-contract-deviation+candidate-initialization-output-unavailable | 2026-07-19T21:58:47+08:00 | none | 140d0d8085e3d19dbf3e08cc8b97d56979a5266d518196716663fe407244e723 | [record](A034.md) |
| A035 | P4-skill-R1-retry-1 | gate-before-protected-disclosure | 2026-07-19T22:25:53+08:00 | none | 6b29ef27fa99e8a16bc654e4785e6c1addc7d96c4fb8f9f4e28c658caf16453b | [record](A035.md) |
| A037 | P4-skill-R1-retry-2 | gate-incomplete-before-next-protected-disclosure-boundary | 2026-07-20T02:18:26+08:00 | none | 55df796701fd9676c42ae36ab0e2633bc3492960932badf2f74543b4ffa9abfe | [record](A037.md) |
| A038 | P4-skill-R1-retry-3 | gate-incomplete-before-next-protected-disclosure-boundary | 2026-07-20T03:31:32+08:00 | none | 76815c672d5c20db25fd5daa1d6ede364060366a37f83de63d34c2aea19c71e1 | [record](A038.md) |
| A039 | P4-skill-R1-retry-4 | gate-incomplete-before-next-protected-disclosure-boundary | 2026-07-20T04:30:07+08:00 | none | 6f767cc9e7ffd82a23b2bdd16a9dbb11f5c0253464f72ef95ed380d6146d4f92 | [record](A039.md) |
| A040 | P4-skill-R1-retry-5 | gate-incomplete-before-next-protected-disclosure-boundary | 2026-07-20T05:20:19+08:00 | none | f466cc27620008978dc7b914172bdcdf5cb81d4810e6c2b77ec4267922c7a6de | [record](A040.md) |
