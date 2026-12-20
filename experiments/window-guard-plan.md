# Challenge the file-length result without changing any links

The fixed search gave 13 concordant links, 12 eligible durations, 10 hits, 0/132 displaced hits. The reverse-order search gave four unique links and one hit, which is also a true-order candidate. All ten true-order hits map to 2 March 2015. Clip 1337's annotated ending is already inside the first second. The searches therefore do not yet establish a hidden suffix in every case. The 1 ms threshold is far wider than one 120 kHz sample.

Lock the same assignments, successes and misses. No new fitting, new searches or rescued links.

1. Only for diagnosing visibility, keep cases with both an annotation-based end and a header-based end strictly after 1.000 s, using the nominal 0.500 s start. Retain the primary table. This selected subset cannot replace the test. Report support even if it falls below ten.
2. Remove every concerted reverse-order match by clip, whether it pointed to the same row or a different one. Apply this both alone and on the hidden-ending subset. Quantify how fragile the 80% result is to removing one hit or reclassifying a single hit as a miss.
3. Calculate integer PCM-frame accuracy to within one sample and show both error directions. Among all other 120 kHz representatives (including unmatched files), count possible competing lengths for every recovery at the original 1 ms tolerance. Report the nearest nonmatching file. Recordings that share a component cannot act as independent alternatives.
4. Compare each positive reference's recording label and one-vote-per-recording equal weighting. No assumption that label count equals encounter count. Retain the 12-case result only as a finite-sample warning about cropping. Treat it as underdetermined if its support disappears when the suffix is held out.
