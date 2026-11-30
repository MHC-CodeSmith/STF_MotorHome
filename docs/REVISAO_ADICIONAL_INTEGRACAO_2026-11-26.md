# Aurora Solar — additional findings and revision actions

Third review pass, 26 November 2026. This companion records new evidence and concrete additions beyond the technical review and the hypotheses/explanation review. It is an independent professor-style assessment, not an official grade. Printed report page numbers are used; PDF page = printed page + 1.

Same audited report and code snapshot: MHC-CodeSmith/STF_MotorHome, commit 371dfe22a54ca0fcb125492a68b55a4263ae77e3, scenario maxeon1560_independente. No report equations, configuration, component selections or official results were edited. Small independent checks and four fixed-policy mission replays were performed; there was no new CFD run or global optimization. Supporting calculations are in additional_review_checks.json and continuous_load_sensitivity.json.

The most consequential new component finding is that LG’s official manual excludes mobile applications for the selected washer family. Other new checks identify a confounded solar comparison, incorrect initial-energy attribution, and operational-state gaps.

## 1. Correct the interpretation of the four solar schedules — pp. 6–7

The text introduces the comparison as separating portable-panel availability from operating time, and says the portables face north at 45°. But the generator selects the best orientation separately for each schedule. The archived results show 45° north for the stationary and 18–02h cases, versus 75° west for the 08–16h case.

Recomputing just the daytime case with the same 15-minute solar method gives 0.2695 kWh from portables at 45° north, compared with the reported 0.3713 kWh at 75° west. Including the same roof, the totals are approximately 6.2094 and 6.3112 kWh. The orientation change adds about 0.102 kWh, or 38% of the small portable contribution, but only about 1.6% of total daytime-case generation. The large benefit of preserving daylight for deployment remains; the comparison's explanation needs correction.

Choose one of two valid presentations: hold orientation at 45° north to isolate schedule; or retain the existing numbers and add the orientation of each row, describing each as a separately optimized fixed orientation. If room permits, show the fixed-orientation baseline and optimized daytime value together. Do not describe a jointly changed orientation/schedule as a one-variable comparison.

This qualifies my earlier favorable assessment of the solar comparison: it is useful, but not fully controlled as written. Evidence: scripts/analisar_geracao_portateis_p5.py, its per-case max(grade.items()) selection, and p5_geracao_portateis/resumo.json.

Suggested wording: “As orientações dos portáteis foram otimizadas separadamente para cada janela: 45° norte nos casos parado e 18–02h, e 75° oeste no caso 08–16h. Assim, a tabela compara políticas de operação com orientação própria, e não apenas o efeito isolado do horário.”

## 2. Correct attribution of the first 539 km — p. 36

The statement that the initial battery sustains 539 km until the reserve is reached attributes the whole first phase to the initial charge. Under the same constant-efficiency model at 20.5 km/h, consumption is 0.197590 kWh/km. A 98 kWh pack starting full and ending at 10% provides 88.2 kWh, enough for about 446.4 km without solar.

Travelling the rounded 539 km requires about 106.5 kWh. Therefore approximately 18.3 kWh of solar energy must also enter the traction battery before that reserve transition, subject to rounding and the discrete transition definition. The transition distance itself is not shown to be wrong; its explanation is.

Change the sentence to say that the combination of initial charge and solar received during the first days sustains about 539 km. This distinction strengthens the physical explanation of the transient-to-solar-limited regime and prevents double attribution of solar energy to a later phase.

Suggested wording: “A carga inicial, juntamente com a reposição solar recebida nos primeiros dias, sustenta cerca de 539 km até a primeira chegada à reserva. Sem reposição solar, os 88,2 kWh disponíveis até 10% de SOC corresponderiam a aproximadamente 446 km no mesmo modelo.”

## 3. Add an explicit continuous-load and stopped-state budget — pp. 13, 23, 35–36

The 700 W traction auxiliary hypothesis applies only while moving. The service model includes 18 W inverter idle consumption, so that item is already counted. The models do not explicitly establish actual vehicle-awake, traction charging-control, communication, or selected cooling/fan demand during the long stopped periods. Some of those loads may be zero, included elsewhere, or supplied by another bank; the report needs an allocation rather than an invented allowance.

To test importance, I added explicitly hypothetical constant demands at the service-bank energy boundary while leaving speed, departure, reserves, generation, efficiency and dispatch unchanged. Five-minute resolution reproduces the original policy at 214.78 days. The following are sensitivities, not estimates of OEM standby consumption and not optimized replacements for the published leader.

| Additional constant demand | Added energy per day | Same-policy elapsed trip |
|---|---|---|
| 0 W | 0 kWh | 214.78 days |
| 25 W | 0.60 kWh | 236.78 days |
| 50 W | 1.20 kWh | 263.80 days |
| 100 W | 2.40 kWh | 343.76 days |

All four replays reach 7000 km conditionally and close their energy balance within about 3.1×10^-9 kWh. This establishes sensitivity to a small continuous energy demand; it does not validate any new physical load. A new load physically drawn from the HV battery or operating only during charging requires a different time profile and energy boundary.

Add a small operating-mode table listing which loads are active during driving, solar charging, occupied parking and sleep. For each missing load, identify whether it is included, unknown, or assumed zero, and which bank supplies it. Do not add the existing 18 W again. Prioritize this before refining an optimum by another tenth of a kilometre per hour.

## 4. Close the cabinet-to-cabin heat and airflow connection — pp. 12, 26–27

The report calculates 444 W of inverter heat at 4000 W AC output and 90% efficiency, then 145 m³/h cabinet airflow for a 10 K rise. The cabin A/C model separately assumes 100 W equipment heat and 62 m³/h fresh air for two occupants. These quantities cannot be connected without a duct/heat-boundary definition.

| Cabinet airflow arrangement | What enters the cabin model | Required report addition |
|---|---|---|
| Cabin → cabinet → cabin | Conversion heat returns indoors; no fresh-air credit from recirculation | Assign conversion heat to the cabin heat balance. |
| Cabin → cabinet → outside | Exhaust requires replacement air; at the 145 m³/h design flow it exceeds the 62 m³/h ventilation case | Recompute sensible/latent makeup-air load and fan demand. |
| Outside → cabinet → outside | Heat is rejected in a separate stream; no automatic indoor ventilation benefit | Define separation, inlet temperature and heat transfer through the cabinet. |

Even at 1.15 kW AC output, the assumed 90% conversion produces about 128 W before the separately counted 18 W idle term. This shows why a 100 W generic equipment allowance needs an explicit breakdown if converter heat is indoors. Do not automatically add the full 444 W to the nominal A/C case: 4 kW output is a different operating point. Some of the original 100 W may already represent electrical losses; avoid double counting.

Likewise, combining 49.1°C closed-cabin inlet air with a 10 K cabinet rise gives 59.1°C outlet air. This is a consistency warning for the passive parked case, not a predicted battery-cell temperature or proof that the components overheat. Define local inlet/exhaust temperatures, fan control and relevant component ambient limits. The cabinet's air source and heat sink determine whether the claimed A/C margin survives.

## 5. Make the washing-day water scenario explicit — pp. 13 and 18

The report gives 60 L/day household demand, 68.8 L per wash, 100 L clean capacity and 70 L grey capacity. The LG product page identifies 68.8 L as washing consumption [S3]. On the listed washing day, total draw is at least 128.8 L. Under the repository's 90/10 household grey/black split, grey production would be 54 + 68.8 = 122.8 L without disposal. Thus one morning refill and one end-of-day disposal do not support that combined day.

The repository already handles the problem with an extra refill/disposal before washing. In the archived auxiliary-700 W sanitary example, day 7 contains an additional stop at 16:30–16:45, followed by washer admission at 16:45–17:00. This is an example from the earlier sanitary replay family, not a new proof of the exact final 18h mission. Its summary explicitly says station availability is unproven and mission energy was not recomputed.

Bring the necessary operating assumption into the report: washing occurs at a suitable service stop, or with a stated additional refill/disposal opportunity. The report already admits daily servicing; explain why washing days need more than that ordinary event. Do not demand a full infrastructure map for the academic design-day problem, but do not present energy autonomy as independence from water supply and disposal.

Drying also needs water supply according to the LG manual [S4]. Its extra litres are not established by the 68.8 L washing specification. Mark drying water as an unresolved demand rather than silently assuming zero or inventing a cycle volume. This can affect the tank and servicing decision even if drying occurs only weekly.

## 6. Reconcile the 100 L water state between mass and operations — p. 18

The inventory explicitly contains 85 kg in the clean tank plus 15 kg in the boiler, totaling 100 kg. The operational water files instead initialize clean water at 100 L and do not carry a separate boiler state. These are different state descriptions unless the clean-water state is explicitly defined as aggregate potable water including boiler storage.

Choose one consistent representation. If it is a physical clean tank plus a full boiler, use both states and explain which volume can actually be withdrawn while the boiler remains flooded. If 100 L is an aggregate accounting variable, define its allocation and usable fraction rather than equating it automatically to tank contents. If the intended installed loading is a full 100 L clean tank plus 15 L boiler, the water mass is 115 kg and the mass moments must change.

The present evidence establishes a mismatch in bookkeeping definitions. It does not justify automatically adding 15 kg, because the mass inventory deliberately already includes the boiler water within its 100 kg total. Avoid fixing one model by silently double counting another.

## 7. Check installation envelopes against actual manufacturer instructions — pp. 15–18

Victron's manual for the selected 48/5000/70-50 GX includes a 10 cm cooling-clearance requirement and continued access after installation [S1]. The repository does reserve a 100 mm envelope. Therefore the report's “2 mm to inverter access” does not mean only 2 mm between the battery and inverter casing, and should not be reported as a 98 mm violation.

There is, however, a more specific issue: scripts/detalhar_rotas_cad.py checks that envelope against layout equipment boxes, not the entire bed structure. In the shared local coordinates, the inverter reservation reaches z = 0.945 m, while the side bed beam begins at z = 0.930 m. Their x/y extents overlap, giving a 15 mm intrusion into the reserved box. This is not a collision with the inverter casing. It shows that the archived empty equipment-collision list is not a full clearance check of the furnished assembly.

Add the bed frame, panels, connectors and retained access spaces to the final assembly check. Then identify which surfaces are mounting planes and which require free space according to the manual. A complete annotated clearance view is more useful than saying the envelopes fit. Manufacturer instructions, not a visually plausible render alone, should define the relevant installation envelope.

For layout B, the stored washer-door free extension is 0.474 m versus 0.480 m required: it is approximately 6 mm short. The p. 15 wording about “only 6 mm” should make the sign clear. This remains a valid reason to reject B; it is a deficit, not a demonstrated positive opening clearance.

## 8. Reconsider the specified washer: LG excludes mobile applications — pp. 13–14

The exact-model LG manual MFL71425659 Rev.01 (2019), mirrored by a retailer, explicitly excludes mobile applications. More decisively, the official LG-hosted Rev.09 (2023), for the CV9011*C4A family, retains the same restriction on printed p. 12 [S4, S5]. It also specifies installation clearances of 100 mm behind and 20 mm at the sides.

The newer manual's searchable web extraction omitted the restriction, which initially suggested a revision difference. Visual inspection of the actual page corrected that interpretation: both revisions exclude the intended mobile application. This is an established manufacturer-selection conflict, not merely a missing road-vibration test or a vague request for validation.

The report should reconsider this selection and identify a washing/drying solution documented for the intended application, or present the current appliance as a noncompliant conceptual placeholder pending explicit manufacturer-supported suitability. Operating it only while parked does not by itself establish an exception to the stated application restriction. A secure mounting calculation and adequate door opening cannot resolve that conflict.

This does not mean the course project must demonstrate full vehicle certification. It means its specified appliance should be suitable for the claimed use, or the conflict must be made explicit. If the selection changes, revisit mass, envelopes, water, electricity, cost and the washing-day operating plan together. No replacement component has been selected in this review.

## 9. Explain the instantaneous charging-power limit — p. 33

The 3 kW minimum-output case is useful, but its zero distance deserves a physical explanation. In the archived 15-minute full-stationary case, roof plus portables peak at approximately 2.108 kW at the modeled PV boundary. At 90% DC conversion, the corresponding output is about 1.897 kW before allocating energy to services. The 3 kW output threshold is therefore never reached in that particular fixed-orientation case.

Daily generation of 14.49 kWh does not imply the source can supply 3 kW at any instant. Add this distinction beside the table or add a horizontal minimum-power line to the generation plot at the same energy boundary. Do not mix input and output thresholds. The peak quoted here is from this archived 45° north case, not a proven upper bound over every possible orientation or a selected charger's specification. Buffered discharge would be a different architecture requiring its own hardware and losses.

This short explanation helps defend why a large daily energy integral can coexist with zero accepted traction charge. It is more informative than only listing how many solver cases were run.

## 10. Add an AC distribution and operating-mode schematic — pp. 10–11

Figure 9 is honestly labeled a conceptual energy-allocation diagram. Retain it, but add a compact functional single-line view of the service installation: DC bank and protection, inverter, AC distribution/protection, 12 V converter and major load branches. Show protective-earth/chassis treatment and how the selected inverter's operating mode is represented. Final ratings must come from actual selected cables, loads and manufacturer guidance, not invented values in a drawing.

The selected MultiPlus-II GX has different behavior on AC-out-1 and AC-out-2; the latter is unavailable during battery-only operation. Its manufacturer documentation also describes the neutral/ground relay and residual-current protection arrangement [S1]. The solar-only mission cannot assume a boiler or A/C remains powered merely because it is connected to a terminal called an AC output. The report does not currently assign branches, so this is a required design clarification, not evidence that those appliances have already been wired incorrectly.

A 48 V fuse fault-current sweep answers a different question from AC distribution and protection. The additional schematic makes item 7 reviewable without turning the academic PDF into an installation manual. Keep the hypothetical HV charging branch visibly distinct and unresolved.

## 11. Explain why the heavier portable panels remain selected — pp. 7–8

The report compares the current 84 kg set with a 44.8 kg set for the Lightweight alternative, including the stated accessory allowance. Both have 1600 Wp and approximately the same modeled energy under the common thermal assumptions. The potential 39.2 kg saving is about 19% of the nominal 207.2 kg PBT margin. That makes the choice worth explaining.

Do not automatically replace the panels: source confidence, delivered cost, availability, support hardware, durability, handling and actual thermal coefficients may differ. Rather, add a short statement of the decisive criterion or identify the current set as a retained baseline rather than a demonstrated optimum. The present candidate energies partly share assumed coefficients; they do not establish equal measured performance.

The revision should also put candidate costs on a comparable delivered-cost basis before making an economic recommendation. This is an opportunity to turn an existing comparison into an engineering decision without adding a large new study.

## 12. Add evidence that clarifies integration without bloating the report

A small number of targeted replacements would improve the PDF more than another general literature page.

| Addition or change | Where it belongs | What it demonstrates |
|---|---|---|
| Orientation column or common-orientation baseline | Solar operating-case table, p. 7 | What the comparison actually holds constant. |
| Operating-state load table | Service/mission discussion | Which auxiliary loads exist while stopped or charging. |
| Heat/airflow path on cabinet sketch | Cooling and A/C discussion | Whether heat and fresh air cross the cabin boundary. |
| One ordinary day plus a washing-day water schedule | Interior specification | Why refill/disposal assumptions make the tanks feasible. |
| Final clearance view including structure | CAD/layout figures | Access and cooling space around real selected equipment. |
| Explicit initial-plus-solar explanation | First-reserve discussion, p. 36 | Correct energy attribution in the early trip phase. |
| One integrated result-status sentence | Final table/conclusion | Which requirements are demonstrated and which remain conditional. |

Use a scenario crosswalk when comparing thermal results: moving at 40/80 km/h; hypothetical 205 kW motor peak; five-second prescribed brake event; parked closed cabin without occupants; occupied cabin at 33°C; 20/80 kW external charging; and low-power solar charging are different cases. Do not sum all their worst heat or electrical loads as though they occur together. In particular, 80 kW charging heat is not automatically the solar-charging heat load.

For figures, preserve units and common color scales where comparisons are intended, show the exact plotted quantity and operating case, and retain enough labels to distinguish mean from maximum and steady from transient. The known decimal-format errors in p. 19 remain a priority correction. No new “milliwatt resistance” error is asserted: the apparent mW in extracted text is an Omega-font extraction artifact; the TeX source correctly uses milliohms.

Add one short reproducibility line giving the code repository, audited commit/scenario and where the calculation sources can be found. This complements the memorial but does not establish instructor acceptance of the previously requested omission of code listings from the PDF. Preserve the agreed concise narrative and the eight author names; neither needs an unsolicited redesign.

## 13. Recommended order

First resolve the existing major findings: traction-charging feasibility, consistent propulsion losses, radiator temperature criterion and final mass moments. Add the manufacturer-excluded washer application to this priority group; it can require a different component and updated integration.

Then correct the two newly verified interpretations: per-case orientation and attribution of the first 539 km. These can be addressed with precise wording and the appropriate comparison table; they do not require a new CFD campaign.

Next close operating-state loads, cabinet heat rejection, water-state definitions and washing-day servicing. The small-load replay demonstrates that an omitted continuous demand can matter more than the last numerical refinement of departure time.

Finally verify installation/applicability evidence and make the final figures and summary reflect the actual conditional scope. Mark open evidence explicitly; do not turn an unconfirmed parameter into a manufacturer datum. The report need not grow substantially: replace vague adequacy statements with specific boundaries, criteria and operating assumptions.

## 14. Sources and reproducibility

[S1] Victron Energy, MultiPlus-II GX manual, Rev.13, July 2026; applies to the selected 48/5000/70-50. Sections 8.1 and 8.4 and the operating/configuration descriptions support the clearance and AC-output observations. https://www.victronenergy.com/upload/documents/MultiPlus-II_GX/2983-MultiPlus-II_GX-pdf-en.pdf . Manufacturer guidance is used for evaluating the selected component; no separate legal certification claim is made.

[S3] LG, CV9011WC4A official product specifications: washing water 68.8 L, cold-water washing energy 0.29 kWh/cycle, product/door-open dimensions. https://www.lg.com/br/lavanderia/lava-e-seca/cv9011wc4a/ .

[S4] LG, MFL71425659 Rev.09_101223, CV9011*C4A, official manual. Mobile-application exclusion and installation clearances: printed p. 12 (visually verified, omitted by the searchable web extraction); water supply during drying: p. 31. https://gscs-b2c.lge.com/open/downloadFile?fileId=oERSXn2h4HplpC687qHZKA .

[S5] LG, MFL71425659 Rev.01_061219, CV9011EC4A/CV9011WC4A, manufacturer-authored manual mirrored by a retailer. Mobile-application exclusion on printed p. 11. https://www.redeschumann.com.br/public_html/10023438_lava-e-seca-lg-11kg-com-inteligencia-artificial-cv9011wc4a-branco.pdf . The application exclusion is confirmed in the newer official revision as well.

Local evidence: integrado_maxeon1560/p5_geracao_portateis/{resumo.json,horario_casos.csv}; integracao/{inventario_massas.csv,layouts_massas.json,agua_operacao_14dias.csv}; otimizacao_grade/sanitaria_cronologia.csv and sanitaria_cronologia_resumo.json; rotas_instalacoes/resumo.json; scripts/analisar_geracao_portateis_p5.py, detalhar_rotas_cad.py, fechar_i29_velocidade.py; relatorio/montagem_cad.py; and src/motorhome/reconciliacao.py. Some sanitary checks are an earlier replay family; they are not claimed to be an integrated replay of the final leader.

Reproduce the small checks with the existing review Python environment and additional_review_checks.py. The fixed-policy continuous-load sensitivity is reproducible with continuous_load_sensitivity.py. Both read the archived resolved scenario without writing new configuration receipts. Their absolute repository path must be adjusted if the isolated checkout is moved. All new loads are deliberately hypothetical; official project inputs and the submitted PDF remain unchanged.
