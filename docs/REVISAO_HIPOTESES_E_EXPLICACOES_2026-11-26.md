# Aurora Solar — hypotheses, reasoning and evaluation review

> Later evidence: the additional review identifies separately optimized portable orientations in the four solar cases, plus new integration findings. See REVISAO_ADICIONAL_INTEGRACAO_2026-11-26.md; the favorable comparison assessment below is qualified accordingly.

Companion to the independent technical review, prepared 26 November 2026. This assessment adopts the rigor requested for a professor-style evaluation; it is not written by Professor Tibiriçá and is not an official grade.

Scope: the submitted 41-page PDF, the 2026 project brief, the SEM0571 booklet v0.4, and targeted source-code checks at commit `371dfe22a54ca0fcb125492a68b55a4263ae77e3`. Report page numbers below are printed pages; add one for PDF page numbers. This companion evaluates what a reader can understand and defend from the report, separately from whether the repository contains working code. No report or physical model has been changed. The earlier 166-test run is retained as evidence; no new full simulation or CFD campaign was run for this companion.

## 1. Evaluation judgment

The report has substantial numerical work, reasonably clear physical equations, useful comparisons, and unusually candid disclosure of missing manufacturer information. Its weakness is not a general absence of hypotheses. The weakness is that many hypotheses are disclosed but only partly justified, and their consequences are not always carried into the design decisions and final answers.

For example, p. 5 says the motor efficiency map is a model rather than a measurement; pp. 19 and 23 explicitly separate numerical verification from experimental validation; p. 33 states that solar traction is zero without the hypothetical interface; and p. 37 avoids claiming a global optimum. These are real strengths and should remain. A review that says none of these qualifications exists would be unfair.

However, saying that a value is assumed does not explain why that value is credible for this application. A sensitivity range does not establish that the real component lies inside it. A converged calculation does not establish that the chosen geometry or boundary conditions represent the vehicle. The report currently supports a conditional concept and model-based comparisons more strongly than it supports a fully specified, feasible integrated motorhome.

The booklet, pp. 5–7, is particularly relevant: quantify requirements, identify influential variables, and distinguish functional, optimal and functionally optimal designs. A design cannot be called functionally optimal merely because a search ran successfully if important functional constraints remain unresolved. The brief requires a calculation memorial, specifications, sources, simulations, item results and an oral defense. It does not supply official grading weights; the framework below is an assessment aid.

| Evaluation dimension | Assessment of this report | What would improve it |
|---|---|---|
| Explicit requirements and scenarios | Generally good | Separate prescribed conditions from team assumptions and scenario exceptions. |
| Identification of hypotheses | Good, with local omissions | Preserve the honest labels; identify assumptions in final answers as well. |
| Physical justification of hypotheses | Partial | Explain choice, applicability, likely bias and consequence for the decision. |
| Mathematical and numerical method | Substantial, sometimes compressed | Define domains, boundary conditions and nominal parameters beside each model. |
| Interpretation of graphs | Uneven | Link observed trends to mechanisms and to a design action. |
| Verification and validation | Good numerical awareness; limited physical validation | Quantify what each check establishes and what remains unsupported. |
| Integration and feasibility | Weakest dimension | Reconcile the motor model, energy interface, thermal criterion and final inventory. |
| Traceability and final synthesis | Partial to good | Carry conditions, evidence status and relevant margins into the summary. |

## 2. What counts as a well-explained hypothesis

Each important model should let the reader reconstruct the chain: question → physical system → simplifications → equations → inputs and sources → numerical method → result → verification → design consequence and validity limits. This can be done in a short paragraph around the existing equation and figure. It does not require a long tutorial or pasted code.

For a consequential hypothesis, answer five questions: What is assumed? Why is it appropriate here? What evidence or range supports it? In which direction can it alter the result? Could that change the selected component or the feasibility conclusion? If the direction is unknown, say so rather than calling the assumption conservative.

Distinguish four kinds of input. First, prescribed conditions: São Carlos, clear 21 June, ambient 25°C unless otherwise specified, 50% RH and zero ambient wind. Second, manufacturer information tied to a particular variant. Third, team decisions such as three service batteries, portable deployment, load schedules and SOC reserves. Fourth, modeling assumptions such as constant efficiency, equivalent geometry and heat-transfer coefficients. A number taken from a different vehicle, product family or material study is a reference estimate, not an OEM datum for this vehicle.

“Conservative” must name the output and regime. A larger rolling coefficient increases flat-road energy demand within the road-load model. A 90% efficiency may overestimate heat near a high-efficiency operating point but underestimate electrical demand at low torque. Omitting solar shading may increase predicted cabin heat gains, while other omitted exchanges act differently. Multiple simplifications do not automatically combine into a conservative vehicle prediction.

The following findings distinguish an explanation-only improvement from a missing analysis or an unresolved physical design. Editing prose cannot repair inconsistent equations or establish a charger that has not been selected.

## 3. Introduction, literature and design criteria — pp. 2–4

The introduction correctly states the design-day conditions, two-person purpose, separate energy banks and hypothetical DC charging branch. The objectives identify the requested calculations. The attribution to the earlier student work is visible; attribution should be preserved, while all physical claims and design decisions still need their own evidence.

The literature review is concise but mostly describes technology classes. It gives little support for why a commercial van is the chosen solar platform, why separate banks are advantageous despite interface complexity, or which prior vehicle demonstrates a comparable energy/mass/aerodynamic compromise. The existing external comparisons in the first review should be converted into a short, condition-matched discussion. A solar prototype's distance with a full initial battery plus sunlight must not be used as a benchmark for solar-only daily distance.

The selection table is useful, but some criteria are not quantified. “Access” should identify the service envelope; “33 h with lower mass” should name the autonomy target and acceptable SOC interval; the A/C choice should acknowledge its dependence on curtain performance and actual rated conditions. No weighted decision matrix is necessary for every part. Two realistic alternatives, a criterion and the reason for rejection are enough for major choices.

Define success explicitly: a numerical answer to each item, a concept satisfying the modeled requirements, or a build-ready conversion? The report delivers the first substantially and the second conditionally. Avoid presenting the third as a completed outcome. A course project need not prove automotive certification; it does need to identify which missing component information prevents its own claimed function from being demonstrated.

## 4. Vehicle specification, mass and structural reasoning — pp. 4–6, 13–18

OEM retention is a reasonable scope choice, and the report repeatedly distinguishes reference parts from confirmed installed equipment. Nevertheless, preservation of an OEM system does not establish its capacity after conversion. Tyre capacity, axle ratings, roof load, brake identity and mounting capacity answer different questions. A useful specification sentence states both what is retained and which required capacity has not been confirmed.

The mass table is readable and its 4042.8 kg sum reproduces. Explain the base-mass convention, two 80 kg occupants, luggage, food and the 100 L water allocation without double counting. State whether water means a fixed total moving among clean, grey, cassette and boiler tanks, or a particular loading state. The reader should be able to identify the loading case behind both total mass and axle moments. A mass sensitivity envelope is not a probability distribution and does not replace a stated nominal loading case.

The CAD discussion admits that the battery elevation changes CG by 9.4 mm, but the final inventory and CG retain the earlier coordinates. That is an integration correction, not a wording issue. Likewise, the 33.1 kg plate allowance can only be omitted by identifying the specific reserves it replaces. Nominal 1–2 mm clearances need to be described as fit concerns; they cannot establish access after connectors, tolerances and vibration are considered.

For the bed, pp. 18–19 give materials, sections, cases and utilization ratios. Explain which elements are idealized as beams, their supports, load paths and why the 2× kneeling, 3g and 5g cases were adopted. These are team design loads unless supported by an applicable requirement. Utilization 0.833 is a result of those assumptions, not a general safety approval. The boiler mounting utilization 0.99 merits particular attention to omitted tolerances and substrate failure. Keep the existing exclusions for welds, pull-out and vehicle structure. A member stress check does not validate the connection into thin bodywork.

## 5. Motor, reduction and road load — pp. 5, 19–21, 31–32

The torque/power envelope has a comprehensible basis: 205 kW divided by 410 N m gives 500 rad/s, or about 4775 rpm. Explain that the corner is inferred from the two published maxima under the constant-torque/constant-power approximation, rather than a published full OEM curve. The gear ratio and reduction efficiency are correctly labeled assumptions.

The efficiency equation is useful, but a single imposed efficiency at the corner cannot identify the four loss components or establish their behavior at low torque. The 60/25/10/5% split and the exponents need an engineering reference, or must be described as an illustrative loss model normalized at one imposed point. “Calibrated” may suggest agreement with measured data that are not supplied. The inference from an assumed map to actual vehicle efficiency remains weak even if the generated contour plot looks plausible.

More seriously, the consumption and mission calculations use a constant 0.90 battery-to-wheel efficiency rather than this map. The first review quantified the consequence: using the report's own map with explicitly assumed 0.98 inverter efficiency gives about 0.256 instead of 0.198 kWh/km at 20.5 km/h, and about 282 instead of 215 days for the same driving policy. That is a consistency sensitivity, not an actual-vehicle forecast. Explaining the two models separately cannot justify treating them as one integrated prediction.

The report does explain the physical origins of rolling loss and quadratic drag, and the one-at-a-time comparisons on pp. 31–32 are a good example of explanatory writing. The remaining weak point is justification of the selected Cr and auxiliary load. Explain what the 700 W includes and how it is kept separate from the 7.23 kWh/day habitation load and any fan or cooling loads. Call Cr = 0.012 a selected road scenario, with an uncertainty range rather than a measured property of the fitted tyre. Explain why coefficients are held constant with speed and temperature.

The 8100-case power envelope shows the peak motor can cover the modeled resistive demand; it does not establish continuous thermal capacity. Keep that distinction near the comparison rather than relying on a later caveat.

## 6. Aerodynamic CFD — pp. 19–20

The report deserves credit for naming RANS/SIMPLE, the SST model, domain size, speed, moving ground, stationary wheels and wall functions. It also correctly admits oscillatory grid behavior and lack of experimental validation. The area-reference discussion is physically sound once the numerical formatting errors are corrected: Cd changes with reference area, while CdA is the consistent drag quantity.

For an evaluated CFD calculation, the reader still needs a compact physical and numerical rationale: equivalent geometry and omissions; incompressible modeling at the selected speed; inlet turbulence and outlet/lateral/top boundaries; domain placement and blockage; force-integration surfaces; near-wall strategy; and the criterion used to stop iteration. Add a force-history or residual reference rather than relying only on a colorful field image. A small residual is not the same as a stable integrated force.

The mean body y+ of 304.6 is already disclosed. The archived distribution and first-order upwind scheme justify asking for a wall-treatment and discretization discussion; a mean alone cannot characterize local adequacy. Do not claim a reliable numerical uncertainty from the small span of the three oscillatory Cd values. Reporting all three is useful evidence, but it does not establish asymptotic grid convergence.

The roof/no-roof comparison is a strength because the report names what is held fixed. Explain it as isolation of the aerodynamic penalty, not a complete alternate-vehicle optimization. Its energy trade-off must compare energy at a common electrical boundary. A much lower historical Fiat Cd is a plausibility warning and a reason to investigate, not a substitute for this equipped geometry's computed value.

## 7. Solar generation and the two-bank energy architecture — pp. 6–11

The distinction between the roof and portable arrays, actual driving windows, setup time and orientation is one of the strongest parts of the report. The four operating cases explain why an installed wattage alone does not determine daily energy. The electrical string-voltage discussion also connects temperature to a concrete MPPT decision.

The model explanation should expose the chain from solar position and clear-sky irradiance to plane-of-array irradiance, module temperature, temperature-adjusted DC power and conversion losses. Give coordinates, altitude, time convention, transposition model, Faiman coefficients and the boundary at which the quoted kWh are measured. Naming pvlib and Faiman is not a substitute for these input definitions. Explain which losses are represented by the aggregate 10% and which conversion stages are separate; this is a request for traceability, not a claim that the present code double-counts them.

Faiman uses empirical heat-loss coefficients. The official pvlib documentation says its default coefficients came from open-rack modules; their application to a roof deck should therefore be justified or tested [E2]. Zero ambient wind does not eliminate natural convection or radiative heat loss, and vehicle motion changes the panel-relative airflow. Do not introduce a moving-panel thermal correction without defining the operating case.

The dominant architecture assumption is physical feasibility of FV-to-traction charging. Figure 9 is explicitly a conceptual allocation diagram, not a wiring design; retain that honesty. Explain where the branch is taken, which converter establishes each voltage, how charging control is maintained, and what hardware supports the minimum power and efficiency. Three catalog converters for the service bank do not establish the DC traction branch. Without a selected and compatible interface, the distance results remain conditional calculations.

## 8. Habitation loads, usable capacity and operations — pp. 6, 13–14

The demand table is better than a simple sum of appliance nameplates. It separates usage, conversion loss and inverter idle demand, and explains that weekly washing and drying are averaged. The nominal/usable distinction between traction and service batteries is also stated correctly.

What is still needed is the operational meaning of the average. The plotted schedule and the scalar average used in the principal mission are different models. A load shifted into a low-solar interval may change SOC feasibility even if daily kWh are unchanged. A wash/dry day can create a deeper discharge than its weekly average suggests. State that the main mission represents averaged usage and identify whether a worst scheduled day has been checked. An average is suitable for a long-run energy estimate; it cannot by itself establish inverter power, instantaneous current or every day's reserve compliance.

Explain the target “24–48 h”: three modules at the chosen 30% floor provide approximately 33.5 h, which lies inside that interval but does not satisfy a separate requirement for at least 48 h. The report should not treat the upper end as achieved. SOC references must remain explicit when switching between nominal service capacity and usable traction capacity.

A simple system-level check makes the architecture understandable. Roof generation alone, 5.94 kWh/day, is already about 1.29 kWh/day below the modeled 7.23 kWh service demand before any additional storage charging loss. With the full stationary array, 14.49 − 7.23 = 7.26 kWh/day remains before traction conversion and other relevant losses. These are preliminary energy balances, not proofs of feasible dispatch. They explain why deployment timing and habitation demand dominate the trip.

## 9. Braking model — pp. 23–24

The report explains the kinetic-energy reduction, subtracts road-load work, specifies initial temperature and gives a genuine r–z conduction equation. It distinguishes hypothetical regeneration and compares meshes and an analytical reference. This is substantial compliance with the requested multidimensional simulation.

The physical idealization is under-explained. The code resolves one annular 8 mm plate and assumes an identical opposite plate. It does not resolve a complete 32 mm solid slab, ventilation fins, hub, pad motion or circumferential hot spots. State the radial dimensions, swept region, axisymmetry, uniform flux convention and which surfaces receive h = 20 and 50 W/(m² K). The reader cannot reconstruct those boundary conditions from the two h values alone.

Explain the assumed linear speed reduction and the time-dependent friction power, and show how the total friction energy becomes heat in one front disc and then in one modeled plate. The 70% front fraction and 90% disc partition need a rationale or sensitivity; they are not established by writing down the vehicle's dynamic load-transfer equation.

A useful check connects the mesh model to physical scales. With the stated properties, thermal diffusivity is about 1.44×10^-5 m²/s and the diffusion length over 5 s is about 8.5 mm, comparable to one plate thickness. A resolved axial gradient is therefore meaningful. The earlier independent audit found only about 0.70% of one disc's input heat was rejected during this pulse. That indicates that assigned convective coefficients are less influential for this particular five-second energy balance than heat partition and active thermal mass; it does not establish their importance in repeated braking or subsequent cooling.

Present the peak as roughly 298°C, not as a physically known 297.82°C. Mesh agreement to 0.026 K is numerical evidence, not physical precision or evidence against fade. No conclusion about a safe brake system follows without an applicable temperature/performance criterion.

## 10. Motor cables — pp. 24–25

The separation of battery DC current and phase RMS current is correct and important. The installation cases show why cable temperature depends on its surroundings. The report also honestly says the angularly uniform r–theta boundary produces a radially symmetric field; this should remain visible.

State that VLL = VDC/sqrt(2) is a maximum fundamental line-to-line RMS voltage under the assumed linear SVPWM regime, not a voltage available at every motor operating point. Torque at lower speed, lower battery voltage, power factor and inverter control can produce a different current requirement. A maximum-power current calculation is not necessarily a maximum-phase-current calculation.

For dimensional clarity, write q''' = I²R'/A with R' in ohm/m, or define R as the resistance per unit length. List conductor and insulation geometry/properties, temperature dependence of resistance, contact assumptions, radiant surroundings and how confinement/grouping modifies the effective boundary. Churchill–Chu applies to a specified orientation and natural-convection geometry; cite that form and its applicability range rather than treating the correlation name as a generic heat-transfer coefficient. The booklet's pp. 12–15 explicitly connect correlations to geometry, dimensionless groups and property-evaluation temperatures.

The 160 kW normal case and 180 s peak are assumptions about duty, not demonstrated continuous and transient OEM ratings. The conclusion “185 mm² meets 125°C” applies to the modeled 382 A normal case; the steady peak table is hotter. It cannot be shortened to “185 mm² is adequate at maximum power.” Explain the initial state of the peak calculation and distinguish conductor limits, insulation ratings, terminal temperatures and allowable current. A finite-duration requirement is legitimate when its duration is justified.

## 11. Closed cabin and the relationship between 1D and 3D models — p. 26

The one-zone equation, initial state and noon result are clearly stated. What C = 200 kJ/K physically includes is not. It is an effective participating thermal capacitance, not simply the mass of cabin air and not automatically the full vehicle or furniture heat capacity. Identify its basis and explain the simplifications in the equivalent box, glazing, thermal bridges and solar absorption.

With the reported C and UA, the time constant is C/UA ≈ 0.85 h. Six hours from the assumed 06:00 start is about seven such time constants. For unchanged forcing history, the influence of a different initial temperature has decayed strongly by noon in this model; uncertainty in solar gains, envelope properties and model form remains. This is the kind of short scale argument that justifies a hypothesis better than listing another arbitrary input.

The CFD is a complementary spatial calculation using an equivalent box and fixed noon-equivalent wall conditions derived from the reduced model. Its transient continuation is 300 s. It is not an independent six-hour simulation of solar radiation through the actual furnished vehicle. Explain initialization, buoyancy approximation, turbulence choice, fixed wall conditions, exclusions and elapsed simulated time. Similar means of 49.1 and 50.3°C are a consistency comparison under related inputs, not independent validation of the physical cabin.

Show what the additional model establishes: spatial nonuniformity within that idealization. “Temperature of equilibrium” should not be used loosely for the noon state of a time-varying transient. The report can state that a one-zone model cannot resolve stratification, while retaining the fact that its noon result is transient.

## 12. A/C sizing and thermal comfort — pp. 26–27

This is among the better-explained analyses: transmission, solar gains, occupants, equipment, sensible/latent ventilation and COP appear in the balance. It also distinguishes one occupant as requested from the two-person project case and explains the curtain sensitivity. Preserve both cases.

Specify the inside humidity target, pressure, assumed ventilation mixing and whether the exterior film coefficient already includes linearized radiation. Otherwise a reader cannot reconstruct the enthalpy difference or tell which exchanges are separate. Zero prescribed external wind does not mean zero natural-convection coefficient. Explain why the cabin orientation and exposed glazing represent the selected noon case.

The curtain IAC of 0.5 is a modeling assumption, not a measured property of the selected REMIfront product. A reference defining IAC does not establish this product's IAC. The ±0.2 range explores sensitivity but does not demonstrate the real value is inside it. The maximum permissible IAC and actual A/C capacity would be more decision-relevant than only quoting a nominal margin.

With two occupants and 62 m³/h, the model needs 2.87 kW without the curtain and 2.31 kW with it. Comparing with 2.7 kW nameplate capacity gives conditional margins; the real capacity at 33°C outdoors and 25°C inside still needs support. COP affects electrical demand, not the thermal load balance itself. The selected 2.6 h/day duty is also an operational assumption: noon steady-state sizing alone does not derive daily A/C kWh. Tie that assumed duty to the service-energy scenario rather than implying it was calculated from the noon load.

## 13. Battery temperature during charging — pp. 28–29

The two-node equations, initial temperatures, 20–80% SOC interval and equal comparison basis are strengths. The sensitivity study makes the nominal 25.9/32.0°C results more informative, particularly because some cases stop at the assumed 45°C threshold.

Explain the positive-current charging convention before the power and reversible-heat equations. Define SOC evolution, the energy or charge-capacity reference, OCV dependence, R dependence and whether imposed power is at the pack terminals. The report gives nominal mass, heat capacity and resistance, but the nominal conductances should be stated next to the equations, not only their ranges. Manufacturer identity does not supply an unreported pack resistance or internal heat-transfer coefficient.

A two-node model represents average pack and coolant temperatures. It does not predict hottest-cell temperature or prove uniform cells. State the physical reason for this abstraction and identify the absent spatial information rather than invoking a Biot criterion without the necessary characteristic length and internal conductivity.

For an explanatory scaling at roughly fixed voltage and resistance, increasing charging power fourfold increases current about fourfold and Joule heating about sixteenfold, while charging duration becomes roughly one quarter. Thus greater temperature rise can occur despite the shorter charge. This explains the trend; the actual trajectory also depends on OCV, entropic heat, thermal storage and cooling.

The 2×10^-7 J balance residual indicates numerical closure, not knowledge of real temperature to such precision. The spread up to 45°C is an envelope of chosen scenarios, not a statistical confidence interval. The 6.35 kW extreme is a heat-generation rate; saying an active cooler must continuously provide at least that rate requires a stated steady or instantaneous design criterion. Thermal storage and target trajectory matter. Keep a required cooling capability distinct from an installed OEM or selected auxiliary chiller.

## 14. Pump, radiator and cooling-loop selection — pp. 11–12, 29–30

The report appropriately combines a published pump curve, Darcy–Weisbach/Haaland losses, a system intersection and an epsilon-NTU comparison. This aligns closely with the booklet's hydraulic and heat-exchanger chapters. It should be one of the easiest sections to defend once the temperature criterion is corrected.

A loop schematic must label coolant order, hot and cold radiator ports, each heat input, branch flows and pressure-loss contributions. Give the straight-pipe length/diameter, roughness assumption, local-loss representation and reference flow for component losses. Explain that static elevation head cancels around a closed filled loop, while local suction pressure still matters for cavitation.

A quick calculation with the stated 20 mm hose, 31.85 L/min, density 1050 kg/m³ and viscosity 1.5 mPa s gives velocity about 1.69 m/s and Re ≈ 2.37×10^4. That supports a turbulent straight-pipe friction model under those property assumptions; it does not establish OEM component losses. Since components account for 68% of the modeled pressure drop, component curves deserve more attention than extra digits in hose friction.

For the radiator, explicitly state a one-pass crossflow model with both fluids unmixed, prescribed UA and air mass flow, mean temperatures and neglected detailed fins/pass distribution. Explain Cmin, capacity ratio, NTU and effectiveness, linking to booklet pp. 37–48. The numerical agreement of 5×10^-6 needs a named metric and units or a clear statement that it is dimensionless. It verifies two formulations of the same idealized exchanger; it does not validate a 650×500×65 mm core.

The 65°C criterion currently refers to inverter inlet but is tested against hot radiator inlet. As the earlier review shows, the cold outlet is 55.1°C in the same nominal solution; the acceptance result depends on actual circuit order and intervening heat. This must be resolved before a pass/fail design conclusion can be made. Also distinguish a steady 205 kW envelope from a real finite-duration peak and include the reducer only in a clearly defined circuit case.

Finally, 1 kg/s air and UA cannot be guaranteed independently of fan/system behavior. A stated core size is not a fan operating point. The existing caveat about unavailable NPSH required is correct: calculating NPSH available alone does not demonstrate a cavitation margin.

## 15. Acceleration, daily range and 7000 km optimization — pp. 31, 33–37

The acceleration equation explains front-axle load transfer and the traction cap. It admits omitted rotating inertia and the actual 90 km/h limiter. Keep the requested 0–100 answer explicit: unattainable with the selected factory limiter; 12.7 s is a model extrapolation after removing it. Gear ratio, torque envelope and radius uncertainty are more consequential than reporting hundredths of a second.

For item 25, the zero initial energy credit and nonnegative credit state correctly distinguish energy generated that day from precharged-battery range. However, zero accounting credit does not mean a real HV pack is operated at physical 0% SOC. Explain the virtual accounting state, physical reserve and any service-bank start/end constraint. State the MILP decision variables, objective and important constraints in words or a compact equation: feasible charge windows, no charging/portables while moving, minimum power, SOC and timing. Name a solver-status/gap criterion for any claim of an optimum within the formulated problem. The count of 630 cases is not itself an explanation of the optimization.

Item 27 explicitly excludes solar. The 68.6 kWh calculation is coherent for that declared baseline, but a maximum daily solar-motorhome interpretation requires another integrated case or an explicit agreed scope. Explain why constant speed is optimal within the particular flat-road, constant-parameter objective. The derivative yielding v* supports the consumption optimum in that model; it does not prove optimality when solar availability and stopping choices are coupled.

For item 29, the repeated clear São Carlos design day is a standardized scenario, already disclosed, not a forecast of coastal weather. Do not demand a full geographical/weather simulator as if the brief explicitly required one. The important scope statement is that the result answers the stipulated idealization and omits route traffic, terrain and weather variability.

Define travel time as elapsed time, including waiting, and distinguish the 18–02h permitted window from actual driving. Table 18 does this well: after the initial reserve transition, only about 1.49 h/day is spent driving at 20.5 km/h. The 214.8 days is not eight hours of daily motion at that speed. Its physical explanation is energy scarcity after the initial battery advantage, not an underpowered motor.

The report already calls its leader the best tested combination and says there is no global proof. Preserve that precision. Explain the search family, bounds, grid and whether speed can vary within a day, departure can vary between days, and portables can reopen after an early stop. Refining the leader from five to one minute supports its time-discretization stability, not optimality over untested policies or uncertainty in motor efficiency and charger behavior.

## 16. Cost, references and final synthesis — pp. 21–22, 37–40

The budget distinguishes a mixed reserve and component quotations and labels estimates; this is good practice. Improve the memorial with one representative imported item calculation showing purchase price, VAT treatment, freight/CIF, tax bases and exchange date. Put equivalent versus exact-model prices in the evidence status. The total cannot close the integrated concept while essential traction-charging hardware is unselected. This is an estimate with a conditional scope; more decimal places do not make it a quotation.

Reference traceability should work at claim level: exact variant, exact quantity, exact property and retrieval date. A general product page or a general chapter on shading does not establish an unreported numerical coefficient. The repository can hold calculation and reproducibility detail, but the PDF must still explain the central physical reasoning. Conversely, code availability is not evidence that every assumed input is physically justified.

The final table weakens some of the good qualifications in the body. Items 25 and 29 should explicitly retain the hypothetical charging condition; item 27 should say no solar replenishment; item 34 should identify mean-node nominal temperatures over 20–80% SOC with assumed cooling. Items 2–5 and 35 should retain reference/assumed status where needed. Keep the existing model label for the motor map and the useful distinction between nominal and usable battery energy. Avoid interpreting the CFD mesh-value span as a confidence interval.

The conclusion currently acknowledges limitations but is too brief to explain the main engineering outcome. State which requirements are met in the model, which are conditional, what actually limits autonomy, and which missing inputs could change the selected design. Prioritize charger feasibility, consistent propulsion losses, thermal-loop interpretation and inventory consistency. A short, technically specific conclusion would be stronger than a generic assertion that the project integrates several technologies.

## 17. Compact replacement wording to adapt in Portuguese

These are suggested explanations, not statements that missing validation or new calculations have already been completed. Adapt them to the final reconciled results.

### A. Distinguish prescribed conditions from assumptions

“As condições de São Carlos em 21 de junho, céu limpo, 25°C, UR de 50% e vento ambiente nulo são prescritas pelo enunciado. A massa montada decorre do inventário; já Cr = 0,012, rendimento bateria–roda de 0,90 e auxiliares de 700 W são hipóteses do estudo. As faixas de sensibilidade avaliam seu efeito, sem constituir medição ou intervalo estatístico de confiança.”

### B. Explain the motor-map status

“O ponto de canto é inferido de Pmax/Tmax = 500 rad/s. O mapa de perdas é normalizado para rendimento de 0,95 nesse ponto; a divisão das perdas não foi identificada por ensaios do motor. Portanto, suas curvas não são dados OEM. A autonomia usa atualmente outro modelo, de rendimento agregado constante; essa diferença precisa ser reconciliada antes de tratar mapa e missão como uma previsão integrada.”

### C. Explain the brake abstraction

“Representa-se uma placa anular de 8 mm, com placa oposta idêntica e fluxo médio na circunferência. Resolvem-se os gradientes radial e axial, sem aletas, cubo ou passagem localizada da pastilha. Com as propriedades adotadas, a difusão térmica em 5 s alcança cerca de 8,5 mm, da ordem da espessura da placa. O pico calculado caracteriza essa idealização, sem demonstrar resistência ao fade ou desempenho em frenagens repetidas.”

### D. Explain the cabin and CFD relationship

“A capacitância de 200 kJ/K representa a massa térmica efetivamente acoplada à zona, estimada, e não apenas o ar. Com UA = 65,4 W/K, a constante de tempo é aproximadamente 0,85 h. O CFD complementa a zona única com a distribuição espacial de uma caixa equivalente sob contornos de meio-dia derivados do modelo reduzido; não é validação independente do aquecimento desde as 6h.”

### E. Explain nominal A/C adequacy

“A carga de duas pessoas e 62 m³/h é 2,87 kW sem cortina. A hipótese IAC = 0,5 reduz a carga a 2,31 kW, inferior aos 2,7 kW nominais do aparelho. Essa margem é condicional: o IAC do produto e a capacidade efetiva em 33/25°C não foram medidos. O COP assumido converte carga térmica em demanda elétrica; não altera a carga a remover.”

### F. Repair the radiator criterion before concluding

“A aceitação térmica deve comparar a temperatura admissível do componente com a temperatura do fluido na mesma posição física. Se o inversor recebe diretamente a saída fria do radiador, a temperatura relevante é a de retorno frio, e não a entrada quente do radiador. A ordem do circuito e as elevações de temperatura em cada componente precisam ser definidas para concluir o atendimento da meta de 65°C.”

### G. Explain what the trip result means

“A melhor política encontrada na família testada parte às 18h e preserva o período solar para os portáteis. A janela disponível é de oito horas, mas, após a reserva inicial, a energia reposta sustenta apenas cerca de 1,49 h de condução diária a 20,5 km/h. O tempo de 214,8 dias é um resultado do modelo de rendimento constante e da interface CC hipotética, sem prova de ótimo global.”

### H. Strengthen the conclusion without claiming closure

“O estudo atende numericamente a grande parte dos itens e identifica limitações de integração. No caso nominal, a massa permanece abaixo do PBT, mas faltam limites por eixo e confirmação das ancoragens. A autonomia solar é limitada pela energia disponível após os serviços e depende da interface de tração ainda não selecionada. A consistência das perdas de propulsão, a interpretação do circuito térmico e as posições finais do inventário são prioridades para consolidar os resultados.”

## 18. Questions I would use in the oral evaluation

1. Which conditions came from the brief, which from the exact manufacturer variant, and which did the group choose? Name one uncertain input that could reverse a decision.
2. Why does a map normalized at 410 N m and 500 rad/s predict low-torque operation? Which data would be needed to identify its loss split?
3. How does that map enter the published 214.8-day result? If it does not, which propulsion model is the final design based on?
4. Physically trace one joule from a roof panel to the traction pack. Which selected device changes voltage and communicates with the vehicle?
5. Why does zero ambient wind not imply zero convection, or zero panel-relative airflow while driving?
6. Why is an r–z brake model useful here? What do the 8 mm plate and 32 mm disc dimensions represent, and which temperature is reported?
7. Does a 0.026 K mesh difference mean the real disc temperature is known to 0.026 K? Which uncertain physical input is more important?
8. Is the 489 A calculation a maximum-power point or a maximum-current envelope? What happens below base speed or at lower battery voltage?
9. What physical material is included in C = 200 kJ/K? What does the resulting 0.85 h time constant imply about the 06:00 initial condition?
10. Is the CFD cabin result independent of the one-zone model? How are its wall temperatures obtained?
11. What evidence establishes the selected curtain's IAC and A/C capacity at the actual design conditions?
12. What are the assumptions behind R = 0.06 ohm and the two thermal conductances? Does a mean pack temperature establish a hottest-cell limit?
13. Which radiator port is connected to the inverter? Where exactly is the 65°C criterion applied?
14. Why is the pump flow not its catalog free-flow value? Which contribution dominates the system pressure drop?
15. What does the epsilon-NTU comparison verify, and what would be needed to establish the real radiator's UA and air flow?
16. Why does the minimum-kWh/km speed not automatically minimize elapsed travel time? Which policies were excluded from the search?
17. Does the roof array cover habitation alone in this design-day scenario? How can a daily average hide an inverter overload or a reserve violation?
18. Which conclusion is robust today, which is conditional, and what single additional measurement would improve the decision most?

These questions test understanding and ownership of the work. They are not predictions of the actual professors' questions. Since the presenter is selected on the day under the brief, every member should be able to answer the cross-system questions, not only describe a personal script.

## 19. Revision order and completion criteria

First reconcile the models and physical criteria: propulsion losses, charging architecture, radiator temperature location and final mass moments. A better explanation must not mask a technical contradiction.

Next revise the highest-impact hypotheses where the model is retained: motor loss normalization, Cr/auxiliaries, active brake geometry and heat partition, cable duty/current, cabin capacitance and CFD dependence, battery conductances and heat limits, and radiator UA/airflow. For each, add a reason and a consequence, not just the word “hypothesis.”

Then make the PDF self-sufficient at the level expected of a calculation memorial: nominal inputs, units, essential boundary conditions, numerical convergence metric, one physical plausibility check and the design interpretation beside each principal figure. Keep executable details and large parameter tables in the established repository documentation. This preserves the requested concise narrative.

Finally align the final table and conclusion with the detailed sections. Every headline result should identify its scenario and retain a condition that changes its meaning. An acceptance claim should compare the same physical quantity to a supported criterion and report its margin. If a criterion or component is unconfirmed, say “conditional” rather than “meets.”

The requested earlier departures from the literal brief—eight named authors, no code listing appendix in the final PDF and exclusion of video—remain separate submission-scope issues. This review does not silently reverse those user decisions. The official brief still governs evaluation unless the instructors accepted the departures.

## 20. Evidence and source notes

[P1] Submitted report: `relatorio (2).pdf`, identical to repository `relatorio/relatorio.pdf`; SHA-256 `960585d464a2366fe278b05e422c43b3544556286f7f25ba5be644985ece85c6`. Printed report pp. 2–40 reviewed for this companion.

[P2] Project brief, `Projeto Sist. Térmicos e Fluídicos 2026 (1).pdf`, pp. 1–2. The explicit deliverables and 35 requested items establish the assessment scope; it contains no numerical grading rubric.

[P3] SEM0571 booklet v0.4 (2025), especially pp. 5–7 (requirements and functional optimization), 8–24 (conduction, convection, dimensional analysis, thermal resistances and UA), 37–48 (epsilon-NTU and discretization), 52–58 (hydraulic energy, friction, pump operation and cavitation). These are teaching references, not evidence for unknown OEM properties.

[E1] NASA, Modeling and Simulations: M&S Definitions, and NASA-STD-7009B. Consulted for the distinction among conceptual model, calibration, verification, validation and uncertainty. Used as supporting engineering methodology, not as an extra course requirement: https://public.ksc.nasa.gov/mns/ms-definitions/ and https://standards.nasa.gov/node/263 .

[E2] Official pvlib 0.16.1 Faiman documentation, including the empirical coefficient basis and open-rack default context: https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.temperature.faiman.html .

Repository: https://github.com/MHC-CodeSmith/STF_MotorHome . Targeted code includes `relatorio/gerar_figuras.py`, `relatorio/gerar_complementos_termicos.py`, `src/motorhome/reconciliacao.py`, `freios_axisimetricos.py`, `radiador_cruzado.py`, `cabine.py`, and cabin/mission scripts. Some thermal CFD outputs derive from earlier archived runs, as stated by their report generators; no claim of a new CFD execution is made.

New scale checks are saved in `explanation_scale_checks.json`. They use report inputs and earlier independent audit energies, not new measured component data: cabin C/UA ≈ 0.849 h; hose velocity ≈ 1.690 m/s and Re ≈ 23656; brake sqrt(alpha t) ≈ 8.48 mm and Fo ≈ 1.12 based on the full 8 mm plate; five-second brake rejected heat fraction ≈ 0.70%. These checks support interpretation of the chosen models and do not validate the actual vehicle.
